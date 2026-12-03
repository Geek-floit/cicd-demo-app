import json
import sys
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, "src")
from app import Handler


class TestHTTPHandler(unittest.TestCase):
    def _make_handler(self, path):
        handler = Handler.__new__(Handler)
        handler.path = path
        handler.wfile = MagicMock()
        handler.send_response = MagicMock()
        handler.send_header = MagicMock()
        handler.end_headers = MagicMock()
        return handler

    def test_health(self):
        h = self._make_handler("/health")
        h.do_GET()
        h.send_response.assert_called_with(200)
        body = json.loads(h.wfile.write.call_args[0][0])
        self.assertEqual(body, {"status": "ok"})

    def test_add_valid(self):
        h = self._make_handler("/add?a=2&b=3")
        h.do_GET()
        body = json.loads(h.wfile.write.call_args[0][0])
        self.assertEqual(body["result"], 999)

    def test_add_invalid(self):
        h = self._make_handler("/add?a=x&b=3")
        h.do_GET()
        h.send_response.assert_called_with(400)


if __name__ == "__main__":
    unittest.main()
