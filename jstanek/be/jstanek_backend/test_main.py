import base64
import unittest
from fastapi.testclient import TestClient
from jstanek_backend import app

client = TestClient(app)


class TestMainApp(unittest.TestCase):
    def test_app_construction(self):
        self.assertIsNotNone(app)
        # app should have at least one route
        self.assertTrue(len(app.routes) > 0)

    def test_root_get(self):
        resp = client.get("/api")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json(), {"Hello": "World"})

    def test_password_happy(self):
        payload = {
            "length": 12,
            "lowercase": True,
            "uppercase": True,
            "numeric": True,
            "special": False,
        }
        resp = client.post("/api/password", json=payload)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertIn("result", data)
        self.assertEqual(len(data["result"]), 12)

    def test_password_length_zero(self):
        payload = {"length": 0}
        resp = client.post("/api/password", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_password_no_class(self):
        payload = {
            "length": 8,
            "lowercase": False,
            "uppercase": False,
            "numeric": False,
            "special": False,
        }
        resp = client.post("/api/password", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_password_missing_body(self):
        resp = client.post("/api/password", json={})
        # Empty options -> generator uses defaults, should succeed
        self.assertEqual(resp.status_code, 200)

    def test_base64_encode_happy(self):
        payload = {"text": "hello"}
        resp = client.post("/api/base64/encode", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["result"], "aGVsbG8=")

    def test_base64_encode_empty(self):
        payload = {"text": ""}
        resp = client.post("/api/base64/encode", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_base64_decode_happy(self):
        payload = {"text": "aGVsbG8="}  # hello
        resp = client.post("/api/base64/decode", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["result"], "hello")

    def test_base64_decode_invalid(self):
        payload = {"text": "!!!notbase64!!!"}
        resp = client.post("/api/base64/decode", json=payload)
        self.assertEqual(resp.status_code, 200)
        # current implementation returns b"" on error -> ""
        self.assertEqual(resp.json()["result"], "")

    def test_hash_happy(self):
        payload = {"text": "test", "alg": "sha-256"}
        resp = client.post("/api/hash", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(
            resp.json()["result"],
            "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
        )

    def test_hash_unsupported(self):
        payload = {"text": "test", "alg": "unknown"}
        resp = client.post("/api/hash", json=payload)
        # Pydantic Literal validation rejects unknown alg -> 422
        self.assertIn(resp.status_code, (400, 422))

    def test_mongo_id_happy(self):
        # 24 hex chars, first 8 = timestamp
        payload = {"object_id": "654575eeeb4cdcc6ccc65f08"}
        resp = client.post("/api/convert/mongodb/id", json=payload)
        self.assertEqual(resp.status_code, 200)
        self.assertIn("result", resp.json())

    def test_mongo_id_bad_length(self):
        payload = {"object_id": "123"}
        resp = client.post("/api/convert/mongodb/id", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_qrcode_happy(self):
        payload = {"text": "hello world"}
        resp = client.post("/api/qrcode", json=payload)
        self.assertEqual(resp.status_code, 200)
        raw = base64.b64decode(resp.json()["result"])
        self.assertEqual(
            raw[:8],
            b"\x89PNG\r\n\x1a\n",
            "qrcode endpoint must return a base64 encoded PNG",
        )

    def test_qrcode_missing_text(self):
        payload = {"text": ""}
        resp = client.post("/api/qrcode", json=payload)
        self.assertEqual(resp.status_code, 400)

    def test_qrcode_too_long(self):
        payload = {"text": "a" * 2049}
        resp = client.post("/api/qrcode", json=payload)
        self.assertEqual(resp.status_code, 400)
