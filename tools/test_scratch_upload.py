import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import zipfile

from scratch_upload import prepare


class ScratchUploadTests(unittest.TestCase):
    source = Path(__file__).resolve().parents[1] / "Mini Airways.sb3"

    def test_only_snapshot_and_detached_editor_action_change(self):
        with TemporaryDirectory() as directory:
            output = Path(directory) / "upload.sb3"
            prepare(self.source, output, 582)
            with zipfile.ZipFile(self.source) as base, zipfile.ZipFile(output) as upload:
                self.assertEqual(upload.namelist(), base.namelist())
                for name in base.namelist():
                    if name != "project.json":
                        self.assertEqual(upload.read(name), base.read(name))
                expected = json.loads(base.read("project.json"))
                record = expected["targets"][2]["variables"]["VpublishedPax"]
                self.assertEqual(record, ["publishedPax", 0])
                record[1] = 582
                actual = json.loads(upload.read("project.json"))
                for block in expected["targets"][1]["blocks"].values():
                    if block.get("topLevel"):
                        block["y"] += 300
                sensor = actual["targets"][1]
                button = sensor["blocks"].pop("restoreButton")
                self.assertEqual(button["opcode"], "event_broadcast")
                self.assertEqual(
                    button["inputs"],
                    {"BROADCAST_INPUT": [1, [11, "Restore record", "msg_restore_record"]]},
                )
                self.assertTrue(button["topLevel"])
                self.assertEqual((button["x"], button["y"]), (45, 45))
                self.assertIsNone(button["parent"])
                self.assertIsNone(button["next"])
                note = sensor["comments"].pop("restoreNote")
                self.assertIn("582 PAX", note["text"])
                self.assertEqual(actual, expected)
            with self.assertRaises(FileExistsError):
                prepare(self.source, output, 600)
            with self.assertRaises(ValueError):
                prepare(output, Path(directory) / "another.sb3", 26)

    def test_invalid_record(self):
        for value in (0, -1, 1.5, 10_000_000, True, "123"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                prepare(self.source, None, value)
