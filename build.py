"""Compile a small Python subset to editable Scratch 3 stacks."""

import ast as a, base64, hashlib, io, json, math, os, struct, subprocess, wave, zipfile
from art import images, save
from thumbnail import thumbnail
from pathlib import Path
import display, codec, music

code = display.lower(
    a.parse(
        "\n".join(
            Path(module).read_text()
            for module in (
                "network.py",
                "camera.py",
                "movement.py",
                "checkpoints.py",
                "sectors.py",
            )
        )
        + codec.source()
    )
)
assets = {}


def target(name, stage=False):
    t = dict(
        isStage=stage,
        name=name,
        variables={},
        lists={},
        broadcasts={},
        blocks={},
        comments={},
        currentCostume=0,
        costumes=[],
        sounds=[],
        volume=75,
        layerOrder=int(not stage),
    )
    if stage:
        t.update(
            tempo=60, videoTransparency=50, videoState="off", textToSpeechLanguage=None
        )
    else:
        t.update(
            visible=False,
            x=0,
            y=0,
            size=100,
            direction=90,
            draggable=False,
            rotationStyle="all around",
        )
    return t


stage = target("Stage", True)
sprite = target("Dispatch")

stage["volume"] = music.volume
for title in music.tracks:
    audio = music.file(title).read_bytes()
    key = hashlib.md5(audio).hexdigest()
    assets[key + ".mp3"] = audio
    stage["sounds"].append(
        dict(
            name=title,
            assetId=key,
            md5ext=key + ".mp3",
            rate=music.rate,
            sampleCount=music.samples(len(audio)),
            dataFormat="mp3",
            format="",
        )
    )

buf = io.BytesIO()
with wave.open(buf, "wb") as wavefile:
    wavefile.setparams((1, 2, 22050, 0, "NONE", "NONE"))
    for i in range(6300):
        t = i / 22050
        sample = math.sin(t * math.pi * 2 * 660) * math.exp(-22 * t)
        if t > 0.084:
            sample += math.sin((t - 0.084) * math.pi * 2 * 990) * math.exp(
                -22 * (t - 0.084)
            )
        wavefile.writeframesraw(struct.pack("<h", round(5500 * sample)))
key = hashlib.md5(buf.getvalue()).hexdigest()
assets[key + ".wav"] = buf.getvalue()
sprite["sounds"].append(
    dict(
        name="Signal",
        assetId=key,
        md5ext=key + ".wav",
        rate=22050,
        sampleCount=6300,
        dataFormat="wav",
        format="",
    )
)


def fonts():
    # A missing typeface otherwise produces transparent text stamps.
    custom = os.environ.get("MA_FONT_DIR")
    locations = (
        [Path(custom)]
        if custom
        else [
            Path("/System/Library/Fonts/Supplemental"),
            Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts",
            Path("/usr/share/fonts/truetype/msttcorefonts"),
            Path("/usr/share/fonts/truetype/liberation2"),
            Path("/usr/share/fonts/truetype/liberation"),
            Path("/usr/share/fonts/liberation-sans"),
        ]
    )
    for folder in locations:
        if not folder.is_dir():
            continue
        files = {f.name.lower(): str(f) for f in folder.glob("*.ttf")}
        for family, regular, bold in [
            ("Arial", "arial.ttf", "arial bold.ttf"),
            ("Arial", "arial.ttf", "arialbd.ttf"),
            ("Arial", "arial.ttf", "arial_bold.ttf"),
            (
                "Liberation Sans",
                "liberationsans-regular.ttf",
                "liberationsans-bold.ttf",
            ),
        ]:
            if regular in files and bold in files:
                return family, [files[regular], files[bold]]
    raise RuntimeError(
        "Set MA_FONT_DIR to a folder with Arial or Liberation Sans regular and bold TTF files."
    )


