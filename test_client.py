import sys
import unittest
from unittest.mock import AsyncMock
sys.path.insert(0, "custom_components/matter_wifi_manager")
from client import connected_ssid, inspect_nodes, request


class Tests(unittest.IsolatedAsyncioTestCase):
    def test_bad(self):
        self.assertIsNone(connected_ssid([{"0":"?", "1":True}]))

    def test_disconnected(self):
        self.assertIsNone(connected_ssid([{"0":"VGVzdA==", "1":False}]))

    async def test_no_write(self):
        with self.assertRaises(ValueError):
            await request(None, "device_command")

    async def test_inventory(self):
        ws = AsyncMock()
        ws.receive_json.side_effect = [
            {"message_id":"get_nodes","result":[
                {"node_id":1,"available":True,"attributes":{"0/49/65532":2}},
                {"node_id":3,"available":False,"attributes":{"0/49/65532":1}},
                {"node_id":4,"available":True,"attributes":{"0/49/65532":1}}]},
            {"event":"ignore"},
            {"message_id":"read_attribute","result":{"0/49/1":[{"0":"VGVzdA==","1":True}]}}]
        rows = await inspect_nodes(ws)
        self.assertEqual([r["node"] for r in rows], [3,4])
        self.assertEqual(rows[0]["status"], "offline")
        self.assertEqual(rows[1]["ssid"], "Test")
        self.assertEqual(ws.send_json.await_count, 2)
