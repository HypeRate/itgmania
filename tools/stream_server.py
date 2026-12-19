#!/usr/bin/env python3
"""Serve the optional OBS pulse band on loopback; Python standard library only."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from socketserver import TCPServer
from urllib.parse import urlsplit
import webbrowser
try:
    from .itg_paths import resolve_layout
    from .runtime import asset_root, VERSION
except ImportError:
    from itg_paths import resolve_layout
    from runtime import asset_root, VERSION

ROOT = asset_root()
ASSETS = {
    "/overlay": ("overlay.html", "text/html; charset=utf-8"),
    "/preview": ("overlay.html", "text/html; charset=utf-8"),
    "/overlay.css": ("overlay.css", "text/css; charset=utf-8"),
    "/overlay.mjs": ("overlay.mjs", "text/javascript; charset=utf-8"),
    "/history.mjs": ("history.mjs", "text/javascript; charset=utf-8"),
    "/client.mjs": ("client.mjs", "text/javascript; charset=utf-8"),
    "/": ("index.html", "text/html; charset=utf-8"),
    "/setup.css": ("setup.css", "text/css; charset=utf-8"),
}


class LocalHTTPServer(ThreadingHTTPServer):
    def server_bind(self):
        # A numeric loopback address needs no reverse DNS. HTTPServer's default
        # getfqdn() can stall startup on Macs with slow resolver/VPN settings.
        TCPServer.server_bind(self)
        self.server_name = "localhost"
        self.server_port = self.server_address[1]


def read_session(data_dir, config_path):
    """Use the ID already entered in-game; never write settings or pulse data."""
    try:
        raw = json.loads((data_dir / "Save/HypeRate.json").read_text(encoding="utf-8"))
        device_id = raw.get("id", "") if isinstance(raw, dict) else ""
    except (OSError, ValueError):
        device_id = ""
    if not isinstance(device_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", device_id):
        device_id = ""
    source = config_path.read_text(encoding="utf-8")
    token = re.search(r'apiKey\s*=\s*"([^"\r\n]+)"', source)
    if not token:
        raise ValueError("Missing application key")
    return {"id": device_id, "apiKey": token.group(1)}


def handler_for(data_dir, config_path, asset_dir):
    class Handler(BaseHTTPRequestHandler):
        server_version = "HypeRateLocal/" + VERSION

        def log_message(self, *_):
            pass  # No IDs, credentials, query strings or pulse data in logs.

        def respond(self, status, body, content_type="text/plain; charset=utf-8"):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self' wss://app.hyperate.io; frame-src 'self'; frame-ancestors 'self'; base-uri 'none'; form-action 'none'")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            # Binding to loopback plus Host/Origin checks prevents DNS rebinding
            # and cross-site reads of the local application credential.
            allowed = {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}
            if self.headers.get("Host") not in allowed:
                self.respond(403, b"Local host only"); return
            origin = self.headers.get("Origin")
            if origin and origin not in {"http://" + host for host in allowed}:
                self.respond(403, b"Local origin only"); return
            if self.headers.get("Sec-Fetch-Site") == "cross-site":
                self.respond(403, b"Cross-site request denied"); return
            path = urlsplit(self.path).path
            if path == "/health":
                body = json.dumps({"service": "hyperate-stream", "version": VERSION}).encode()
                self.respond(200, body, "application/json"); return
            if path == "/session":
                try:
                    session = read_session(data_dir, config_path)
                except (OSError, ValueError):
                    self.respond(503, b"Application configuration unavailable"); return
                self.respond(200, json.dumps(session).encode(), "application/json"); return
            asset = ASSETS.get(path)
            if not asset:
                self.respond(404, b"Not found"); return
            try:
                body = (asset_dir / asset[0]).read_bytes()
            except OSError:
                self.respond(503, b"Incomplete overlay package"); return
            self.respond(200, body, asset[1])

    return Handler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8123)
    parser.add_argument("--data-dir", type=Path, help="Data folder containing Save/Preferences.ini")
    parser.add_argument("--game-dir", type=Path, help="Game folder (also detects Portable.ini)")
    parser.add_argument("--interactive", action="store_true", help="Ask for folders if needed")
    parser.add_argument("--no-open", action="store_true", help="Do not open the setup page")
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error("Port must be between 1024 and 65535")
    try:
        data_dir, _ = resolve_layout(args.data_dir, args.game_dir, interactive=args.interactive, need_theme=False)
        read_session(data_dir, ROOT / "addon/Modules/HypeRate/config.lua")
        server = LocalHTTPServer(("127.0.0.1", args.port), handler_for(
            data_dir, ROOT / "addon/Modules/HypeRate/config.lua", ROOT / "stream"))
    except (OSError, ValueError) as error:
        parser.exit(1, "HypeRate: " + str(error) + "\n")
    url = f"http://127.0.0.1:{args.port}"
    print(f"HypeRate Pulsband {VERSION}\nEinrichtung: {url}/\nOBS-Browserquelle: {url}/overlay\nGröße: 1080 x 360\nZum Stoppen Ctrl+C drücken.", flush=True)
    if not args.no_open:
        webbrowser.open(url + "/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nPulsband gestoppt.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