# Pen strokes live only in a running session. A fresh load shows this backdrop.
save("Thumbnail", 480, 360, thumbnail())
family, files = fonts()
renderer = """
const {Resvg} = require('@resvg/resvg-js');
const {files, images} = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
for (const svg of images) {
  const image = new Resvg(svg, {
    font: {loadSystemFonts: false, fontFiles: files},
    fitTo: {mode: 'zoom', value: 2}
  });
  console.log(image.render().asPng().toString('base64'));
}
"""
data = subprocess.check_output(
    ["node", "-e", renderer],
    input=json.dumps(
        {
            "files": files,
            "images": [
                svg.replace('font-family="Arial"', f'font-family="{family}"')
                for svg in images.values()
            ],
        }
    ).encode(),
)
for name, line in zip(images, data.splitlines(), strict=True):
    if name.startswith("line"):
        continue
    raw = base64.b64decode(line)
    key = hashlib.md5(raw).hexdigest()
    assets[key + ".png"] = raw
    w, h = [int.from_bytes(raw[i : i + 4], "big") for i in [16, 20]]
    if name == "Thumbnail":
        # Export the exact backdrop for previewing the project outside Scratch.
        Path("docs").mkdir(exist_ok=True)
        Path("docs/thumbnail.png").write_bytes(raw)
    (stage if name == "Thumbnail" else sprite)["costumes"].append(
        dict(
            name=name,
            assetId=key,
            md5ext=key + ".png",
            dataFormat="png",
            bitmapResolution=2,
            rotationCenterX=w / 2,
            rotationCenterY=h / 2,
        )
    )
B = sprite["blocks"]


def block(op, parent, fields=None, shadow=False, mutation=None):
    id = {"Stage": "s", "Airport input": "h", "Dispatch": "b"}[sprite["name"]] + str(
        len(B)
    )
    B[id] = dict(
        opcode=op,
        parent=parent,
        next=None,
        inputs={},
        fields=fields or {},
        shadow=shadow,
        topLevel=parent is None,
    )
    if mutation:
        B[id]["mutation"] = mutation
    return id


def field(n, ls=False):
    id = ("L" if ls else "V") + n
    # Use the same Stage id and Scratch cloud prefix for the variable,
    # set block and every inlined reporter. Only the score is shared.
    if not ls and n == "worldPax":
        label = "☁ World best PAX"
        stage["variables"].setdefault(id, [label, 0, True])
        return {"VARIABLE": [label, id]}
    if not ls and n in ("musicMuted", "requestedSong", "nowPlaying"):
        stage["variables"].setdefault(id, [n, 0])
        return {"VARIABLE": [n, id]}
    (sprite["lists"] if ls else sprite["variables"]).setdefault(
        id, [n, [] if ls else 0]
    )
    return {"LIST" if ls else "VARIABLE": [n, id]}


def inp(id, key, e, kind=4):
    if isinstance(e, a.Constant):
        v = [1, [10 if isinstance(e.value, str) else kind, str(e.value)]]
    elif isinstance(e, a.Name) and e.id not in sensors:
        v = [3, [12, *field(e.id)["VARIABLE"]], [kind, ""]]
    else:
        b = expr(e, id)
        v = [2, b] if kind == 0 else [3, b, [kind, ""]]
    B[id]["inputs"][key] = v


def make(op, p, args, fields=None):
    id = block(op, p, fields)
    for arg in args:
        inp(id, *arg)
    return id


sensors = {
    "mx": "mousex",
    "my": "mousey",
    "down": "mousedown",
    "clock": "timer",
    "today": "dayssince2000",
    "reply": "answer",
}
ops = {
    a.Add: "add",
    a.Sub: "subtract",
    a.Mult: "multiply",
    a.Div: "divide",
    a.Mod: "mod",
    a.Eq: "equals",
    a.Lt: "lt",
    a.Gt: "gt",
    a.And: "and",
    a.Or: "or",
}


