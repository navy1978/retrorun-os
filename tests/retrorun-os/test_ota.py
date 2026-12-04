import hashlib
import io
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import runpy
import tempfile
import threading
import unittest
from unittest.mock import patch


WORKER = (Path(__file__).resolve().parents[2] /
          "distributions/RetroRunOS/packages/retrorun-system/sources/retrorun-ota")


class Response(io.BytesIO):
    status = 206
    headers = {"Content-Range": "bytes 4-7/8"}


class FirmwareUpdateTest(unittest.TestCase):
    def setUp(self):
        self.api = runpy.run_path(str(WORKER))
        self.config = self.api["run"].__globals__

    def test_release_order_and_channel(self):
        version = self.api["version_key"]
        self.assertLess(version("1.0.0-rc.2"), version("1.0.0-rc.11"))
        self.assertLess(version("1.0.0-rc.11"), version("1.0.0"))
        version_name = "1.0.1-rc.2"
        asset = f"RetroRunOS-RG351MP.aarch64-{version_name}.tar"
        entry = {"asset": asset, "size": 8, "staging": 40, "sha256": "a" * 64}
        release = {"draft": False, "prerelease": True, "tag_name": "v" + version_name,
                   "assets": [{"name": "ota-manifest.json"}, {"name": asset, "size": 8}]}
        manifest = {"schema": 1, "version": version_name, "targets": {"RG351MP": entry}}
        discover = self.api["discover"]
        with patch.dict(self.config, {"get_json": lambda url: [release] if "api.github" in url else manifest}):
            self.assertEqual(list(discover("RG351MP", "1.0.0", False)), [])
            self.assertEqual(list(discover("RG351V", "1.0.0", True)), [])
            self.assertEqual(next(discover("RG351MP", "1.0.0", True))["asset"], asset)

    def test_prerelease_feed_uses_loopback(self):
        version = "1.0.0-rc.3"
        asset = f"RetroRunOS-RG351MP.aarch64-{version}.tar"
        manifest = {"schema": 1, "version": version, "targets": {"RG351MP": {
            "asset": asset, "size": 8, "staging": 40, "sha256": "a" * 64}}}

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path != "/ota-manifest.json":
                    self.send_error(404)
                    return
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps(manifest).encode())

            def log_message(self, *_):
                pass

        with tempfile.TemporaryDirectory() as directory, ThreadingHTTPServer(("127.0.0.1", 0), Handler) as host:
            port = Path(directory) / "port"
            port.write_text(str(host.server_port))
            thread = threading.Thread(target=host.serve_forever)
            thread.start()
            try:
                with patch.dict(self.config, {"TEST_PORT": port}):
                    self.assertIsNone(self.api["test_feed"](False))
                    offers = list(self.api["discover"]("RG351MP", "1.0.0-rc.2", True))
                    self.assertEqual(offers[0]["url"], f"http://127.0.0.1:{host.server_port}/{asset}")
                    self.assertEqual(list(self.api["discover"]("RG351MP", version, True)), [])
            finally:
                host.shutdown()
                thread.join()

    def test_appledouble_metadata_does_not_block_install(self):
        with tempfile.TemporaryDirectory() as directory:
            storage = Path(directory)
            games = storage / "roms"
            inbox = games / "update"
            inbox.mkdir(parents=True)
            (storage / ".update").mkdir()
            ota_inbox = games / ".retrorun-ota/install"
            ota_inbox.mkdir(parents=True)
            (ota_inbox / "._rc7.tar").touch()
            (inbox / "._RetroRunOS-RG351P.aarch64-1.0.0-rc.6.tar").touch()
            (storage / ".update" / "._KERNEL").touch()
            with patch.dict(self.config, {"GAMES": games, "STORAGE": storage, "INBOX": ota_inbox}):
                pending = self.api["update_inbox_busy"]
                self.assertFalse(pending())
                (inbox / "RetroRunOS-RG351P.aarch64-1.0.0-rc.6.tar").touch()
                self.assertTrue(pending())

    def test_resume_and_verify_before_download_can_enter_inbox(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            part, ready = root / "asset.part", root / "asset.ready"
            part.write_bytes(b"abcd")
            entry = {"size": 8, "staging": 8, "sha256": hashlib.sha256(b"abcdefgh").hexdigest(),
                     "url": "https://example.com/firmware.tar"}
            with patch.dict(self.config, {"GAMES": root, "STORAGE": root}), patch(
                "urllib.request.urlopen", return_value=Response(b"efgh")
            ) as urlopen, patch("builtins.print"):
                self.api["download"](entry, part, ready)
                self.assertEqual(urlopen.call_args.args[0].get_header("Range"), "bytes=4-")
            self.assertEqual(ready.read_bytes(), b"abcdefgh")
            self.assertFalse(part.exists())


if __name__ == "__main__":
    unittest.main()
