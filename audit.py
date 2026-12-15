"""Check the offline Pen project, its asset references and publication metadata."""

import hashlib
from terrain import terrain_lists
import json
import re
import struct
import zipfile
from pathlib import Path


def scan(name, raw):
    patterns = [
        rb"/Users/",
        rb"/home/",
        rb"[A-Za-z]:\\Users",
        rb"@(?:gmail|outlook|icloud)\.",
        rb"gh[pousr]_[A-Za-z0-9]{20,}",
        rb"github_pat_[A-Za-z0-9_]{20,}",
        rb"-----BEGIN [A-Z ]*PRIVATE KEY",
        rb"sk-[a-zA-Z0-9_-]{28,}",
        rb"AKIA[A-Z0-9]{16}",
    ]
    for p in patterns:
        if re.search(p, raw, re.I):
            raise ValueError(f"Review {name} for sensitive metadata")


for path in Path(".").iterdir():
    if path.is_file() and path.suffix != ".sb3" and path.name != "audit.py":
        scan(path.name, path.read_bytes())
for path in Path("docs").rglob("*"):
    if path.is_file():
        if path.suffix == ".png":
            assert not any(
                k in path.read_bytes() for k in (b"eXIf", b"iTXt", b"tEXt", b"zTXt")
            ), path.name
        else:
            scan(path.name, path.read_bytes())


def audit(label):
    geometry = {"L" + k: v for k, v in terrain_lists().items()}
    with zipfile.ZipFile(label) as z:
        assert z.testzip() is None
        raw = z.read("project.json")
        scan(label, raw)
        assert len(raw) < 5000000
        p = json.loads(raw)
        assert p["extensions"] == ["pen"]
        assert all(not m["visible"] and not m["value"] for m in p["monitors"])
        assert [t["name"] for t in p["targets"]] == [
            "Stage",
            "Airport input",
            "Dispatch",
        ]
        stage, sensor, dispatch = p["targets"]
        assert not sensor["visible"] and not dispatch["visible"]
        cover = stage["costumes"][stage["currentCostume"]]
        assert cover["name"] == "Thumbnail"
        assert (
            cover["bitmapResolution"],
            cover["rotationCenterX"],
            cover["rotationCenterY"],
        ) == (2, 480, 360)
        preview = z.read(cover["md5ext"])
        assert preview == Path("docs/thumbnail.png").read_bytes()
        assert struct.unpack(">II", preview[16:24]) == (960, 720)
        for key, values in geometry.items():
            assert dispatch["lists"][key][1] == values, key
        expected = {"project.json"}
        ids = set()
        largest = 0
        for target in p["targets"]:
            assert all(len(v) == 2 and v[1] == 0 for v in target["variables"].values())
            assert all(
                not v[1]
                or k in ("LChartX", "LChartY", "LUnlock", "LAlphabet")
                or geometry.get(k) == v[1]
                for k, v in target["lists"].items()
            )
            for art in target["costumes"] + target["sounds"]:
                filename = art["md5ext"]
                expected.add(filename)
                content = z.read(filename)
                largest = max(largest, len(content))
                assert len(content) < 10000000
                assert (
                    hashlib.md5(content).hexdigest()
                    == art["assetId"]
                    == filename.split(".")[0]
                )
                if filename.endswith(".png"):
                    assert not any(
                        t in content for t in (b"eXIf", b"iTXt", b"tEXt", b"zTXt")
                    )
                else:
                    assert filename.endswith(".wav") and b"LIST" not in content
            blocks = target["blocks"]
            assert ids.isdisjoint(blocks)
            ids.update(blocks)
            definitions = [
                b["mutation"]["proccode"]
                for b in blocks.values()
                if b["opcode"] == "procedures_prototype"
            ]
            assert len(definitions) == len(set(definitions))
            for b in blocks.values():
                if b["opcode"] == "procedures_call":
                    assert b["mutation"]["proccode"] in definitions
            roots = [k for k, v in blocks.items() if v["topLevel"]]
            seen = set()

            def visit(k, parent):
                b = blocks[k]
                assert k not in seen and b["parent"] == parent
                seen.add(k)
                op = b["opcode"]
                assert op.split("_")[0] in (
                    "looks",
                    "motion",
                    "sound",
                    "operator",
                    "event",
                    "data",
                    "procedures",
                    "sensing",
                    "control",
                    "pen",
                )
                assert op not in ("sensing_username",)
                if b["next"]:
                    visit(b["next"], k)
                for arg in b["inputs"].values():
                    for piece in arg[1:]:
                        if isinstance(piece, str):
                            visit(piece, k)

            for k in roots:
                visit(k, None)
            assert len(seen) == len(blocks)
        assert expected == set(z.namelist()) and len(expected) == len(z.namelist())
        print(
            label,
            len(ids),
            "blocks",
            len(raw),
            "JSON bytes",
            largest,
            "largest asset",
            len(expected) - 1,
            "unique assets",
        )


audit("Mini Airways.sb3")
