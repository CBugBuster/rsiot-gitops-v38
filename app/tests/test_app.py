from __future__ import annotations

import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from main import DevicesHandler


class DevicesServiceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), DevicesHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base_url = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def get_json(self, path: str) -> tuple[int, dict]:
        try:
            with urlopen(self.base_url + path, timeout=3) as response:
                return response.status, json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_root_identifies_service(self) -> None:
        status, body = self.get_json("/")
        self.assertEqual(status, 200)
        self.assertEqual(body["service"], "devices")
        self.assertIn("version", body)

    def test_health_endpoints(self) -> None:
        for path, state in (("/health/live", "live"), ("/health/ready", "ready")):
            with self.subTest(path=path):
                status, body = self.get_json(path)
                self.assertEqual(status, 200)
                self.assertEqual(body["status"], state)

    def test_device_list_and_lookup(self) -> None:
        status, body = self.get_json("/api/v1/devices")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(body["count"], 1)
        status, device = self.get_json("/api/v1/devices/light-hall")
        self.assertEqual(status, 200)
        self.assertEqual(device["id"], "light-hall")

    def test_unknown_device_returns_404(self) -> None:
        status, body = self.get_json("/api/v1/devices/not-real")
        self.assertEqual(status, 404)
        self.assertEqual(body["error"], "device_not_found")


if __name__ == "__main__":
    unittest.main()
