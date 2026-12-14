"""Minimal SmartHome devices HTTP service for Lab 07.

This is a deliberately small stand-in because the original `devices` source
was not present in the supplied Lab 05/06 archives. It proves the full
build -> GHCR -> GitOps delivery path; replace it with the real app if one
is later provided.
"""
from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

SERVICE_NAME = "devices"
APP_VERSION = os.getenv("APP_VERSION", "dev")
STU_ID = os.getenv("STU_ID", "230249")
STU_VARIANT = os.getenv("STU_VARIANT", "38")
PORT = int(os.getenv("PORT", "8118"))

DEVICES = [
    {"id": "thermostat-kitchen", "type": "thermostat", "room": "kitchen", "state": "on", "target_c": 22.0},
    {"id": "light-hall", "type": "light", "room": "hall", "state": "on"},
    {"id": "sensor-bedroom-1", "type": "temperature_sensor", "room": "bedroom", "state": "online"},
]


class DevicesHandler(BaseHTTPRequestHandler):
    server_version = "SmartHomeDevices/1.0"

    def _send_json(self, status: int, payload: dict | list) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802 - BaseHTTPRequestHandler interface
        path = urlparse(self.path).path
        if path == "/":
            self._send_json(200, {
                "service": SERVICE_NAME,
                "version": APP_VERSION,
                "variant": STU_VARIANT,
                "student_id": STU_ID,
                "pod": os.getenv("POD_NAME", "local"),
                "message": "SmartHome devices service is running (CI/CD release 2)",
            })
            return
        if path == "/health/live":
            self._send_json(200, {"status": "live"})
            return
        if path == "/health/ready":
            self._send_json(200, {"status": "ready"})
            return
        if path == "/api/v1/devices":
            self._send_json(200, {"items": DEVICES, "count": len(DEVICES)})
            return
        prefix = "/api/v1/devices/"
        if path.startswith(prefix):
            device_id = unquote(path[len(prefix):])
            device = next((item for item in DEVICES if item["id"] == device_id), None)
            if device is None:
                self._send_json(404, {"error": "device_not_found", "device_id": device_id})
            else:
                self._send_json(200, device)
            return
        self._send_json(404, {"error": "not_found", "path": path})

    def log_message(self, fmt: str, *args) -> None:
        # Keep standard request logs, but without leaking environment values.
        super().log_message(fmt, *args)


def main() -> None:
    server = ThreadingHTTPServer(("0.0.0.0", PORT), DevicesHandler)
    print(f"starting service={SERVICE_NAME} version={APP_VERSION} port={PORT} variant={STU_VARIANT}", flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("stopping service=devices", flush=True)


if __name__ == "__main__":
    main()