def expr(e, p):
    if isinstance(e, a.Name):
        return block("sensing_" + sensors[e.id], p)
    if isinstance(e, a.Subscript):
        return make("data_itemoflist", p, [("INDEX", e.slice)], field(e.value.id, True))
    if isinstance(e, a.UnaryOp):
        if isinstance(e.op, a.Not):
            return make("operator_not", p, [("OPERAND", e.operand, 0)])
        return expr(a.BinOp(a.Constant(0), a.Sub(), e.operand), p)
    if isinstance(e, a.Call):
        n = e.func.id
        if n == "contains":
            return make(
                "operator_contains",
                p,
                [("STRING1", e.args[0], 10), ("STRING2", e.args[1], 10)],
            )
        if n == "letter":
            return make(
                "operator_letter_of",
                p,
                [("LETTER", e.args[0]), ("STRING", e.args[1], 10)],
            )
        if n == "length":
            return make("operator_length", p, [("STRING", e.args[0], 10)])
        if n == "countof":
            return block("data_lengthoflist", p, field(e.args[0].id, True))
        if n == "indexof":
            return make(
                "data_itemnumoflist",
                p,
                [("ITEM", e.args[1], 10)],
                field(e.args[0].id, True),
            )
        if n in ("space", "key"):
            b = block("sensing_keypressed", p)
            B[b]["inputs"]["KEY_OPTION"] = [
                1,
                block(
                    "sensing_keyoptions",
                    b,
                    {
                        "KEY_OPTION": [
                            "space" if n == "space" else e.args[0].value,
                            None,
                        ]
                    },
                    True,
                ),
            ]
            return b
        if n == "rand":
            return make("operator_random", p, list(zip(["FROM", "TO"], e.args)))
        if n == "join":
            return make(
                "operator_join",
                p,
                [("STRING1", e.args[0], 10), ("STRING2", e.args[1], 10)],
            )
        if n == "round":
            return make("operator_round", p, [("NUM", e.args[0])])
        if n == "exp":
            n = "e ^"
        assert n in ("abs", "sqrt", "atan", "floor", "sin", "cos", "ceiling", "e ^")
        return make("operator_mathop", p, [("NUM", e.args[0])], {"OPERATOR": [n, None]})
    if isinstance(e, a.BoolOp):
        l = e.values[0]
        r = e.values[1] if len(e.values) == 2 else a.BoolOp(e.op, e.values[1:])
        op = e.op
        k = "OPERAND"
        kind = 0
    elif isinstance(e, a.Compare):
        l, r, op = e.left, e.comparators[0], e.ops[0]
        k = "OPERAND"
        kind = 10
    else:
        l, r, op = e.left, e.right, e.op
        k = "NUM"
        kind = 4
    return make(
        "operator_" + ops[type(op)], p, [(k + "1", l, kind), (k + "2", r, kind)]
    )


def mut(n):
    return dict(
        tagName="mutation",
        children=[],
        proccode=n.replace("_", " "),
        argumentids="[]",
        warp="true",
    )


def message(name):
    key = "msg_" + name.lower().replace(" ", "_")
    stage["broadcasts"][key] = name
    return [name, key]


