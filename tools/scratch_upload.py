"""Keep a verified public best visible when updating an existing Scratch project."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import zipfile


def prepare(project, output, best):
    """Change just the read-only local record in a clean release copy."""
    if type(best) is not int or not 1 <= best <= 9_999_999:
        raise ValueError("Expected a verified whole passenger count from 1 to 9999999")
    with zipfile.ZipFile(project) as source:
        data = json.loads(source.read("project.json"))
        dispatch = next(t for t in data["targets"] if t["name"] == "Dispatch")
        record = dispatch["variables"]["VpublishedPax"]
        if record != ["publishedPax", 0]:
            raise ValueError("Use a clean release with an empty local record")
        record[1] = best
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
