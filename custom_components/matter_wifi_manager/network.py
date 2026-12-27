"""Matter Wi-Fi operations. No persistence of user credentials."""
import asyncio
import base64
import binascii
import time
from itertools import count

from .client import connected_ssid

IDS = count()
PATHS = ["0/49/1", "0/49/5", "0/54/0", "0/54/3", "0/54/4"]


class Problem(Exception):
    """Fixed, safe UI messages only."""


class Server:
    def __init__(self, socket):
        self.socket = socket
        self.trace = None
        self.checkpoint = None

    async def call(self, command, **args):
        token = str(next(IDS))
        async with asyncio.timeout(23):
            await self.socket.send_json(dict(message_id=token, command=command, args=args))
            while True:
                msg = await self.socket.receive_json()
                if msg.get("message_id") == token:
                    if "result" not in msg:
                        raise Problem("Matter Server rejected the request.")
                    return msg["result"]

    async def command(self, node, cluster, name, **payload):
        step = dict(command=name, cluster=cluster, started=time.time(), result="Pending")
        if self.trace is not None:
            self.trace["steps"].append(step)
            self.trace["reason"] = name
            if name == "ArmFailSafe":
                self.trace["pending_until"] = time.time() + payload["expiryLengthSeconds"] + 23
            if self.checkpoint:
                await self.checkpoint()
        try:
            result = await self.call("device_command", node_id=node, endpoint_id=0,
                                     cluster_id=cluster, command_name=name, payload=payload)
            key = "errorCode" if cluster == 48 else "networkingStatus"
            status = result.get(key) if isinstance(result, dict) else None
            if type(status) is not int:
                step["result"] = "Unexpected reply"
                raise Problem(name + " status missing.")
            step.update(status=status, result="Accepted" if status == 0 else "Rejected")
            if status != 0:
                raise Problem(name + " rejected.")
            if name == "ArmFailSafe" and self.trace is not None:
                self.trace["armed"] = time.time()
                self.trace["pending_until"] = self.trace["armed"] + self.trace["seconds"]
            if name == "CommissioningComplete" and self.trace is not None:
                self.trace["ack"] = True
        except TimeoutError:
            step["result"] = "Timeout"
            raise
        except Problem:
            if step["result"] == "Pending":
                step["result"] = "Server error"
            raise
        finally:
            if step["result"] == "Pending":
                step["result"] = "Interrupted"
            step["ms"] = round((time.time() - step["started"]) * 1000)
            if self.trace is not None and name == "ArmFailSafe" and step["result"] == "Rejected":
                self.trace.pop("pending_until", None)
            if self.checkpoint:
                await self.checkpoint()


def encode(value):
    return base64.b64encode(value.encode()).decode()


def inventory(nodes):
    devices = []
    for node in nodes:
        attrs = node.get("attributes") or {}
        if not (attrs.get("0/49/65532") or 0) & 1:
            continue
        devices.append(dict(id=node["node_id"], name=attrs.get("0/40/5") or
                            attrs.get("0/40/3") or "Wi-Fi device",
                            online=bool(node.get("available"))))
    return devices


def fabric_label(attrs):
    """Only show the fabric used by this Matter Server for this node."""
    index = attrs.get("0/62/5")
    if type(index) is not int or not 1 <= index <= 254:
        return None
    for row in attrs.get("0/62/1") or []:
        if isinstance(row, dict) and row.get("254", row.get("fabricIndex")) == index:
            label = row.get("5", row.get("label"))
            if isinstance(label, str) and label.isprintable():
                return label.strip() or None
    return None


async def read_label(server, node):
    try:
        async with asyncio.timeout(5):
            attrs = await server.call("read_attribute", node_id=node,
                                      attribute_path=["0/62/5", "0/62/1"])
            return fabric_label(attrs)
    except (TimeoutError, Problem, TypeError, AttributeError, OSError):
        return None


async def details(server, node):
    nodes = await server.call("get_nodes")
    if not any(d["id"] == node and d["online"] for d in inventory(nodes)):
        raise Problem("Device offline or missing. Refresh the device list.")
    attrs = next(n["attributes"] for n in nodes if n["node_id"] == node)
    paths = [k for k in PATHS if k in attrs or k == "0/49/1"]
    live = await server.call("read_attribute", node_id=node, attribute_path=paths)
    nets = live.get("0/49/1") or []
    ssid = connected_ssid(nets)
    bssid = None
    try:
        raw = base64.b64decode(live.get("0/54/0") or "", validate=True)
        if len(raw) == 6:
            bssid = raw.hex(":").upper()
    except (binascii.Error, TypeError):
        pass
    slots = attrs.get("0/49/0") or 0
    limit = min(300, (attrs.get("0/48/1") or {}).get("1", 0))
    saved = [connected_ssid([{"0": n.get("0"), "1": True}]) for n in nets]
    supported = bool(ssid and len(nets) <= slots and all(saved)
                     and len(set(saved)) == len(nets)
                     and all(encode(v) == n["0"] for v, n in zip(saved, nets))
                     and sum(n.get("1") is True for n in nets) == 1
                     and slots >= 1 and limit >= 90
                     and {0, 4} <= set(attrs.get("0/48/65529") or [])
                     and {2, 4, 6} <= set(attrs.get("0/49/65529") or []))
    return dict(scan_supported=can_scan(attrs), ssid=ssid, bssid=bssid, channel=live.get("0/54/3"),
                signal=live.get("0/54/4"), status=live.get("0/49/5"),
                slots=slots, saved_ssids=saved, saved=len(nets), limit=limit, supported=supported)


