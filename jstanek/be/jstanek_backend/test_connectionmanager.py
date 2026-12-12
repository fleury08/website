import asyncio
import unittest
from starlette.websockets import WebSocketState

from .connectionmanager import ConnectionManager


class FakeWebSocket:
    def __init__(self):
        self.accepted = False
        self.closed = False
        self.sent = []
        self.client_state = WebSocketState.CONNECTED

    async def accept(self):
        self.accepted = True

    async def send_json(self, data):
        self.sent.append(data)

    async def close(self):
        self.closed = True
        self.client_state = WebSocketState.DISCONNECTED


class TestConnectionManager(unittest.TestCase):
    def setUp(self):
        self.manager = ConnectionManager()

    def test_connect_sends_handshake(self):
        async def run():
            ws = FakeWebSocket()
            await self.manager.connect("sess1", ws)
            self.assertTrue(ws.accepted)
            self.assertIn("sess1", self.manager.connections)
            self.assertEqual(len(ws.sent), 1)
            msg = ws.sent[0]
            self.assertEqual(msg["message"], "connected")
            self.assertEqual(msg["session_id"], "sess1")
            self.assertEqual(msg["from"], "server")
        asyncio.run(run())

    def test_queue_and_receive_order(self):
        async def run():
            ws = FakeWebSocket()
            await self.manager.connect("sess2", ws)
            await self.manager.queue_received_message("sess2", "msg1")
            await self.manager.queue_received_message("sess2", "msg2")
            m1 = await self.manager.get_received_message("sess2")
            m2 = await self.manager.get_received_message("sess2")
            self.assertEqual(m1, "msg1")
            self.assertEqual(m2, "msg2")
        asyncio.run(run())

    def test_broadcast_fanout(self):
        async def run():
            ws1 = FakeWebSocket()
            ws2 = FakeWebSocket()
            await self.manager.connect("a", ws1)
            await self.manager.connect("b", ws2)
            # clear handshake messages
            ws1.sent.clear()
            ws2.sent.clear()
            msg = {"hello": "world"}
            result = await self.manager.broadcast(msg)
            self.assertEqual(result["message"], msg)
            self.assertCountEqual(result["session_ids"], ["a", "b"])
            self.assertEqual(ws1.sent, [msg])
            self.assertEqual(ws2.sent, [msg])
        asyncio.run(run())

    def test_send_message_skips_disconnected(self):
        async def run():
            ws = FakeWebSocket()
            ws.client_state = WebSocketState.DISCONNECTED
            self.manager.connections["sess3"] = ws
            self.manager.received_messages["sess3"] = asyncio.Queue()
            await self.manager.send_message("sess3", {"x": 1})
            self.assertEqual(ws.sent, [])  # no send
        asyncio.run(run())

    def test_disconnect_removes_entry(self):
        async def run():
            ws = FakeWebSocket()
            await self.manager.connect("sess4", ws)
            await self.manager.disconnect("sess4")
            self.assertNotIn("sess4", self.manager.connections)
            self.assertTrue(ws.closed)
        asyncio.run(run())

    def test_get_received_invalid_session(self):
        async def run():
            with self.assertRaises(ValueError):
                await self.manager.get_received_message("")
            with self.assertRaises(KeyError):
                await self.manager.get_received_message("unknown")
        asyncio.run(run())

    def test_queue_invalid_session(self):
        async def run():
            with self.assertRaises(ValueError):
                await self.manager.queue_received_message("", "msg")
            with self.assertRaises(KeyError):
                await self.manager.queue_received_message("unknown", "msg")
        asyncio.run(run())
