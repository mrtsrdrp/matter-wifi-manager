"""Admin-only HTTP endpoint and sidebar."""
import asyncio
from pathlib import Path

from aiohttp import web
from homeassistant.components.http import HomeAssistantView, StaticPathConfig
from homeassistant.components.panel_custom import async_register_panel
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from homeassistant.helpers.storage import Store

from . import DOMAIN
from .history import History, tracked_change
from .transport import trusted, visible, transport_policy, direct_local, local_server, server_url
from .network import Problem, Server, details, inventory, read_label, scan

PATH = "matter-wifi-manager"


def sources(hass):
    return {e.entry_id: e for e in hass.config_entries.async_entries("matter")
            if e.data.get("url") and e.state.value == "loaded"}


def manager_entry(hass, server_id):
    active = hass.data[DOMAIN]["entries"]
    for entry in hass.config_entries.async_entries(DOMAIN):
        if entry.entry_id in active and entry.data.get("server") == server_id:
            return entry
    return None


def options(hass, server_id):
    manager = manager_entry(hass, server_id)
    return manager.options if manager else {}


def preferences(hass, server_id):
    opts = options(hass, server_id)
    return opts.get("read_only", True), int(opts.get("seconds", 180))


class ManagerView(HomeAssistantView):
    url = "/api/matter_wifi_manager/query"
    name = "api:matter_wifi_manager:query"
    requires_auth = True

    async def post(self, request):
        if not request["hass_user"].is_admin:
            raise web.HTTPForbidden
        hass = self.hass
        state = hass.data[DOMAIN]
        if not state["entries"]:
            raise web.HTTPNotFound
        try:
            data = await request.json()
            servers = sources(hass)
            op = data["op"]
            history = state["history"]
            lock = state["lock"]

            def days(key):
                return int(options(hass, key).get("days", 30))

            def display(row):
                return visible(row, options(hass, row["server"]).get("mask", True))

            if op == "history":
                if not lock.locked():
                    async with lock:
                        await history.prune(days)
                rows = (history.select(data["server"], data["node"])
                        if data.get("scope") == "device" else history.select())
                return self.json([display(r) for r in rows])
            if op == "servers":
                return self.json([dict(id=k, name=v.title) for k, v in servers.items()])
            entry = servers.get(data.get("server"))
            if not entry:
                raise Problem("Select a loaded Matter system.")
            read_only, seconds = preferences(hass, entry.entry_id)
            manager = manager_entry(hass, entry.entry_id)
            enabled = bool(manager and manager.options.get("trusted_lan") is True)
            allowed, lan = transport_policy(request, entry.data, enabled)
            access = dict(manager_id=manager.entry_id if manager else None,
                          read_only=read_only, trusted_lan=enabled, lan=lan,
                          secure=allowed and not lan, https=request.secure,
                          browser_ok=request.secure or direct_local(request),
                          server_ok=trusted(entry.data) or local_server(entry.data))
            if op == "access":
                return self.json(access)
            if op == "change" and (not allowed or (lan and data.get("lan_ack") is not True)):
                raise Problem("Use HTTPS and a trusted Matter Server connection.")
            if op == "change" and read_only:
                raise Problem("Read-only mode blocks Wi-Fi changes for this system.")
            if lock.locked():
                raise Problem("Another operation is running. Please wait.")
            async with lock, asyncio.timeout(360):
                if op == "clear_history" and data.get("confirmed") is True:
                    await history.prune(days, entry.entry_id)
                    return self.json({"cleared": True})
                row = None
                if op == "change":
                    if type(data.get("node")) is not int or data["node"] < 1:
                        raise Problem("Select a device.")
                    await history.prune(days)
                    row = await history.begin(entry, data["node"], request["hass_user"].id, data)
                try:
                    session = async_get_clientsession(hass)
                    async with session.ws_connect(server_url(entry.data), max_msg_size=33554432) as ws:
                        async with asyncio.timeout(10):
                            greeting = await ws.receive_json()
                        server = Server(ws)
                        if op == "devices":
                            return self.json(inventory(await server.call("get_nodes")))
                        node = data.get("node")
                        if type(node) is not int or node < 1:
                            raise Problem("Select a device.")
                        if op == "scan":
                            if history.pending(entry.entry_id, node) or greeting.get("schema_version") != 11:
                                raise Problem("Scan unavailable. Check settings and pending recovery.")
                            return self.json(await scan(server, node))
                        if op == "details":
                            info = await details(server, node)
                            await history.observe(entry.entry_id, node, info["ssid"], info["status"])
                            info.update(access, pending=history.pending(entry.entry_id, node))
                            info["scan_supported"] = info["scan_supported"] and greeting.get("schema_version") == 11
                            info["seconds"] = seconds
                            info["fabric"] = await read_label(server, node)
                            info["supported"] = info["supported"] and greeting.get("schema_version") == 11
                            return self.json(info)
                        if op == "change" and greeting.get("schema_version") == 11:
                            if ws._response.history:
                                raise Problem("Redirected Matter connection.")
                            server.checkpoint = history.checkpoint
                            await tracked_change(server, node, data, row)
                        else:
                            raise Problem("Unsupported operation or Matter Server schema.")
                except Exception:
                    if row is None:
                        raise
                finally:
                    if row is not None:
                        await history.finish(row)
                return self.json(dict(committed=row["outcome"] == "Success", operation=display(row)))
        except Problem as exc:
            return self.json({"error": str(exc)})
        except Exception:
            return self.json({"error": "Request failed. Verify live status before retrying."})


async def setup_panel(hass, entry):
    state = hass.data.setdefault(DOMAIN, {"entries": set(), "lock": asyncio.Lock()})
    if "history" not in state:
        history = History(Store(hass, 1, DOMAIN + ".history"))
        await history.load()
        state["history"] = history
    if not state.get("registered"):
        await hass.http.async_register_static_paths([
            StaticPathConfig("/matter_wifi_manager/frontend", str(Path(__file__).parent / "frontend"), False)
        ])
        view = ManagerView()
        view.hass = hass
        hass.http.register_view(view)
        state["registered"] = True
    if not state["entries"]:
        await async_register_panel(hass, webcomponent_name="matter-wifi-manager",
            frontend_url_path=PATH, sidebar_title="Matter WiFi", sidebar_icon="mdi:wifi-cog",
            module_url="/matter_wifi_manager/frontend/panel.js?v=0.4.4", require_admin=True)
    state["entries"].add(entry.entry_id)