def stack(stmts, p, slot=None):
    for s in stmts:
        if isinstance(s, (a.Assign, a.AugAssign)):
            t = s.targets[0] if isinstance(s, a.Assign) else s.target
            if isinstance(t, a.Subscript):
                b = make(
                    "data_replaceitemoflist",
                    p,
                    [("INDEX", t.slice), ("ITEM", s.value, 10)],
                    field(t.value.id, True),
                )
            else:
                b = make(
                    (
                        "data_setvariableto"
                        if isinstance(s, a.Assign)
                        else "data_changevariableby"
                    ),
                    p,
                    [("VALUE", s.value, 10)],
                    field(t.id),
                )
        elif isinstance(s, (a.For, a.If, a.While)):
            if isinstance(s, a.If):
                b = make(
                    "control_if_else" if s.orelse else "control_if",
                    p,
                    [("CONDITION", s.test, 0)],
                )
            elif isinstance(s, a.For):
                b = make("control_repeat", p, [("TIMES", s.iter.args[0], 6)])
            else:
                b = block("control_forever", p)
            stack(s.body, b, "SUBSTACK")
            if s.orelse:
                stack(s.orelse, b, "SUBSTACK2")
        else:
            c = s.value
            n = c.func.id
            args = c.args
            if n in ["clear", "append"]:
                b = make(
                    "data_" + ("deletealloflist" if n == "clear" else "addtolist"),
                    p,
                    [] if n == "clear" else [("ITEM", args[1], 10)],
                    field(args[0].id, True),
                )
            elif n in ("reveal", "conceal"):
                b = block(
                    "data_showlist" if n == "reveal" else "data_hidelist",
                    p,
                    field(args[0].id, True),
                )
            elif n == "ask":
                b = make("sensing_askandwait", p, [("QUESTION", args[0], 10)])
            elif n == "broadcast":
                b = block("event_broadcast", p)
                B[b]["inputs"]["BROADCAST_INPUT"] = [1, [11, *message(args[0].value)]]
            elif n == "stop_stage_threads":
                assert sprite["isStage"]
                b = block(
                    "control_stop",
                    p,
                    {"STOP_OPTION": ["other scripts in stage", None]},
                    mutation=dict(tagName="mutation", children=[], hasnext="true"),
                )
            elif n == "listen":
                b = block("sound_playuntildone", p)
                B[b]["inputs"]["SOUND_MENU"] = [
                    3,
                    [12, *field(args[0].id)["VARIABLE"]],
                    block(
                        "sound_sounds_menu",
                        b,
                        {"SOUND_MENU": [music.tracks[0], None]},
                        True,
                    ),
                ]
            elif n == "paint":
                b = block("pen_setPenColorToColor", p)
                B[b]["inputs"]["COLOR"] = [1, [9, args[0].value]]
            elif n == "play":
                b = block("sound_play", p)
                B[b]["inputs"]["SOUND_MENU"] = [
                    1,
                    block(
                        "sound_sounds_menu", b, {"SOUND_MENU": ["Signal", None]}, True
                    ),
                ]
            elif n == "native_ghost":
                b = make(
                    "looks_seteffectto",
                    p,
                    [("VALUE", args[0])],
                    {"EFFECT": ["GHOST", None]},
                )
            elif n == "clone":
                b = block("control_create_clone_of", p)
                B[b]["inputs"]["CLONE_OPTION"] = [
                    1,
                    block(
                        "control_create_clone_of_menu",
                        b,
                        {"CLONE_OPTION": ["_myself_", None]},
                        True,
                    ),
                ]
            elif n == "native_wear":
                b = block("looks_switchcostumeto", p)
                shadow = block(
                    "looks_costume",
                    b,
                    {
                        "COSTUME": [
                            (
                                args[0].value
                                if isinstance(args[0], a.Constant)
                                else "plane"
                            ),
                            None,
                        ]
                    },
                    True,
                )
                B[b]["inputs"]["COSTUME"] = (
                    [1, shadow]
                    if isinstance(args[0], a.Constant)
                    else [
                        3,
                        (
                            expr(args[0], b)
                            if not isinstance(args[0], a.Name)
                            else [12, *field(args[0].id)["VARIABLE"]]
                        ),
                        shadow,
                    ]
                )
            elif n in commands:
                op, *keys = commands[n].split()
                b = make(op, p, list(zip(keys, args)))
            else:
                assert n in names, n
                b = block("procedures_call", p, mutation=mut(n))
        if slot:
            B[p]["inputs"][slot] = [2, b]
            slot = None
        else:
            B[p]["next"] = b
        p = b


commands = dict(
    rest="control_wait DURATION",
    set_volume="sound_setvolumeto VOLUME",
    show="looks_show",
    hide="looks_hide",
    native_size="looks_setsizeto SIZE",
    native_goto="motion_gotoxy X Y",
    native_turn="motion_pointindirection DIRECTION",
    erase="pen_clear",
    native_stamp="pen_stamp",
    lower="pen_penDown",
    lift="pen_penUp",
    width="pen_setPenSizeTo SIZE",
    wear="looks_switchcostumeto COSTUME",
)


