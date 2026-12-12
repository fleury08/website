import base64
import unittest

from . import qrcode_tool


class TestQrCodeTool(unittest.TestCase):
    def test_qrgenerator(self):
        obj = qrcode_tool.QrCodeContainer(text="test")
        data = qrcode_tool.generate_qrcode(obj)
        self.assertIsInstance(data, bytes)
        decoded = base64.b64decode(data)
        self.assertEqual(
            decoded[:8],
            b"\x89PNG\r\n\x1a\n",
            "generate_qrcode must return base64 of a PNG",
        )
        render = ",".join(["data:image/png;base64", data.decode("utf-8")])
        self.assertTrue(render.startswith("data:image/png;base64"))

    def test_qrgenerator_unicode(self):
        obj = qrcode_tool.QrCodeContainer(text="https://jstanek.cz/?p=ěščřž")
        decoded = base64.b64decode(qrcode_tool.generate_qrcode(obj))
        self.assertEqual(decoded[:8], b"\x89PNG\r\n\x1a\n")
