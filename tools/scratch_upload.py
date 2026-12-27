"""Keep a verified public best visible when updating an existing Scratch project."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile


def prepare(project, output, best):
    """Set the local record and expose the editor-only recovery action."""
    if type(best) is not int or not 1 <= best <= 9_999_999:
        raise ValueError("Expected a verified whole passenger count from 1 to 9999999")
    with zipfile.ZipFile(project) as source:
        data = json.loads(source.read("project.json"))
        dispatch = next(t for t in data["targets"] if t["name"] == "Dispatch")
        record = dispatch["variables"]["VpublishedPax"]
        if record != ["publishedPax", 0]:
            raise ValueError("Use a clean release with an empty local record")
        record[1] = best
        # An unattached stack can only be run by clicking it in the editor.
        # Leave the Stage's cloud value at zero so a real response is visible.
        stage = next(t for t in data["targets"] if t["isStage"])
        sensor = next(t for t in data["targets"] if t["name"] == "Airport input")
        message = "msg_restore_record"
        if (
            stage["broadcasts"].get(message) != "Restore record"
            or stage["variables"]["VworldPax"] != ["☁ World best PAX", 0, True]
            or "restoreButton" in sensor["blocks"]
        ):
            raise ValueError("Expected a clean release with record recovery support")
        # The editor initially selects Airport input. Leave the button in
        # view, above the original layout, with room for its instructions.
        for block in sensor["blocks"].values():
            if block.get("topLevel"):
                block["y"] += 300
        sensor["blocks"]["restoreButton"] = dict(
            opcode="event_broadcast",
            next=None,
            parent=None,
            inputs={"BROADCAST_INPUT": [1, [11, "Restore record", message]]},
            fields={},
            shadow=False,
            topLevel=True,
            x=45,
            y=45,
        )
        sensor["comments"]["restoreNote"] = dict(
            blockId=None,
            x=45,
            y=110,
            width=402,
            height=176,
            minimized=False,
            text=(
                f"Publisher only · {best:,} PAX\n\n"
                "Save the project first. Check the cloud log for a newer high. "
                "If this record still stands and the cloud value is lower, "
                "click the yellow block above once. Wait eight seconds, "
                "then check World best in a fresh tab."
            ),
        )
        raw = json.dumps(data, separators=(",", ":")).encode()
        if len(raw) >= 5_000_000:
            raise ValueError("Scratch JSON size limit")
        # Never overwrite an existing SB3 or populate a cloud variable.
        with zipfile.ZipFile(output, "x") as dest:
            for entry in source.infolist():
                body = raw if entry.filename == "project.json" else source.read(entry)
                dest.writestr(entry, body)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--best", required=True, type=int, help="Highest verified Scratch PAX")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    subprocess.run([sys.executable, "audit.py"], check=True, cwd=root)
    output = root / "dist" / f"Mini-Airways-Scratch-{args.best}.sb3"
    output.parent.mkdir(exist_ok=True)
    prepare(root / "Mini Airways.sb3", output, args.best)
    print(output)
