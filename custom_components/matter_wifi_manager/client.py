"""Read-only Matter Server adapter."""
import asyncio
import base64
import binascii


def connected_ssid(networks):
    for item in networks or []:
        if item.get("1") is True:
            try:
                raw = base64.b64decode(item["0"], validate=True)
                return raw.decode("utf8", errors="backslashreplace")
            except (KeyError, TypeError, binascii.Error, ValueError):
                return None
    return None


async def request(ws, command, **args):
    if command not in ("get_nodes", "read_attribute"):
        raise ValueError("Unsupported operation")
    async with asyncio.timeout(12):
        await ws.send_json(dict(message_id=command, command=command, args=args))
        while True:
            reply = await ws.receive_json()
            if reply.get("message_id") == command:
                return reply.get("result")


async def inspect_nodes(ws):
    nodes = await request(ws, "get_nodes")
    if not isinstance(nodes, list):
        raise ValueError("Node list unavailable")
    rows = []
    for node in nodes:
        attrs = node.get("attributes") or {}
        if not (attrs.get("0/49/65532", 0) or 0) & 1:
            continue
        number = node["node_id"]
        row = dict(node=number, status="offline", ssid=None)
        rows.append(row)
        if not node.get("available"):
            continue
        try:
            live = await request(ws, "read_attribute", node_id=number,
                                 attribute_path=["0/49/1"])
            row["ssid"] = connected_ssid((live or {}).get("0/49/1"))
            row["status"] = "connected" if row["ssid"] else "unknown"
        except TimeoutError:
            row["status"] = "timeout"
            break  # discard socket after an unanswered request
    return rows
