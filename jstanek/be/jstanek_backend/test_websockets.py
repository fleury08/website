import asyncio
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from starlette.websockets import WebSocketState

import jstanek_backend.websockets as ws_mod
from .connectionmanager import ConnectionManager
from .websockets import router_ws


# [AI ASSISTED CODE]
class FakeWebSocket:
    """Minimal stand-in for the parts of WebSocket the manager touches."""

    def __init__(self):
        self.accepted = False
        self.sent = []
        self.client_state = WebSocketState.CONNECTED

    async def accept(self):
        self.accepted = True

    async def send_json(self, data):
        self.sent.append(data)

    async def close(self):
        self.client_state = WebSocketState.DISCONNECTED


def build_app() -> FastAPI:
    app = FastAPI()
    app.include_router(router_ws)
    return app


class TestWebsocketsRouter(unittest.TestCase):
    def setUp(self):
        self.manager = ConnectionManager()
        self._original_manager = ws_mod.ws_conn_manager
        ws_mod.ws_conn_manager = self.manager
        # raise_server_exceptions=False so we can characterize the 500 responses
        # the manager produces for unknown session ids instead of catching them.
        self.client = TestClient(build_app(), raise_server_exceptions=False)

    def tearDown(self):
        ws_mod.ws_conn_manager = self._original_manager

    def connect_fake(self, session_id: str, websocket: FakeWebSocket) -> None:
        async def run() -> None:
            await self.manager.connect(session_id, websocket)

        asyncio.run(run())

    def test_router_declares_the_expected_ws_paths(self):
        # FastAPI 0.139 keeps included routers unflattened in app.routes, so the
        # router's own route table is the stable thing to assert on. Behaviour is
        # covered by the endpoint tests below.
        self.assertEqual(router_ws.prefix, "/ws")
        # FastAPI 0.139 bakes the prefix into each route's own path.
        paths = sorted(route.path for route in router_ws.routes if hasattr(route, "path"))
        self.assertEqual(paths, ["/ws", "/ws/message", "/ws/message/{session_id}"])

    def test_broadcast_endpoint_fans_out_to_every_connection(self):
        first, second = FakeWebSocket(), FakeWebSocket()
        self.connect_fake("s1", first)
        self.connect_fake("s2", second)
        first.sent.clear()
        second.sent.clear()

        response = self.client.get("/ws/message")

        self.assertEqual(response.status_code, 200)
        body = response.json()
        # ConnectionManager.broadcast returns {"session_ids": [...], "message": <payload>}
        self.assertEqual(sorted(body["session_ids"]), ["s1", "s2"])
        self.assertEqual(body["message"]["message"], "broadcast")
        self.assertEqual(body["message"]["to"], "all")
        self.assertEqual(first.sent[-1]["message"], "broadcast")
        self.assertEqual(second.sent[-1]["message"], "broadcast")

    def test_broadcast_with_no_connections_returns_empty_session_list(self):
        response = self.client.get("/ws/message")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["session_ids"], [])

    def test_send_message_to_user_targets_single_session(self):
        target, other = FakeWebSocket(), FakeWebSocket()
        self.connect_fake("uid123", target)
        self.connect_fake("uid456", other)
        target.sent.clear()
        other.sent.clear()

        response = self.client.get("/ws/message/uid123")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(target.sent[-1]["to"], "uid123")
        self.assertEqual(target.sent[-1]["message"], "only to connection uid123")
        self.assertEqual(other.sent, [], "must not leak to other sessions")

    def test_send_message_to_unknown_session_is_unhandled_server_error(self):
        # Characterization: ConnectionManager.send_message raises KeyError for an
        # unknown session id, so the endpoint answers 500 rather than 404.
        response = self.client.get("/ws/message/does-not-exist")
        self.assertEqual(response.status_code, 500)

    def test_websocket_handshake_announces_connection(self):
        with self.client.websocket_connect("/ws?token=test-token") as ws:
            handshake = ws.receive_json()
            self.assertEqual(handshake["message"], "connected")
            self.assertEqual(handshake["from"], "server")
            self.assertIn("session_id", handshake)
            self.assertIn("timestamp", handshake)
            self.assertEqual(len(self.manager.connections), 1)

    def test_received_text_is_not_queued_because_of_missing_await(self):
        # Characterization of a real bug: websockets.create_webservice calls the
        # coroutine ws_conn_manager.queue_received_message(...) without awaiting
        # it, so nothing ever lands in the per-session queue.
        with self.client.websocket_connect("/ws?token=test-token") as ws:
            handshake = ws.receive_json()
            session_id = handshake["session_id"]
            ws.send_text("payload")
            queue = self.manager.received_messages[session_id]
            self.assertTrue(
                queue.empty(),
                "queue_received_message is never awaited, so the queue stays empty",
            )


if __name__ == "__main__":
    unittest.main()