async def migrate(server, node, data):
    before = await details(server, node)
    old = before["ssid"]
    target, password, seconds = (data.get(k) for k in ("ssid", "password", "seconds"))
    if (not before["supported"] or data.get("previous") != old
            or data.get("slots") != before["slots"] or data.get("confirmed") is not True):
        raise Problem("Device or Wi-Fi details changed. Refresh and review again.")
    if (type(seconds) is not int or not 90 <= seconds <= before["limit"]
            or not isinstance(target, str) or not 1 <= len(target.encode()) <= 32
            or target == old or not isinstance(password, str)
            or not 8 <= len(password) <= 63 or not password.isascii() or not password.isprintable()):
        raise Problem("Check the new SSID, passphrase and fail-safe duration.")
    if before["slots"] > 1 and before["saved"] >= before["slots"] and target not in before["saved_ssids"]:
        raise Problem("All slots are full. Choose a saved network.")
    if target in before["saved_ssids"] and data.get("replace_saved") is not True:
        raise Problem("Confirm updating credentials for this saved network.")
    deadline = time.monotonic() + seconds - 12
    committing = False
    try:
        async with asyncio.timeout(seconds - 10):
            await server.command(node, 48, "ArmFailSafe", expiryLengthSeconds=seconds, breadcrumb=1)
            if before["slots"] == 1:
                await server.command(node, 49, "RemoveNetwork", networkID=encode(old), breadcrumb=2)
            await server.command(node, 49, "AddOrUpdateWiFiNetwork",
                                 ssid=encode(target), credentials=encode(password), breadcrumb=3)
            await server.command(node, 49, "ConnectNetwork", networkID=encode(target), breadcrumb=4)
            while time.monotonic() < deadline:
                try:
                    live = await server.call("read_attribute", node_id=node,
                                             attribute_path=["0/49/1", "0/49/5"])
                    if live.get("0/49/5") == 0 and any(
                        n.get("0") == encode(target) and n.get("1") is True
                        for n in live.get("0/49/1", [])):
                        break
                except (Problem, TimeoutError):
                    pass
                await asyncio.sleep(3)
            if time.monotonic() >= deadline:
                raise TimeoutError
            committing = True
            await server.command(node, 48, "CommissioningComplete")
            return {"committed": True}
    except Exception:
        if committing:
            raise Problem("Commit outcome unknown. Check the live network before retrying.") from None
        raise Problem("Change unconfirmed. Wait for the fail-safe to expire, then verify the network. Recovery may require physical access.") from None


def can_scan(attrs):
    return 0 in (attrs.get("0/49/65529") or [])


def scan_row(item):
    """Only expose display fields. Preserve exact UTF-8 bytes for selection."""
    if not isinstance(item, dict):
        return None

    def field(name, tag):
        return item.get(name, item.get(str(tag)))

    def octets(name, tag):
        try:
            return base64.b64decode(field(name, tag), validate=True)
        except (ValueError, TypeError):
            return b""

    raw = octets("ssid", 1)
    radio = octets("bssid", 2)
    try:
        name = raw.decode() if 0 < len(raw) <= 32 else None
    except UnicodeDecodeError:
        name = None
    if name and any(c in name for c in "\r\n\0"):
        name = None
    band, channel, signal = field("wiFiBand", 4), field("channel", 3), field("rssi", 5)
    bands = ("2.4 GHz", "3.65 GHz", "5 GHz", "6 GHz", "60 GHz", "1 GHz")
    return dict(ssid=name, bssid=radio.hex(":").upper() if len(radio) == 6 else None,
                band=bands[band] if type(band) is int and 0 <= band < len(bands) else None,
                channel=channel if type(channel) is int and 0 < channel <= 65535 else None,
                signal=signal if type(signal) is int and -127 <= signal <= 0 else None)


async def scan(server, node):
    nodes = await server.call("get_nodes")
    if not any(d["id"] == node and d["online"] for d in inventory(nodes)):
        raise Problem("Select an online Wi-Fi device.")
    if not can_scan(next(n["attributes"] for n in nodes if n["node_id"] == node)):
        raise Problem("Scan unavailable. Enter the SSID manually.")
    reply = await server.call("device_command", node_id=node, endpoint_id=0,
                              cluster_id=49, command_name="ScanNetworks", payload={})
    if not isinstance(reply, dict) or reply.get("networkingStatus", reply.get("0")) != 0:
        raise Problem("Device declined the scan. Enter the SSID manually.")
    items = reply.get("wiFiScanResults", reply.get("wifiScanResults", reply.get("2")))
    if items is None:
        return []
    if not isinstance(items, list):
        raise Problem("Unexpected scan reply.")
    return [row for item in items if (row := scan_row(item))]
