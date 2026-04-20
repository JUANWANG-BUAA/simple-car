#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Minimal HTTP bridge server skeleton for Python 2 / ROS Melodic deployment.

This intentionally uses only the Python standard library so it can run in a
plain Ubuntu 18.04 + Python 2.7 environment before ROS integration is added.
"""

import json
import os

try:
    from BaseHTTPServer import BaseHTTPRequestHandler, HTTPServer
except ImportError:  # pragma: no cover
    from http.server import BaseHTTPRequestHandler, HTTPServer

try:
    from urlparse import urlsplit
except ImportError:  # pragma: no cover
    from urllib.parse import urlsplit

try:
    from .runtime import BridgeRuntime
except (ImportError, ValueError):  # pragma: no cover
    from runtime import BridgeRuntime


RUNTIME = BridgeRuntime()


class SensorBridgeHandler(BaseHTTPRequestHandler):
    server_version = "SimpleCarSensorBridge/0.1"

    def do_GET(self):
        path = self._normalized_path()
        if path == "/health":
            self._send_json(200, RUNTIME.health())
            return
        if path == "/status":
            self._send_json(200, RUNTIME.status())
            return
        self._send_json(404, {"ok": False, "message": "not found"})

    def do_POST(self):
        path = self._normalized_path()
        body = self._read_json_body()

        if path == "/start":
            self._send_json(200, RUNTIME.start())
            return
        if path == "/stop":
            self._send_json(200, RUNTIME.stop())
            return
        if path == "/record":
            self._send_json(200, RUNTIME.record())
            return
        if path == "/stop_record":
            self._send_json(200, RUNTIME.stop_record())
            return
        if path == "/replay":
            self._send_json(
                200,
                RUNTIME.replay(
                    bag_file=body.get("bag_file"),
                    loop=body.get("loop", False),
                ),
            )
            return
        if path == "/stop_replay":
            self._send_json(200, RUNTIME.stop_replay())
            return
        if path == "/kill_all":
            self._send_json(200, RUNTIME.kill_all())
            return

        self._send_json(404, {"success": False, "message": "not found"})

    def log_message(self, fmt, *args):
        return

    def _normalized_path(self):
        parsed = urlsplit(self.path)
        return parsed.path or self.path.split("?", 1)[0]

    def _read_json_body(self):
        length = int(self.headers.get("Content-Length", "0") or "0")
        if length <= 0:
            return {}
        raw = self.rfile.read(length)
        if not raw:
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except (TypeError, ValueError):
            return {}

    def _send_json(self, status_code, payload):
        raw = json.dumps(payload)
        if not isinstance(raw, bytes):
            raw = raw.encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


def main():
    host = os.environ.get("SIMPLECAR_SENSOR_BRIDGE_HOST", "127.0.0.1")
    port = int(os.environ.get("SIMPLECAR_SENSOR_BRIDGE_PORT", "17831"))
    server = HTTPServer((host, port), SensorBridgeHandler)
    try:
        print("sensor bridge listening on %s:%s" % (host, port))
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