def compile_stacks(code):
    global names
    names = [f.name for f in code.body]
    for i, f in enumerate(code.body):
        if f.name == "start":
            b = block("event_whenflagclicked", None)
        elif f.name.startswith("on_"):
            label = f.name[3:].replace("_", " ").capitalize()
            b = block(
                "event_whenbroadcastreceived",
                None,
                {"BROADCAST_OPTION": message(label)},
            )
        elif f.name == "born":
            b = block("control_start_as_clone", None)
        elif f.name == "clicked":
            b = block(
                (
                    "event_whenstageclicked"
                    if sprite["isStage"]
                    else "event_whenthisspriteclicked"
                ),
                None,
            )
        else:
            b = block("procedures_definition", None)
            proto = block(
                "procedures_prototype",
                b,
                shadow=True,
                mutation=dict(mut(f.name), argumentnames="[]", argumentdefaults="[]"),
            )
            B[b]["inputs"]["custom_block"] = [1, proto]
        B[b].update(x=50 + i * 2400, y=50)
        stack(f.body, b)


compile_stacks(code)
from art import layout, thresholds, sector_costs

sprite["lists"]["LUnlock"][1] = thresholds
sprite["lists"]["LSectorCost"][1] = sector_costs
sprite["lists"]["LAlphabet"][1] = list(codec.alphabet)
for axis, key in enumerate(["ChartX", "ChartY"]):
    sprite["lists"]["L" + key][1] = [
        round(pt[axis]) for i in range(len(thresholds)) for pt in layout(i)
    ]
from terrain import terrain_lists

for name, data in terrain_lists().items():
    sprite["lists"]["L" + name][1] = data

dispatch = sprite
sensor = target("Airport input")
sensor["layerOrder"] = 2
sensor["costumes"] = [sprite["costumes"].pop()]
assert sensor["costumes"][0]["name"] == "hit"
sprite = sensor
B = sensor["blocks"]
compile_stacks(a.parse(display.sensors))
# Scratch opens the first sprite's block workspace on import. Keep that
# workspace small and let players opt into the full Dispatch scripts.
# Layer order is independent, so the input targets remain above Dispatch.
sensor_stacks = [b for b in B.values() if b["topLevel"]]
for root, (x, y) in zip(
    sensor_stacks, [(45, 45), (45, 320), (690, 45), (690, 320), (352, 320)], strict=True
):
    root.update(x=x, y=y)
sensor["comments"] = {
    "welcome": dict(
        blockId=None,
        x=325,
        y=45,
        width=318,
        height=225,
        minimized=False,
        text=(
            "Mini Airways\n\nClick the green flag to start. Drag between airports to open a route. "
            "Press V to tilt, M for sectors or Space to pause.\n\n"
            "This sprite catches quick taps. Choose Dispatch to edit the game, map and menus."
        ),
    )
}
targets = [stage, sensor, dispatch]
for section, keys in [
    ("lists", ["LX", "LY", "LOnMap"]),
    ("variables", ["Vmode", "Vports", "Vcaptured", "Vcompact", "Voverview"]),
]:
    for key in keys:
        stage[section][key] = dispatch[section].pop(key)
        sensor[section].pop(key)
# A real stage click can arrive entirely between two Pen redraws.
sprite = stage
B = stage["blocks"]
stage["variables"]["Vtap"] = dispatch["variables"].pop("Vtap")
compile_stacks(a.parse("def clicked():\n    tap = 1\n" + music.source))
for i, root in enumerate(b for b in B.values() if b["topLevel"]):
    root.update(x=[45, 45, 45, 555][i], y=[45, 225, 685, 45][i])
project = dict(
    targets=targets,
    monitors=[
        dict(
            id="LSaveCode",
            mode="list",
            opcode="data_listcontents",
            params={"LIST": "SaveCode"},
            spriteName="Dispatch",
            value=[],
            width=364,
            height=78,
            x=58,
            y=134,
            visible=False,
        )
    ],
    extensions=["pen"],
    meta=dict(semver="3.0.0", vm="5.0.300", agent="Scratch"),
)
assets["project.json"] = json.dumps(project, separators=(",", ":")).encode()
print(
    sum(len(t["blocks"]) for t in targets),
    "blocks",
    len(assets["project.json"]),
    "JSON bytes",
    max(map(len, assets.values())),
    "max bytes",
)
with zipfile.ZipFile("Mini Airways.sb3", "w") as z:
    for k, v in assets.items():
        z.writestr(zipfile.ZipInfo(k), v, zipfile.ZIP_DEFLATED)
