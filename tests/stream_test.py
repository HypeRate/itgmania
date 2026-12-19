import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
import sys
from http.client import HTTPConnection

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
spec = importlib.util.spec_from_file_location("stream_server", ROOT / "tools/stream_server.py")
stream = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stream)


class StreamTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.data = Path(self.temp.name)
        (self.data / "Save").mkdir()
        self.settings = self.data / "Save/HypeRate.json"
        self.settings.write_text(json.dumps({"id":"TestID"}))
        self.config = self.data / "config.lua"
        self.config.write_text('return {apiKey="test-only-not-a-real-key"}')
        self.server = stream.LocalHTTPServer(("127.0.0.1", 0), stream.handler_for(self.data,self.config,ROOT/"stream"))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join()
        self.temp.cleanup()

    def request(self, path, headers=None):
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        connection.request("GET", path, headers=headers or {})
        response = connection.getresponse()
        result = response.status, dict(response.getheaders()), response.read()
        connection.close()
        return result

    def test_reads_existing_id_and_updates_without_writing(self):
        original = self.settings.read_bytes()
        code, headers, body = self.request("/session")
        self.assertEqual(code, 200)
        self.assertEqual(json.loads(body)["id"], "TestID")
        self.assertEqual(headers["Cache-Control"], "no-store")
        self.assertEqual(self.settings.read_bytes(), original)
        self.settings.write_text('{"id":"ChangedID"}')
        self.assertEqual(json.loads(self.request("/session")[2])["id"], "ChangedID")

    def test_missing_invalid_or_incomplete_settings_have_no_id(self):
        for contents in ['{', '[]', '{"id":"bad/ID"}', '{"id":5}']:
            self.settings.write_text(contents)
            self.assertEqual(stream.read_session(self.data,self.config)["id"], "")
        self.settings.unlink()
        self.assertEqual(stream.read_session(self.data,self.config)["id"], "")

    def test_assets_and_preview_serve_without_arbitrary_file_access(self):
        for path, (_, content_type) in stream.ASSETS.items():
            code, headers, body = self.request(path)
            self.assertEqual(code, 200, path)
            self.assertEqual(headers["Content-Type"], content_type)
            self.assertNotIn(b'test-only-not-a-real-key', body)
        for path in ['/../addon/Modules/HypeRate/config.lua','/config.lua','/Save/HypeRate.json','/unknown']:
            self.assertEqual(self.request(path)[0],404)

    def test_cross_site_and_rebinding_requests_are_denied(self):
        for headers in [{"Host":"evil.example"}, {"Origin":"https://evil.example"}, {"Sec-Fetch-Site":"cross-site"}]:
            code, _, body = self.request("/session", headers)
            self.assertEqual(code,403)
            self.assertNotIn(b'test-only-not-a-real-key', body)
        self.assertEqual(self.request("/session",{"Origin":f"http://127.0.0.1:{self.server.server_port}"})[0],200)

    def test_missing_key_returns_sanitized_error(self):
        self.config.write_text('return {}')
        code, _, body = self.request("/session")
        self.assertEqual(code,503)
        self.assertEqual(body,b'Application configuration unavailable')


if __name__ == "__main__":
    unittest.main()
