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
        result = await self.call("device_command", node_id=node, endpoint_id=0,
                                 cluster_id=cluster, command_name=name, payload=payload)
        key = "errorCode" if cluster == 48 else "networkingStatus"
        status = result.get(key) if isinstance(result, dict) else None
        if type(status) is not int or status != 0:
            raise Problem(name + " failed or returned an unexpected status.")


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
    supported = bool(ssid and len(nets) == 1 and encode(ssid) == nets[0]["0"]
                     and slots >= 1 and limit >= 90
                     and {0, 4} <= set(attrs.get("0/48/65529") or [])
                     and {2, 4, 6} <= set(attrs.get("0/49/65529") or []))
    return dict(ssid=ssid, bssid=bssid, channel=live.get("0/54/3"),
                signal=live.get("0/54/4"), status=live.get("0/49/5"),
                slots=slots, saved=len(nets), limit=limit, supported=supported)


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
                        if time.monotonic() >= deadline:
                            break
                        committing = True
                        await server.command(node, 48, "CommissioningComplete")
                        return {"committed": True}
                except (Problem, TimeoutError):
                    pass
                await asyncio.sleep(3)
            raise TimeoutError
    except Exception:
        if committing:
            raise Problem("Commit outcome unknown. Check the live network before retrying.") from None
        raise Problem("Change unconfirmed. Wait for the fail-safe to expire, then verify the network. Recovery may require physical access.") from None
