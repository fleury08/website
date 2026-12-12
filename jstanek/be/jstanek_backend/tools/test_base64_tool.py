import unittest

from . import base64_tool


class TestBase64Tool(unittest.TestCase):
    def setUp(self):
        self.test_object = base64_tool.Base64Object(text="test")
        self.test_object_bytes = self.test_object.text.encode("utf-8")
        self.test_encoded = base64_tool.Base64Object(text="dGVzdA==")
        self.test_encoded_bytes = self.test_encoded.text.encode("utf-8")

    def test_base64_encode(self):
        self.assertEqual(
            base64_tool.base64_encode(self.test_object), self.test_encoded_bytes
        )

    def test_base64_decode(self):
        self.assertEqual(
            base64_tool.base64_decode(self.test_encoded), self.test_object_bytes
        )

    def test_base64_encode_empty_text(self):
        obj = base64_tool.Base64Object(text="")
        self.assertRaises(ValueError, base64_tool.base64_encode, obj)

    def test_base64_encode_none_container(self):
        self.assertRaises(ValueError, base64_tool.base64_encode, None)

    def test_base64_decode_empty_text(self):
        obj = base64_tool.Base64Object(text="")
        self.assertEqual(base64_tool.base64_decode(obj), b"")

    def test_base64_decode_none_container(self):
        self.assertEqual(base64_tool.base64_decode(None), b"")

    def test_base64_decode_invalid_input(self):
        obj = base64_tool.Base64Object(text="!!!notbase64!!!")
        self.assertEqual(base64_tool.base64_decode(obj), b"")

    def test_base64_unicode_roundtrip(self):
        original = "こんにちは世界"
        obj_enc = base64_tool.Base64Object(text=original)
        encoded = base64_tool.base64_encode(obj_enc)
        obj_dec = base64_tool.Base64Object(text=encoded.decode("utf-8"))
        decoded = base64_tool.base64_decode(obj_dec)
        self.assertEqual(decoded, original.encode("utf-8"))

