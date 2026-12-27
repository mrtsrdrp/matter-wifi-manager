"""Simulated Matter responses, without importing Home Assistant."""
import importlib
import sys
import types
import unittest
from unittest.mock import AsyncMock, patch

pkg = types.ModuleType("sim")
pkg.__path__ = ["custom_components/matter_wifi_manager"]
sys.modules["sim"] = pkg
wifi = importlib.import_module("sim.network")


class NetworkTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.server = AsyncMock()
        self.form = dict(previous="old", ssid="new", password="dummy-test",
                         slots=1, seconds=180, confirmed=True)
        self.node = dict(node_id=7, available=True, attributes={
            "0/49/65532": 1, "0/49/0": 1, "0/48/1": {"1": 900},
            "0/48/65529": [0, 4], "0/49/65529": [2, 4, 6]})
        self.old = {"0/49/1": [{"0": wifi.encode("old"), "1": True}]}
        self.new = {"0/49/1": [{"0": wifi.encode("new"), "1": True}], "0/49/5": 0}
        self.server.call.side_effect = [[self.node], self.old, self.new]

    def names(self):
        return [c.args[2] for c in self.server.command.await_args_list]

    async def test_one_slot(self):
        await wifi.migrate(self.server, 7, self.form)
        self.assertEqual(self.names(), ["ArmFailSafe", "RemoveNetwork",
            "AddOrUpdateWiFiNetwork", "ConnectNetwork", "CommissioningComplete"])

    async def test_spare_slot(self):
        self.node["attributes"]["0/49/0"] = self.form["slots"] = 2
        await wifi.migrate(self.server, 7, self.form)
        self.assertNotIn("RemoveNetwork", self.names())

    async def test_refuse_stale_or_invalid(self):
        for change in (dict(previous="other"), dict(confirmed=False), dict(seconds=301),
                       dict(password="bad"), dict(ssid="old"), dict(slots=2)):
            self.server.call.side_effect = [[self.node], self.old]
            with self.assertRaises(wifi.Problem):
                await wifi.migrate(self.server, 7, self.form | change)
        self.server.command.assert_not_called()

    async def test_unverified(self):
        self.server.call.side_effect = [[self.node], self.old, self.old]
        with patch.object(wifi.asyncio, "sleep", side_effect=TimeoutError):
            with self.assertRaises(wifi.Problem):
                await wifi.migrate(self.server, 7, self.form)
        self.assertNotIn("CommissioningComplete", self.names())

    async def test_rejected_arm(self):
        self.server.command.side_effect = wifi.Problem("rejected")
        with self.assertRaises(wifi.Problem):
            await wifi.migrate(self.server, 7, self.form)
        self.assertEqual(self.names(), ["ArmFailSafe"])

    async def test_timeout_commit(self):
        self.server.command.side_effect = [None]*4 + [TimeoutError()]
        with self.assertRaisesRegex(wifi.Problem, "unknown"):
            await wifi.migrate(self.server, 7, self.form)

    async def test_offline(self):
        self.node["available"] = False
        with self.assertRaises(wifi.Problem):
            await wifi.migrate(self.server, 7, self.form)
        self.server.command.assert_not_called()

    async def test_wrong_response(self):
        s = wifi.Server(AsyncMock())
        s.call = AsyncMock(return_value={})
        with self.assertRaises(wifi.Problem):
            await s.command(7, 49, "ConnectNetwork")

    def test_select_current_fabric(self):
        rows = [{"254": 2, "5": "Other"}, {"254": 4, "5": "Lab"}]
        self.assertEqual(wifi.fabric_label({"0/62/5": 4, "0/62/1": rows}), "Lab")
        self.assertIsNone(wifi.fabric_label({"0/62/1": rows}))
        self.assertIsNone(wifi.fabric_label({"0/62/5": 1, "0/62/1": rows}))
        rows[1]["5"] = " "
        self.assertIsNone(wifi.fabric_label({"0/62/5": 4, "0/62/1": rows}))

    async def test_full_table(self):
        self.node["attributes"]["0/49/0"] = self.form["slots"] = 2
        self.old["0/49/1"].insert(0, {"0": wifi.encode("other"), "1": False})
        for name in ("new", "other"):
            self.server.call.side_effect = [[self.node], self.old]
            with self.assertRaises(wifi.Problem):
                await wifi.migrate(self.server, 7, dict(self.form, ssid=name))
            self.server.command.assert_not_called()
        self.old["0/49/1"][0]["0"] = wifi.encode("new")
        self.server.call.side_effect = [[self.node], self.old, self.new]
        await wifi.migrate(self.server, 7, dict(self.form, replace_saved=True))
        self.assertNotIn("RemoveNetwork", self.names())

    def test_transport(self):
        trusted = importlib.import_module("sim.transport").trusted
        for url in ("ws://192.0.2.1/ws", "ws://localhost.example/ws", "ws://core-matter-server/ws",
                    "wss://user@host/ws", "http://127.0.0.1/ws"):
            self.assertFalse(trusted(dict(url=url)))
        for url in ("ws://127.0.0.1/ws", "ws://[::1]/ws", "wss://example.org/ws", "ws://core-matter-server/ws"):
            self.assertTrue(trusted(dict(url=url, use_addon=True)))

    async def test_device_scan(self):
        self.node["attributes"]["0/49/65529"].append(0)
        reply = {"networkingStatus": 0, "wiFiScanResults": [
            {"ssid": wifi.encode(" Café "), "bssid": "ABEiM0RV", "channel": 1,
             "wiFiBand": 0, "rssi": -48, "extra": "ignore"},
            {"1": wifi.encode(" Café "), "2": "ABEiM0RW", "3": 36, "4": 2, "5": -72}]}
        self.server.call.side_effect = [[self.node], reply]
        rows = await wifi.scan(self.server, 7)
        self.assertEqual(rows[0], dict(ssid=" Café ", bssid="00:11:22:33:44:55",
                                       channel=1, band="2.4 GHz", signal=-48))
        self.assertEqual(rows[1]["band"], "5 GHz")
        self.assertEqual(self.server.call.await_count, 2)
        self.server.call.assert_awaited_with("device_command", node_id=7, endpoint_id=0,
                                             cluster_id=49, command_name="ScanNetworks", payload={})

    async def test_scan_rejection(self):
        with self.assertRaises(wifi.Problem):
            await wifi.scan(self.server, 7)
        self.assertEqual(self.server.call.await_count, 1)
        self.node["attributes"]["0/49/65529"].append(0)
        self.server.call.side_effect = [[self.node], {"networkingStatus": 2}]
        with self.assertRaises(wifi.Problem):
            await wifi.scan(self.server, 7)

    def test_bad_scan_data(self):
        for value in ("", "/w==", "!", wifi.encode("bad\nname")):
            row = wifi.scan_row({"ssid": value, "rssi": 127})
            self.assertIsNone(row["ssid"])
            self.assertIsNone(row["signal"])

    def test_trusted_lan(self):
        policy = importlib.import_module("sim.transport").transport_policy
        peer, host = "192.168.1.8", "192.168.1.5"
        request = types.SimpleNamespace(secure=False, headers={}, remote=peer, host=host+":8123",
            transport=types.SimpleNamespace(get_extra_info=lambda key: (peer if key=="peername" else host, 8123)))
        data = {"url":"ws://192.168.1.5:5580/ws"}
        self.assertEqual(policy(request, data, False), (False, False))
        self.assertEqual(policy(request, data, True), (True, True))
        for value in ("example.org", "203.0.113.1", "169.254.1.1", "172.32.0.1"):
            self.assertFalse(policy(request, {"url":"ws://"+value}, True)[0])
        request.headers = {"X-Forwarded-For":"192.168.1.1"}
        self.assertFalse(policy(request, data, True)[0])
        request.headers = {}
        request.host = "external.example"
        self.assertFalse(policy(request, data, True)[0])
        request.host = host
        peer = request.remote = "203.0.113.100"
        self.assertFalse(policy(request, data, True)[0])
        request.secure = True
        self.assertEqual(policy(request, {"url":"wss://server.example/ws"}, False), (True, False))

    def test_localhost_transport(self):
        transport = importlib.import_module("sim.transport")
        request = types.SimpleNamespace(secure=False, headers={}, remote="192.168.1.20",
            host="192.168.1.7:8123", transport=types.SimpleNamespace(
                get_extra_info=lambda key: ("192.168.1.20" if key=="peername" else "192.168.1.7", 8123)))
        data = {"url":"ws://localhost:5580/ws"}
        self.assertEqual(transport.server_url(data), "ws://127.0.0.1:5580/ws")
        self.assertEqual(data["url"], "ws://localhost:5580/ws")
        self.assertEqual(transport.transport_policy(request, data, True), (True, True))
        self.assertEqual(transport.transport_policy(request, data, False), (False, False))
        for url in ("ws://localhost.example/ws", "ws://user@localhost/ws", "ws://localhost@example.org/ws"):
            self.assertFalse(transport.transport_policy(request, {"url":url}, True)[0])
        tls = {"url":"wss://localhost:5580/ws"}
        self.assertEqual(transport.server_url(tls), tls["url"])
