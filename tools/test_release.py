import hashlib
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from release import latest_tag, notes, plan, publish


class VersionTests(unittest.TestCase):
    def test_first_release(self):
        self.assertIsNone(latest_tag(["beta", "v1.0.0-rc.1"]))
        self.assertEqual(plan(None, False, False), "v1.0.0")

    def test_patch_numbers(self):
        last = latest_tag(["v1.0.9", "v1.0.10", "v2.0.0-rc1", "other", "v0.5.3"])
        self.assertEqual(last, "v1.0.10")
        self.assertEqual(plan(last, False, False), "v1.0.11")
        self.assertEqual(plan("v2.1.0", False, False), "v2.1.1")

    def test_retries_and_older_runs(self):
        for same, older in [(True, True), (True, False), (False, True)]:
            self.assertIsNone(plan("v1.2.3", same, older))

    def test_historical_links_stay_pinned(self):
        text = notes("v1.0.1", "v1.0.0")
        self.assertIn("/blob/v1.0.1/README.md", text)
        self.assertIn("/compare/v1.0.0...v1.0.1", text)
        self.assertIn("Mini-Airways.sb3", text)

    def test_download_and_checksum(self):
        project = b"test project bytes"
        assets = []

        def cli(*args):
            if args[:3] == ("gh", "release", "create"):
                self.assertEqual(args[3], "v1.0.1")
                self.assertEqual(args[args.index("--target") + 1], "tested-commit")
                game, checksum = map(Path, args[4:6])
                self.assertEqual(game.name, "Mini-Airways.sb3")
                self.assertEqual(checksum.name, "SHA256SUMS.txt")
                self.assertEqual(game.read_bytes(), project)
                self.assertEqual(
                    checksum.read_text(),
                    hashlib.sha256(project).hexdigest() + "  Mini-Airways.sb3\n",
                )
                for file in (game, checksum):
                    digest = hashlib.sha256(file.read_bytes()).hexdigest()
                    assets.append({"name": file.name, "digest": "sha256:" + digest})
                return "Test release created offline"
            self.assertEqual(args[:2], ("gh", "api"))
            self.assertTrue(args[2].endswith("/releases/tags/v1.0.1"))
            return json.dumps({"assets": assets})

        with patch("release.run", side_effect=cli):
            publish("v1.0.1", "v1.0.0", "tested-commit", project)

    def test_incomplete_upload_fails_verification(self):
        with patch("release.run", side_effect=["Offline test", '{"assets": []}']):
            with self.assertRaises(RuntimeError):
                publish("v1.0.0", None, "tested-commit", b"test")
