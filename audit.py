"""Check the Pen project, its single score variable and publication metadata."""

import hashlib
import music
from art import layout, sector_costs, thresholds
from codec import alphabet
from terrain import terrain_lists
import json
import re
import struct
import zipfile
from pathlib import Path


if not __debug__:
    raise RuntimeError("Run the publication checks with Python assertions enabled")


def scan(name, raw):
    patterns = [
        # Allow links such as scratch.mit.edu/users/... in the credits.
        rb"(?<![\w.-])/(?:Users|home|Volumes|private/(?:var|tmp))/",
        rb"[A-Za-z]:[\\/]+Users[\\/]+",
        rb"file://",
        rb"@(?:gmail|outlook|icloud|hotmail|yahoo|protonmail)\.",
        rb"gh[pousr]_[A-Za-z0-9]{20,}",
        rb"github_pat_[A-Za-z0-9_]{20,}",
        rb"https?://[^/\s:@]+:[^/\s]+@",
        rb"(?i:sessionid|api[_-]?key|access[_-]?token|password)\s*[=:]\s*['\"]?[\w+-]{12,}",
        rb"-----BEGIN [A-Z ]*PRIVATE KEY",
        rb"sk-[a-zA-Z0-9_-]{28,}",
        rb"(?:AKIA|ASIA)[A-Z0-9]{16}",
    ]
    for p in patterns:
        if re.search(p, raw, re.I):
            raise ValueError(f"Review {name} for sensitive metadata")


for directory in (".", "tools", ".github/workflows"):
    for path in Path(directory).glob("*"):
        if path.is_file() and path.suffix != ".sb3" and path.name != "audit.py":
            scan(path, path.read_bytes())
for path in Path("docs").rglob("*"):
    if path.is_file():
        if path.suffix == ".png":
            assert not any(
                k in path.read_bytes() for k in (b"eXIf", b"iTXt", b"tEXt", b"zTXt")
            ), path.name
        else:
            scan(path.name, path.read_bytes())
for path in Path("music").glob("*.md"):
    scan(path.name, path.read_bytes())


def audit(label):
    defaults = {"L" + k: v for k, v in terrain_lists().items()}
    defaults.update(
        LUnlock=thresholds, LSectorCost=sector_costs, LAlphabet=list(alphabet)
    )
    for axis, key in enumerate(("LChartX", "LChartY")):
        defaults[key] = [pt[axis] for i in range(len(thresholds)) for pt in layout(i)]
        assert len(defaults[key]) == 8 * 24
    with zipfile.ZipFile(label) as z:
        assert not z.comment, "Unexpected ZIP comment"
        for entry in z.infolist():
            assert not entry.comment and not entry.extra, "Unexpected file metadata"
            if entry.filename == "project.json":
                assert entry.file_size < 5000000, "Scratch JSON size limit"
            else:
                assert re.fullmatch(r"[0-9a-f]{32}\.(png|mp3|wav)", entry.filename)
                assert entry.file_size < 10000000, "Scratch asset size limit"
        assert z.testzip() is None
        raw = z.read("project.json")
        p = json.loads(raw)
        scan(label, json.dumps(p, ensure_ascii=False).encode())
        assert p["meta"]["agent"] == "Scratch", "Use the clean generator build"
        assert p["extensions"] == ["pen"]
        assert all(not m["visible"] and not m["value"] for m in p["monitors"])
        assert [t["name"] for t in p["targets"]] == [
            "Stage",
            "Airport input",
            "Dispatch",
        ]
        stage, sensor, dispatch = p["targets"]
        for key in ("variables", "lists"):
            assert stage[key].keys().isdisjoint(sensor[key])
            assert stage[key].keys().isdisjoint(dispatch[key])
        assert stage["volume"] == music.volume
        assert [s["name"] for s in stage["sounds"]] == list(music.tracks)
        assert [s["name"] for s in dispatch["sounds"]] == ["Signal"]
        assert not sensor["sounds"]
        assert set(Path("music").glob("*.mp3")) == set(map(music.file, music.tracks))
        assert len({s["assetId"] for s in stage["sounds"]}) == len(music.tracks)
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
        for key, values in defaults.items():
            assert dispatch["lists"][key][1] == values, key
        expected = {"project.json"}
        ids = set()
        largest = 0
        cloud_id = "VworldPax"
        cloud_name = "☁ World best PAX"
        assert stage["variables"][cloud_id] == [cloud_name, 0, True]
        assert dispatch["variables"]["VpublishedPax"] == ["publishedPax", 0]
        writes = []
        restore_key = "msg_restore_record"
        assert stage["broadcasts"][restore_key] == "Restore record"
        restore_hats = []
        for target in p["targets"]:
            for key, var in target["variables"].items():
                if key == cloud_id:
                    assert target is stage
                else:
                    assert len(var) == 2 and var[1] == 0 and not var[0].startswith("☁")
            assert all(v[1] == defaults.get(k, []) for k, v in target["lists"].items())
            for art in target["costumes"] + target["sounds"]:
                filename = art["md5ext"]
                expected.add(filename)
                content = z.read(filename)
                largest = max(largest, len(content))
                assert (
                    hashlib.md5(content).hexdigest()
                    == art["assetId"]
                    == filename.split(".")[0]
                )
                if filename.endswith(".png"):
                    assert not any(
                        t in content for t in (b"eXIf", b"iTXt", b"tEXt", b"zTXt")
                    )
                elif filename.endswith(".mp3"):
                    assert target is stage and art["dataFormat"] == "mp3"
                    assert content == music.file(art["name"]).read_bytes()
                    assert art["rate"] == music.rate
                    assert art["sampleCount"] == music.samples(len(content))
                    # Frame-only audio. No artwork, encoder tags, file paths or
                    # ID3v1/ID3v2 blocks at either end of a track.
                    assert all(
                        content[i : i + 4] == bytes.fromhex("fff384c4")
                        for i in range(0, len(content), music.frame_size)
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
                if b["opcode"] == "event_broadcast":
                    kind, name, key = b["inputs"]["BROADCAST_INPUT"][1]
                    assert kind == 11 and stage["broadcasts"][key] == name
                    assert key != restore_key, "No automatic record restoration"
                if b["opcode"] == "event_whenbroadcastreceived":
                    name, key = b["fields"]["BROADCAST_OPTION"]
                    assert stage["broadcasts"][key] == name
                    if key == restore_key:
                        assert target is dispatch
                        restore_hats.append(b)
                if b["opcode"] == "procedures_call":
                    assert b["mutation"]["proccode"] in definitions
                variable = b["fields"].get("VARIABLE", ["", ""])[1]
                assert variable != "VpublishedPax", "The publisher's record is read-only"
                if variable == cloud_id:
                    assert b["fields"]["VARIABLE"][0] == cloud_name
                    assert target is dispatch and b["opcode"] == "data_setvariableto"
                    root = b
                    while root["parent"]:
                        root = blocks[root["parent"]]
                    writes.append((root, b["inputs"]["VALUE"][1]))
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
        # The editor-only receiver and normal play may each write one score.
        assert len(restore_hats) == 1 and len(writes) == 2
        assert [v for root, v in writes if root is restore_hats[0]] == [
            [12, "publishedPax", "VpublishedPax"]
        ]
        assert [v for root, v in writes if root is not restore_hats[0]] == [
            [12, "earnedBest", "VearnedBest"]
        ]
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
