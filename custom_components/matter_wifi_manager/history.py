"""One bounded log for all systems. Never serialize requests or raw responses."""
import time
from uuid import uuid4

from .network import Problem, encode, migrate

LIMIT = 100


class History:
    def __init__(self, store):
        self.store = store
        self.rows = []

    async def load(self):
        self.rows = (await self.store.async_load() or [])[:LIMIT]
        dirty = False
        for row in self.rows:
            if row["outcome"] == "Running":
                row.update(outcome="Unconfirmed", reason="Home Assistant restarted")
                dirty = True
        if dirty:
            await self.store.async_save(self.rows)

    def select(self, system=None, node=None):
        if system is None:
            return self.rows
        return [r for r in self.rows if r["server"] == system and r["node"] == node]

    async def begin(self, entry, node, actor, data):
        if (data.get("confirmed") is not True or type(data.get("seconds")) is not int
                or not all(isinstance(data.get(k), str) and len(data[k].encode()) <= 32
                           for k in ("previous", "ssid"))):
            raise Problem("Invalid change request.")
        row = dict(id=uuid4().hex, server=entry.entry_id, system=entry.title, node=node,
                   actor=actor, previous=data["previous"], target=data["ssid"],
                   seconds=data["seconds"], started=time.time(), outcome="Running",
                   steps=[], reason="Opening Matter connection")
        rows = [row, *self.rows[:LIMIT-1]]
        await self.store.async_save(rows)
        self.rows = rows
        return row

    async def finish(self, row):
        if row["outcome"] == "Running":
            row.update(outcome="Unconfirmed" if row["steps"] else "Failed",
                       reason="Interrupted during change" if row["steps"] else "Could not start change")
        row["ended"] = time.time()
        await self.store.async_save(self.rows)

    async def observe(self, system, node, ssid):
        if not ssid:
            return
        row = next(iter(self.select(system, node)), None)
        if not row or row.get("observed") or row["outcome"] not in ("Unconfirmed", "Failed"):
            return
        if not row.get("armed") or time.time() < row["armed"] + row["seconds"]:
            return
        row.update(observed=ssid, observed_at=time.time())
        if ssid == row["previous"] and ssid != row["target"]:
            row.update(outcome="Failed", reason="Original network observed after recovery window")
        await self.store.async_save(self.rows)


async def tracked_change(server, node, data, row):
    server.trace = row
    row["reason"] = "Checking current Wi-Fi"
    try:
        result = await migrate(server, node, data)
    except Problem:
        if not row["steps"]:
            row.update(outcome="Failed", reason="Preflight failed before changes")
        elif row["steps"][-1].get("result") == "Rejected":
            row.update(outcome="Failed", reason=row["steps"][-1]["command"] + " rejected")
        else:
            row.update(outcome="Unconfirmed", reason="No verified commit")
        raise
    row.update(outcome="Unconfirmed", reason="Commit acknowledged, awaiting fresh network read")
    live = await server.call("read_attribute", node_id=node, attribute_path=["0/49/1", "0/49/5"])
    if live.get("0/49/5") == 0 and any(
            n.get("0") == encode(row["target"]) and n.get("1") is True
            for n in live.get("0/49/1") or []):
        row.update(outcome="Success", reason="Commit acknowledged and target SSID verified",
                   observed=row["target"], observed_at=time.time())
        return result
    row["reason"] = "Post-commit read did not confirm the requested network"
    raise Problem("Commit acknowledged. Target network unconfirmed. Refresh details before retrying.")
