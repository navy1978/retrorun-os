import hashlib
import io
from pathlib import Path
import runpy
import tempfile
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
