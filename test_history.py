"""Simulate device replies and persistent storage without live hardware."""
import importlib
import json
from types import SimpleNamespace
import unittest
from unittest.mock import AsyncMock, patch

from test_network import wifi

log = importlib.import_module("sim.history")


class HistoryTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.store = AsyncMock()
        self.history = log.History(self.store)
        self.form = dict(previous="old", ssid="new", password="dummy-test",
                         slots=1, seconds=90, confirmed=True)
        self.entry = SimpleNamespace(entry_id="A", title="Lab")
        self.row = await self.history.begin(self.entry, 7, "admin", self.form)
        self.server = wifi.Server(None)
        node = dict(node_id=7, available=True, attributes={
            "0/49/65532": 1, "0/49/0": 1, "0/48/1": {"1": 900},
            "0/48/65529": [0, 4], "0/49/65529": [2, 4, 6]})
        self.old = {"0/49/1": [{"0": wifi.encode("old"), "1": True}]}
        new = {"0/49/1": [{"0": wifi.encode("new"), "1": True}], "0/49/5": 0}
        ok = {"errorCode": 0}
        self.responses = [[node], self.old, ok, *[{"networkingStatus": 0}]*3, new, ok, new]

    async def run_change(self):
        self.server.call = AsyncMock(side_effect=self.responses)
        try:
            await log.tracked_change(self.server, 7, self.form, self.row)
        finally:
            await self.history.finish(self.row)

    async def test_success_and_scope(self):
        await self.run_change()
        self.assertEqual(self.row["outcome"], "Success")
        self.assertEqual(len(self.row["steps"]), 5)
        self.assertEqual(self.history.select(), self.history.select("A", 7))
        self.assertEqual(self.history.select("B", 7), [])
        self.assertEqual(self.history.select("A", 8), [])
        self.assertNotIn("dummy-test", json.dumps(self.row))
        self.assertNotIn(wifi.encode("dummy-test"), json.dumps(self.row))

    async def test_rejection(self):
        self.responses[5] = {"networkingStatus": 6, "debugText": "secret details"}
        with self.assertRaises(wifi.Problem):
            await self.run_change()
        self.assertEqual(self.row["outcome"], "Failed")
        self.assertEqual(self.row["steps"][-1]["status"], 6)
        self.assertNotIn("secret details", json.dumps(self.row))

    async def test_commit_reply_lost(self):
        self.responses[-2] = TimeoutError()
        with self.assertRaises(wifi.Problem):
            await self.run_change()
        self.assertEqual(self.row["outcome"], "Unconfirmed")
        self.assertEqual(self.row["steps"][-1]["result"], "Timeout")
        self.assertEqual(sum(s["command"] == "CommissioningComplete" for s in self.row["steps"]), 1)
        await self.history.observe("A", 7, "old")
        self.assertEqual(self.row["outcome"], "Unconfirmed")
        with patch.object(log.time, "time", return_value=self.row["armed"]+120):
            await self.history.observe("A", 7, "old")
        self.assertEqual(self.row["outcome"], "Failed")
        self.assertEqual(self.row["observed"], "old")

    async def test_mismatch(self):
        self.responses[-1] = self.old
        with self.assertRaises(wifi.Problem):
            await self.run_change()
        self.assertEqual(self.row["outcome"], "Unconfirmed")

    async def test_restart(self):
        self.store.async_load.return_value = json.loads(json.dumps(self.history.rows))
        restored = log.History(self.store)
        await restored.load()
        self.assertEqual(restored.rows[0]["outcome"], "Unconfirmed")
        self.assertEqual(restored.rows[0]["id"], self.row["id"])

    async def test_bound(self):
        for i in range(110):
            await self.history.begin(self.entry, i, "admin", self.form)
        self.assertEqual(len(self.history.rows), 100)

    async def test_checkpoint_before_removal_and_restart(self):
        snapshots = []
        async def save(rows):
            snapshots.append(json.loads(json.dumps(rows)))
        self.store.async_save.side_effect = save
        self.server.checkpoint = self.history.checkpoint
        await self.run_change()
        before = next(rows for rows in snapshots if rows[0]["steps"][-1]["command"] == "RemoveNetwork")
        self.assertIn("armed", before[0])
        self.assertNotIn("dummy-test", json.dumps(snapshots))
        self.store.async_load.return_value = before
        restored = log.History(self.store)
        await restored.load()
        self.assertEqual(restored.rows[0]["steps"][-1]["result"], "Interrupted")
        await restored.prune(lambda _: 7, "A")
        with self.assertRaises(wifi.Problem):
            await restored.begin(self.entry, 7, "admin", self.form)
        self.assertTrue(restored.pending("A", 7))
        with patch.object(log.time, "time", return_value=before[0]["armed"]+100):
            await restored.observe("A", 7, "old")
        self.assertFalse(restored.pending("A", 7))

    async def test_late_success(self):
        self.responses[-1] = TimeoutError()
        with self.assertRaises(TimeoutError):
            await self.run_change()
        await self.history.observe("A", 7, "new", 0)
        self.assertEqual(self.row["outcome"], "Success")
        self.assertFalse(self.history.pending("A", 7))

    async def test_stale_observation_and_retention(self):
        self.responses[-2] = TimeoutError()
        with self.assertRaises(wifi.Problem):
            await self.run_change()
        with patch.object(log.time, "time", return_value=self.row["started"]+864000):
            await self.history.observe("A", 7, "old", 0)
            self.assertEqual(self.row["outcome"], "Unconfirmed")
            await self.history.prune(lambda _: 7)
            self.assertEqual(self.history.rows, [])

    def test_mask(self):
        visible = importlib.import_module("sim.transport").visible
        masked = visible(self.row, True)
        self.assertEqual(masked["previous"], "Hidden")
        self.assertEqual(masked["target"], "Hidden")
        self.assertEqual(self.row["target"], "new")
