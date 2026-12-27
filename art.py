"""Original archipelago charts and instrument artwork. Coordinates in stage units."""

import random, math
import music
from codec import alphabet

images = {}
white = "#ecf6ff"
dim = "#a0b8cc"
mint = "#67efd0"
gold = "#ffc877"
red = "#ff796f"
ink = "#0a1727"
panel = "#172d44"


def save(name, w, h, content):
    images[name] = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="{-w/2} {-h/2} {w} {h}">{content}</svg>'
    )


def rect(x, y, w, h, c, r=0):
    return (
        f'<rect x="{x-w/2}" y="{-y-h/2}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'
    )


def txt(x, y, t, s=11, c=white, anchor="middle", weight=700):
    return f'<text x="{x}" y="{-y+s*.34}" font-family="Arial" font-weight="{weight}" text-anchor="{anchor}" fill="{c}" font-size="{s}">{t}</text>'


def path(d, c, w=1, fill="none"):
    return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="{fill}" stroke-linejoin="round" stroke-linecap="round"/>'


def ring(x, y, r, c, fill="none", w=1):
    return f'<circle cx="{x}" cy="{-y}" r="{r}" stroke="{c}" fill="{fill}" stroke-width="{w}"/>'


def button(x, y, w, t, c=mint):
    if c == gold:
        return rect(x, y, w, 31, "#294158", 10) + txt(x, y, t, 12, white)
    if c == red:
        return rect(x, y, w, 31, "#3e3040", 10) + txt(x, y, t, 12, "#ffafa1")
    return rect(x, y, w, 31, c, 10) + txt(x, y, t, 12, ink)


def plane(x, y, s, angle, c=white):
    return (
        f'<g transform="translate({x} {-y}) rotate({angle}) scale({s})">'
        + path(
            "M11 0 Q10 -2 6 -2 L2 -2 -4 -11 -6 -11 -3 -2 -8 -1 -11 -4 -12 -4 -11 0 -12 4 -11 4 -8 1 -3 2 -6 11 -4 11 2 2 6 2 Q10 2 11 0Z",
            ink,
            1,
            c,
        )
        + "</g>"
    )


def wash(name, upper, lower):
    return f'<defs><linearGradient id="{name}" x1="0" y1="0" x2=".45" y2="1"><stop offset="0" stop-color="{upper}"/><stop offset="1" stop-color="{lower}"/></linearGradient></defs>'


def outline(rng, seed, x, y):
    """One coastline generator, in SVG coordinates, for maps and menus."""
    rx = rng.randint(45, 76)
    ry = rng.randint(37, 57)
    bearing = rng.uniform(-1.3, 1.3)
    u, v = math.cos(bearing), math.sin(bearing)
    phase = rng.uniform(0, 2 * math.pi)
    p = []
    for i in range(96):
        a = math.pi * i / 48
        r = (
            0.84
            + 0.14 * math.sin(3 * a + phase)
            + 0.09 * math.cos(5 * a + x)
            + 0.05 * math.cos(8 * a + phase)
            + 0.025 * math.sin(13 * a + seed)
            + 0.016 * math.sin(19 * a + y)
        )
        dx, dy = rx * r * math.cos(a), ry * r * math.sin(a)
        p.append((dx * u - dy * v, dx * v + dy * u))
    return p


def sector_outline(cell):
    """A shared coastline for each tile icon and its playable terrain."""
    shape = outline(random.Random(208 + cell), cell, cell * 3, 2)
    extent = max(math.hypot(x, y) for x, y in shape)
    return [(x * 79 / extent, y * 79 / extent) for x, y in shape]


def chart(seed, points):
    rng = random.Random(seed)
    out = wash("sea", "#112b41", "#081626") + rect(0, 0, 480, 360, "url(#sea)")
    out += wash("land", "#24465c", "#172e44")
    for x in range(-220, 221, 40):
        for y in range(-120, 121, 40):
            out += ring(x, y, 0.85, "none", "#2a455b")
    for x, y in points:
        p = outline(rng, seed, x, y)
        for scale, col, fill in [
            (1.18, "#1a364b", "none"),
            (1.085, "#244358", "none"),
            (1, "#346077", "url(#land)"),
            (0.72, "#2b475c", "none"),
            (0.50, "#294659", "none"),
        ]:
            out += path(
                "M" + " ".join(f"{x+u*scale:.1f},{-y+v*scale:.1f}" for u, v in p) + "Z",
                col,
                0.72,
                fill,
            )
    return out


regions = [
    "Jade Sound",
    "Amber Strait",
    "Frost Keys",
    "North Shoals",
    "Cinder Bay",
    "Whale Coast",
    "Moon Reef",
    "Star Passage",
]
thresholds = [0, 1200, 3000, 5000, 7500, 10500, 14000, 18000]
codes = "BAY KAI SOL REE OAK FIN ARC LUZ WYN ELM CAP ISL SKY PEB GEM RIO".split()
codes += "ICE AUR PIN FJO DAW DUN COR PLM".split()
sector_costs = [50, 200, 500, 900, 1400, 2000, 2750, 3600]
points = [
    (-95, 26),
    (83, -27),
    (31, 92),
    (-171, -73),
    (169, 61),
    (-171, 92),
    (3, -96),
    (174, -92),
]


outer = [
    (-305, 42),
    (285, -22),
    (-110, 205),
    (139, -210),
    (354, 166),
    (-352, -170),
    (341, -183),
    (-349, 197),
]


def frontier(i):
    # Keep the scheduled islands identical, even in older saved networks.
    rng = random.Random(8749 + 13 * i)
    sites = [
        (-521, 313),
        (6, 348),
        (514, 323),
        (-567, -28),
        (568, 24),
        (-506, -330),
        (-18, -349),
        (521, -310),
    ]
    return [(x + rng.randint(-14, 14), y + rng.randint(-12, 12)) for x, y in sites]


def layout(i):
    if i == 0:
        return points + outer + frontier(i)
    rng = random.Random(i * 513)
    anchors = [
        (-170, 65),
        (-56, 82),
        (58, 80),
        (171, 70),
        (-175, -64),
        (-57, -72),
        (62, -71),
        (176, -65),
    ]
    rng.shuffle(anchors)
    return (
        [(x + rng.randint(-25, 25), y + rng.randint(-22, 18)) for x, y in anchors]
        + outer
        + frontier(i)
    )


def region_map(i):
    # Miniature of the playable inner islands. The first two glow.
    ports = [(-65 + x * 0.26, -9 + y * 0.24) for x, y in layout(i)[:8]]
    (a, b), (c, d) = ports[:2]
    r = path(f"M{a} {-b} L{c} {-d}", mint, 1.2)
    for j, (x, y) in enumerate(ports):
        if j < 2:
            r += ring(x, y, 6, "none", "#67efd032") + ring(x, y, 3, mint, ink, 1.8)
        else:
            r += ring(x, y, 2.4, "none", "#57758c")
    return r


picker = rect(0, 0, 396, 302, ink, 24)
picker += txt(0, 125, "N E W    G A M E", 10, mint)
picker += txt(0, 86, "Choose a region", 28) + txt(
    0, 53, "Connect the islands and keep passengers moving.", 12, dim, weight=400
)
picker += button(95, -77, 117, "Daily run", gold)
picker += (
    txt(-132, -117, "CAREER", 10, dim)
    + txt(9, -117, "BEST", 10, dim)
    + rect(138, -117, 66, 23, panel, 7)
    + txt(138, -117, "Logbook", 11, mint)
)
save("picker", 396, 302, picker)
save(
    "pickerArrows",
    312,
    22,
    path("M-144 -7 L-151 0 -144 7 M144 -7 L151 0 144 7", mint, 2),
)
for i, region in enumerate(regions):
    card = rect(0, -9, 344, 78, panel, 15) + region_map(i)
    card += txt(60, 2, region, 16) + txt(
        60,
        -19,
        ("01  /  STARTER" if i == 0 else f"0{i+1}  /  {thresholds[i]:,} PAX"),
        10,
        dim,
    )
    save("menu" + str(i + 1), 344, 78, f'<g transform="translate(0 -9)">{card}</g>')
save(
    "locked",
    170,
    34,
    rect(0, 0, 166, 31, panel, 10)
    + txt(6, 0, "Locked", 12, dim)
    + path("M-34 -1 V-4 A3.5 3.5 0 0 1 -27 -4 V-1", gold, 1.6)
    + rect(-30.5, -2, 11, 8, gold, 2),
)
save("plane", 26, 26, plane(0, 0, 0.86, 0))
for i, c in enumerate(codes, 1):
    save("code" + str(i), 34, 16, rect(0, 0, 34, 16, ink, 5) + txt(0, 0, c, 11))
for i in range(10):
    save("d" + str(i), 9, 16, txt(0, 0, i, 12))
for i, c in enumerate([mint, gold, red]):
    save(
        "pin" + str(i),
        24,
        20,
        rect(0, 0, 20, 16, c, 8)
        + rect(0, 0, 17.6, 13.6, ink if i != 2 else "#492d3b", 7),
    )
    save(
        "compact" + str(i),
        34,
        34,
        rect(0, 0, 32, 31, c, 10) + rect(0, 0, 29.2, 28.2, ink, 8.5),
    )
for i, code in enumerate(codes, 1):
    save("tag" + str(i), 32, 12, txt(0, 0, code, 9, dim))
# A rotating half ring and a fixed half mask give every capacity value a
# continuous endpoint, without one costume for each possible angle.
rail = "#478b8f"


def dial(face):
    return ring(0, 0, 18.2, "none", face) + ring(0, 0, 16, rail, "none", 1.6)


save("empty", 40, 40, dial(ink) + ring(0, 16, 1.4, mint, mint, 0))
for i, c in enumerate([mint, gold, red]):
    face = ink if i < 2 else "#412437"
    sweep = dial(face)
    sweep += f'<path d="M0 -16 A16 16 0 0 1 0 16" fill="none" stroke="{c}" stroke-width="2.8"/>'
    sweep += ring(0, -16, 1.4, c, c, 0)
    save("sweep" + str(i), 40, 40, sweep)
    mask = f'<path d="M0 -17.8 A17.8 17.8 0 0 0 0 17.8Z" fill="{face}"/>'
    mask += path("M0 -16 A16 16 0 0 0 0 16", rail, 1.6)
    mask += ring(0, 16, 1.4, c, c, 0)
    save("mask" + str(i), 40, 40, mask)
    save("leading" + str(i), 40, 40, path("M0 -16 A16 16 0 0 1 0 16", c, 2.8))
save("pick", 48, 48, ring(0, 0, 22, white, "none", 2))
save("flight", 16, 16, ring(0, 0, 6, mint, ink, 1.5) + ring(0, 0, 1, mint, mint))
for n, t in enumerate(
    [
        "Drag between airports or tap one, then Connect",
        "Choose another airport to connect",
        "Link already open  •  Tap its midpoint",
        "No aircraft or links in reserve",
        "Gate limit  •  Use a permit or close a link",
        "New airport  •  Tap Locate to center it",
        "Upgrade unavailable or at maximum",
        "Terminal full  •  Clear the queue within 20s",
        "Career passengers needed to unlock",
        "Service closes after landing",
        "Choose a new endpoint for the next flight",
        "Network updated",
        "Select a different airport",
        "Incoming demand is rising",
        "Recall extra aircraft before rerouting",
        "Charter complete  •  One seat kit earned",
        "Charter expired",
        "Network restored   •   Press Play to continue",
        "Drag to orbit   •   Tap the four arrows to pan",
        "The other plane will return after landing",
        "Drag to pan   •   Tap the ring to orbit",
    ]
):
    save(
        "tip" + str(n),
        310,
        26,
        rect(0, 0, 310, 26, panel, 10)
        + txt(0, 0, t, 11, gold if n in [2, 3, 4, 6, 7, 8, 12] else mint),
    )


def modal(t, sub, w=394, h=274):
    top = h // 2
    return (
        wash("sheet", "#1b344d", "#13263b")
        + rect(0, 0, w, h, "#2c455b", 21)
        + rect(0, 0, w - 2, h - 2, "url(#sheet)", 20)
        + txt(0, top - 35, t, 23)
        + txt(0, top - 64, sub, 12, dim, weight=400)
    )


save(
    "tip22",
    310,
    26,
    rect(0, 0, 310, 26, panel, 10)
    + txt(0, 0, "Checkpoint restored   •   Press Play to continue", 11, mint),
)


def row(y, labels, primary=None, destructive=None):
    return "".join(
        button(
            (i - (len(labels) - 1) / 2) * 120,
            y,
            111,
            t,
            mint if i == primary else red if i == destructive else gold,
        )
        for i, t in enumerate(labels)
    )


s = modal("Weekly supply", "Fleet and route support added. Choose one bonus.")
for i, (t, d) in enumerate(
    [
        ("Aircraft", "One extra shuttle"),
        ("Gate permit", "One more local link"),
        ("Terminal", "30 more waiting places"),
        ("Seat kit", "12 more seats"),
    ]
):
    x = i % 2 * 178 - 89
    y = 18 - i // 2 * 82
    s += (
        rect(x, y, 164, 70, ink, 10)
        + txt(x, y + 9, t, 15, mint)
        + txt(x, y - 13, d, 11, dim)
    )
save("reward", 480, 360, s)
s = (
    modal("Terminal", "")
    + txt(-90, 73, "Waiting", 11, dim)
    + txt(-17, 73, "/", 11, dim)
    + txt(48, 73, "Gates", 11, dim)
    + txt(91, 73, "/", 11, dim)
)
s += (
    txt(0, 43, "PASSENGERS BY DESTINATION", 10, mint)
    + button(-120, -62, 111, "Connect")
    + row(-104, ["Back"])
)
save("terminal", 480, 360, s)
for paired in (0, 1):
    s = modal(
        "Air service",
        (
            "Seat upgrades apply to the selected plane."
            if paired
            else "The plane returns automatically after landing."
        ),
    )
    s += (
        txt(0, 33, "to", 12, dim)
        + txt(-83, -6, "On board", 11, dim)
        + txt(4, -6, "Seats", 11, dim)
        + txt(91, -6, "Seconds", 11, dim)
        + button(120, -62, 111, "Close link", red)
        + row(-104, ["Back"])
        + (
            button(-120, -104, 111, "Other plane", gold)
            if paired
            else button(120, -104, 111, "Routes", gold)
        )
    )
    save("paired" if paired else "route", 480, 360, s)

# A disabled action explains why it is unavailable even on a touch screen.
# These state numbers are shared by the panel stamps and their input guards.
for key, title, reasons in [
    ("hall", "Hall +30", {0: "No halls", 2: "At limit"}),
    ("gate", "Gate +1", {0: "No permits", 2: "At limit"}),
    ("seat", "Seats +12", {0: "No kits", 2: "At limit", 3: "Returning"}),
    ("extraPlane", "Add plane", {0: "No aircraft", 3: "Change pending"}),
    ("redirect", "Reroute", {0: "Recall one plane", 3: "Change pending"}),
    ("recall", "Recall other", {3: "Change pending"}),
]:
    save(key + "1", 114, 34, button(0, 0, 111, title, gold))
    for state, reason in reasons.items():
        tone = "#a1b1c1"
        save(
            key + str(state),
            114,
            34,
            rect(0, 0, 111, 31, "#354657", 10)
            + rect(0, 0, 109, 29, "#1a2b3b", 9)
            + path("M-45 -1 V-3 A3 3 0 0 1 -39 -3 V-1", "#73889b", 1.4)
            + rect(-42, -2, 9, 7, "#73889b", 1.8)
            + txt(5, 6, title, 11, tone)
            + txt(5, -6, reason, 10, "#9aafc2"),
        )

for n, title, sub in [
    (
        "help",
        "Flight manual",
        "Tap an airport for demand or a route dot for its flights.",
    ),
    (
        "options",
        "Network paused",
        "Autosaves last this session. Export a code to keep your game.",
    ),
    ("lost", "Terminal overflow", "A full terminal went 20 seconds without relief."),
]:
    s = modal(title, sub)
    if n == "help":
        for i, t in enumerate(
            [
                "Drag between ports or tap one, Connect, then another.",
                "Planes shuttle automatically. Transfers use the fastest path.",
                "Mint turns amber at 70%. Red means the hall is full.",
                "3D   /   Drag to orbit. Tap the four arrows to pan.",
                "Space pauses. Use 3x to speed up. Plan while paused.",
                "Arrows pan. Z/X zoom. A/D turn. W/S tilt. F fits the map.",
            ]
        ):
            s += txt(0, 43 - i * 22, t, 11)
        s += row(-104, ["‹ Growth", "Back", "Events ›"])
    elif n == "options":
        s += (
            rect(-143, 102, 84, 26, ink, 9)
            + txt(-143, 102, "Autosaves  ›", 11, mint)
            + rect(144, 102, 70, 26, ink, 9)
            + txt(144, 102, "Music  ›", 11, mint)
            + txt(0, 35, "PASSENGERS DELIVERED", 11, mint)
            + button(-107, 4, 126, "Save Game", gold)
            + row(-90, ["Resume", "Main menu"], primary=0)
            + row(-39, ["Labels", "Effects", "Routes"])
        )
    else:
        s += (
            txt(-112, 46, "Delivered", 11, dim)
            + txt(0, 46, "Transfers", 11, dim)
            + txt(112, 46, "Days", 11, dim)
            + txt(-95, -9, "Overflow at", 11, dim)
            + txt(58, -9, "Charters", 11, dim)
            + button(-61, -48, 202, "Resume checkpoint")
            + button(108, -48, 106, "Autosaves", gold)
            + row(-90, ["Play again", "Main menu"])
        )
    save(n, 480, 360, s)

s = modal("Network events", "Open the menu to save a run or find a crowded route.")
for j, text in enumerate(
    [
        "A full terminal ends the run after 20 seconds.",
        "Tap an edge dot to center a distant airport.",
        "A storm slows flights. A moon marks a departure curfew.",
        "Fly a passenger directly along a charter to earn a seat kit.",
        "Each week adds planes and links. Pick one more bonus.",
        "Add gates or seats from the airport or route panel.",
    ]
):
    s += txt(0, 43 - j * 22, text, 11)
s += button(-120, -104, 111, "‹ Controls", gold) + row(-104, ["Back"])
save("events", 480, 360, s)
s = modal(
    "Sectors &amp; saves", "Press M or tap Sectors to pause and explore your map."
)
for j, text in enumerate(
    [
        "Deliver 50 passengers to open your first sector.",
        "Choose a neighboring tile. Your PAX total stays intact.",
        "Connect the new airport, then press Play to resume.",
        "Every two days, a safe network gets a checkpoint.",
        "Find three recent slots under Menu or Start Game.",
        "Export a save code before closing the project.",
    ]
):
    s += txt(0, 43 - j * 22, text, 11, mint if j == 0 or j == 3 else white)
s += row(-104, ["Back"]) + button(120, -104, 111, "Controls ›", gold)
save("growthGuide", 480, 360, s)
# These labels are shared by Home and Logbook. Their numbers are stamped
# separately so updates never need a variable monitor on the Stage.
cup = path("M-5 -6H5V-2A5 5 0 0 1 -5 -2Z M0 3V6 M-3 6H3", gold, 1.5) + path(
    "M-5 -4H-8Q-8 1 -4 1 M5 -4H8Q8 1 4 1", gold, 1.4
)
pilot = ring(0, 3.5, 3, mint, "none", 1.5) + path(
    "M-6 6C-6 -0.5 6 -0.5 6 6Z", mint, 1.5
)
save(
    "records",
    220,
    42,
    f'<g transform="translate(-88 -9)">{cup}</g>'
    + txt(-45, 9, "World best", 11, gold)
    + rect(0, 0, 1, 29, "#345066")
    + f'<g transform="translate(24 -9)">{pilot}</g>'
    + txt(64, 9, "Your best", 11, mint),
)
save("paxUnit", 28, 16, txt(0, 0, "PAX", 10, dim))
save("localUnit", 28, 16, txt(0, 0, "local", 10, dim))
save("savedUnit", 30, 16, txt(0, 0, "saved", 9, dim))
save("syncRecord", 84, 16, txt(0, 0, "Syncing…", 11, dim))
save("noRecord", 84, 16, txt(0, 0, "No data", 11, dim))
s = modal("Logbook", "")
for i in range(3):
    s += txt(i * 110 - 110, 25, ["1st", "2nd", "3rd"][i], 11, dim)
for i, t in enumerate(
    [
        "First route",
        "First transfer",
        "First charter",
        "1,000 in one run",
        "Eight airports",
        "Week six",
    ]
):
    x = i % 3 * 118 - 118
    y = -23 - i // 3 * 32
    s += txt(x, y, t, 10, dim) + ring(x, y - 13, 4, dim)
save("book", 480, 360, s + row(-104, ["Back"]))
save("badge", 12, 12, ring(0, 0, 5, mint, mint))
save("off", 10, 10, ring(0, 0, 4, red, red))
save("night", 14, 14, ring(0, 0, 5, gold, gold) + ring(2, 2, 4, ink, ink))
save(
    "storm",
    62,
    62,
    ring(0, 0, 29, "#8095bb", "#7394c333", 1.5),
)
save(
    "bolt",
    18,
    18,
    ring(0, 0, 8, "#8095bb", ink, 1)
    + path("M0 -5 L-4 1 -0.3 1 -2 5 4 -1 0.5 -1 3 -5Z", gold, 0.75, gold),
)
save(
    "charter",
    298,
    24,
    rect(0, 0, 298, 24, panel, 7)
    + txt(-105, 0, "Charter", 11, gold)
    + txt(-26, 0, "to", 10, dim)
    + txt(54, 0, "for +1 kit", 11, dim)
    + txt(130, 0, "s", 11, dim),
)
save(
    "queued",
    254,
    20,
    rect(0, 0, 254, 20, ink, 5) + txt(0, 0, "Change scheduled on arrival", 10, gold),
)
for j in (1, 2):
    save(
        "extra" + str(j),
        83,
        20,
        rect(0, 0, 83, 20, ink, 7) + txt(0, 0, f"Plane {j} of 2", 10, mint),
    )
save(
    "directorySingle",
    480,
    360,
    modal("Route index", "Tap a route to manage its aircraft.") + row(-104, ["Back"]),
)
save(
    "directoryEmpty",
    480,
    360,
    modal("Route index", "No active routes")
    + txt(0, 4, "Drag between two airports to open a route.", 12, mint)
    + row(-104, ["Back"]),
)
for pages, prefix in [(2, "directory"), (3, "directoryLarge")]:
    for page in range(pages):
        sheet = modal(
            "Route index",
            f"Page {page+1} of {pages}    /    Tap a service to manage its flights.",
        ) + row(-104, ["Back"])
        if page:
            sheet += button(-120, -104, 111, "‹ Previous", gold)
        if page < pages - 1:
            sheet += button(120, -104, 111, "Next ›", gold)
        save(prefix + str(page), 480, 360, sheet)
for i in range(2):
    save(
        "chip" + str(i),
        86,
        23,
        rect(0, 0, 86, 23, ink, 6) + txt(0, 0, "–", 10, [mint, gold][i]),
    )

save("launch", 170, 34, button(0, 0, 166, "Start network   ›"))
save("arrival", 48, 48, ring(0, 0, 22, mint, "none", 2))
for i in range(2):
    save(
        "motion" + str(i),
        124,
        23,
        rect(0, 0, 124, 23, ink, 7)
        + txt(0, 0, ["Motion  •  Full", "Motion  •  Reduced"][i], 10, mint),
    )
# Only the two edge flights move. Keep the title and button anchors fixed.
home = chart(19, [(-238, 91), (-195, -36), (220, -112), (227, 84), (-157, -166)])
home += path("M-253 -59 Q-188 -139 -33 -193 M253 59 Q188 139 33 193", "#375e72", 1.2)
for t in [0.21, 0.69]:
    x, y = -253 + 130 * t + 90 * t * t, 59 + 160 * t - 26 * t * t
    for sign in [-1, 1]:
        home += ring(sign * x, sign * y, 5, "#477188", ink) + ring(
            sign * x, sign * y, 1.8, mint, mint
        )
logo = (
    path("M-40 7 Q-23 -13 9 -3", mint, 2.3)
    + ring(-40, -7, 3, mint, ink, 2)
    + plane(24, 1, 1.48, -18)
)
logo += txt(0, -46, "Mini Airways", 41, white)
save("brand", 336, 104, f'<g transform="translate(0 -28)">{logo}</g>')
save("home", 480, 360, home)
save("airliner", 30, 30, plane(0, 0, 0.84, 0, "#91d7d0"))
for j, t in enumerate(["Start Game", "Settings", "About"]):
    col = ink if j == 0 else white
    face = rect(0, 0, 212, 38, mint if j == 0 else "#1c354c", 12) + txt(
        0, 0, t, 14, col
    )
    if j == 0:
        face += path("M-88 -6 L-79 0 -88 6Z", ink, 1, ink)
    if j == 1:
        face += (
            path("M-91 -4H-77M-91 4H-77", mint, 1.6)
            + ring(-86, 4, 2, mint, ink, 1.4)
            + ring(-81, -4, 2, mint, ink, 1.4)
        )
    if j == 2:
        face += ring(-84, 0, 7, mint) + txt(-84, 0, "i", 11, mint)
    face += path("M83 -4L87 0 83 4", col if j == 0 else dim, 1.6)
    save("action" + str(j), 220, 44, face)
save("backHome", 64, 22, rect(0, 0, 64, 22, panel, 7) + txt(0, 0, "‹  Home", 11, mint))
s = (
    modal("Settings", "")
    + rect(0, 70, 312, 32, ink, 9)
    + txt(-135, 70, "Music", 12, white, "start")
    + path("M131 -74 L135 -70 131 -66", mint, 1.6)
)
for j, title in enumerate(("Muted", *music.tracks)):
    save(
        "song" + str(j),
        200,
        22,
        txt(95, 0, title, 11, mint if j else dim, "end", weight=400),
    )
for j, t in enumerate(["Airport labels", "Sound effects", "Reduce motion"]):
    y = 31 - j * 42
    s += rect(0, y, 312, 34, ink, 9) + txt(-135, y, t, 12, white, "start")
save("settings", 480, 360, s + row(-104, ["Back"]))
save(
    "music",
    394,
    274,
    modal("Music", "HoliznaCC0   •   6 tracks on shuffle")
    + rect(0, -7, 312, 138, ink, 12)
    + button(0, -104, 111, "Back")
    + button(120, -104, 111, "Next  ›", gold),
)
playlist = ""
for j, title in enumerate(music.tracks):
    y = 48 - j * 22
    playlist += txt(-116, y, title, 12, white, "start")
    playlist += txt(134, y, music.duration(title), 11, dim, "end", weight=400)
save("titles", 312, 158, playlist)
for j, label in enumerate(("Mute", "Unmute")):
    save("mute" + str(j), 114, 34, button(0, 0, 111, label, gold))
    symbol = path(
        "M-139 -1V4 M-135 -5V4 M-131 -3V4" if not j else "M-139 0H-131",
        mint if not j else dim,
        2.2,
    )
    save("playing" + str(j), 304, 22, rect(0, 0, 304, 22, "#214458", 8) + symbol)
for j in range(2):
    save(
        "switch" + str(j),
        54,
        24,
        rect(0, 0, 52, 22, [panel, mint][j], 11)
        + txt(11 - j * 22, 0, ["Off", "On"][j], 10, [dim, ink][j]),
    )
save(
    "knob",
    20,
    20,
    ring(0, -0.8, 8.7, "none", "#08162638") + ring(0, 0, 8.4, "none", white),
)
about_w, about_h = 256, 170
save(
    "about",
    about_w,
    about_h,
    modal("About", "FutureApollo Studio Presents", about_w, about_h)
    + txt(0, -9, "Inspired by Mini Airways", 16)
    + row(-52, ["Back"]),
)
save(
    "choose",
    480,
    360,
    modal("Start Game", "Start fresh or continue an existing network.")
    + button(0, 30, 212, "New Game")
    + button(0, -14, 212, "Load Game", gold)
    + button(0, -56, 212, "Autosaves", gold)
    + row(-104, ["Back"]),
)
for name, sub in [
    ("autosaves", "This session   •   Newest first. Select a slot to resume paused."),
    ("autoError", "Unable to read this checkpoint. Try another slot."),
]:
    save(
        name,
        480,
        360,
        modal("Autosaves", sub)
        + "".join(rect(0, y, 348, 39, ink, 10) for y in [40, -4, -48]),
    )
save(
    "autoFocus",
    350,
    41,
    rect(0, 0, 348, 39, mint, 10) + rect(0, 0, 345, 36, "#194051", 9),
)
for i, region in enumerate(regions, 1):
    save(
        "autoRow" + str(i),
        348,
        38,
        txt(-158, 6, region, 12, white, "start")
        + txt(-140, -8, "airports", 10, dim, "start")
        + txt(-47, 0, "WK", 9, dim)
        + txt(20, 0, "DAY", 9, dim)
        + txt(79, 0, "PAX", 9, dim),
    )
save("emptySlot", 348, 38, txt(0, 0, "Empty slot", 12, dim))
save("autoBack", 112, 32, button(0, 0, 111, "Back", gold))
save("autoLoad", 112, 32, button(0, 0, 111, "Resume"))
save(
    "autoDisabled",
    112,
    32,
    rect(0, 0, 111, 31, "#263749", 10) + txt(0, 0, "Resume", 12, "#74899d"),
)

# Each chart tile carries its own island silhouette. Status always has a
# text label so the active gold and mint colors are not the only signal.
save(
    "sectors",
    480,
    360,
    modal("Map sectors", "")
    + txt(-157, 74, "PAX", 10, dim)
    + txt(97, 74, "Open", 10, dim)
    + txt(151, 74, "/ 8", 11, dim),
)
save("nextMilestone", 54, 18, txt(0, 0, "Next at", 10, dim))
save("canExpand", 108, 18, txt(0, 0, "Expansion ready", 11, gold))
save("complete", 108, 18, txt(0, 0, "All sectors open", 11, mint))
names = ["Glacier", "Aurora", "Pine", "Fjord", "Home", "Dawn", "Dunes", "Coral", "Palm"]
for cell, name in enumerate(names, 1):
    silhouette = sector_outline(cell)
    radius = max(math.hypot(x, y) for x, y in silhouette)
    land = (
        "M"
        + " L".join(f"{x*15/radius:.2f} {y*15/radius:.2f}" for x, y in silhouette)
        + " Z"
    )
    for state in range(4):
        if cell == 5 and state != 3:
            continue
        tint = ["#819aac", dim, gold, mint][state]
        bg = [ink, ink, "#343744", "#183f4b"][state]
        fill = ["#1c3042", "#263e52", "#594a37", "#28635f"][state]
        status = ["Locked", "Locked", "Available", "Open"][state]
        if cell == 5:
            status = "Main islands"
        elif state == 3:
            status = codes[15 + cell - (cell > 5)] + "   •   Open"
        icon = (
            '<g transform="translate(-34 0)">'
            + path(land, tint, 0.9, fill)
            + '<g transform="scale(.67)">'
            + path(land, tint, 0.8)
            + "</g>"
            + ring(0, 0, 2.6, ink, tint, 1.2)
            + "</g>"
        )
        save(
            "tile" + str(10 * cell + state),
            112,
            38,
            rect(0, 0, 111, 37, bg, 9)
            + icon
            + txt(-13, 6, name, 12, white if state >= 2 else dim, "start")
            + txt(-13, -7, status, 9, tint, "start"),
        )
save(
    "tileFocus",
    116,
    42,
    '<rect x="-56" y="-19" width="112" height="38" rx="10" fill="none" stroke="#d5f8ff" stroke-width="1.6"/>',
)
for i, caption in enumerate(
    [
        "Open a sector beside this one first.",
        "Deliver more passengers to open another sector.",
        "Includes a plane, a route permit and a gate permit.",
        "Locate this sector or fit the entire network.",
    ]
):
    save(
        "sectorHint" + str(i), 364, 19, txt(0, 0, caption, 11, gold if i == 2 else dim)
    )
save("fitAll", 112, 32, button(0, 0, 111, "Fit all", gold))
save("focusSector", 112, 32, button(0, 0, 111, "Locate"))
save("openSector", 112, 32, button(0, 0, 111, "Open sector"))
save(
    "lockedSector",
    112,
    32,
    rect(0, 0, 111, 31, "#263749", 10) + txt(0, 0, "Locked", 12, "#859bae"),
)
for tip, text in [
    (23, "Expansion ready   •   Choose a sector"),
    (24, "Paused   •   Connect the new airport, then press Play"),
]:
    save(
        "tip" + str(tip),
        310,
        26,
        rect(0, 0, 310, 26, panel, 10)
        + txt(0, 0, text, 11, gold if tip == 23 else mint),
    )
save(
    "load",
    480,
    360,
    modal("Load Game", "Enter a code from Menu / Save Game.")
    + txt(0, 0, "Your network will open paused.", 13, mint),
)
save(
    "save",
    480,
    360,
    modal("Save Game", "In the editor, right-click the list and select Export.")
    + txt(
        0, -58, "To resume, paste the file text into Start Game / Load Game.", 11, dim
    )
    + row(-104, ["Back"])
    + button(122, -104, 111, "Read code"),
)
for letter in alphabet + "-":
    save("glyph" + letter, 13, 18, txt(0, 0, letter, 13, white))
save(
    "read",
    480,
    360,
    modal("Your code", "Join all pages in order. Spaces are optional.")
    + rect(0, -1, 344, 104, ink, 12)
    + txt(0, -66, "/", 12, dim)
    + row(-104, ["‹ Previous", "Back", "Next ›"]),
)
save(
    "invalid",
    480,
    360,
    modal("Check your code", "Paste the entire MA1 or MA2 code, including its prefix.")
    + txt(0, 5, "The code is incomplete or damaged.", 13, gold)
    + row(-104, ["Back"]),
)
# A chart with a stationary instrument strip over moving geography.
save("sea", 480, 360, chart(1, []))
save("shade", 480, 360, rect(0, 0, 480, 360, "#071523"))
for i, color in enumerate([mint, gold, red]):
    save(
        "edge" + str(i),
        14,
        14,
        ring(0, 0, 5, color, ink, 1.2) + ring(0, 0, 1.5, color, color),
    )
hud = rect(0, 160, 480, 40, "#0f2033") + rect(0, -159, 480, 42, "#0f2033")
for x, t in [(-212, "WK"), (-154, "DAY"), (-47, "PAX")]:
    hud += txt(x, 160, t, 10, dim)
for x, t in [
    (-210, "Fleet"),
    (-163, "Links"),
    (-115, "Hall"),
    (-67, "Permits"),
    (-20, "Kits"),
]:
    hud += txt(x, -151, t, 10, dim)
    if x < -20:
        hud += rect(x + 23.5, -159, 0.6, 21, "#284057")
save("hud", 480, 360, hud)
for name, title, w in [
    ("hud1", "3D", 36),
    ("hud2", "Fit", 36),
    ("hud3", "II", 42),
    ("hud4", "3x", 42),
    ("hud5", "Menu", 45),
    ("hud6", "−", 30),
    ("hud7", "+", 30),
    ("hud8", "Locate", 49),
    ("hud9", "Guide", 47),
    ("hud10", "Sectors", 55),
    ("sectorsReady", "Sectors", 55),
    ("ortho", "2D", 36),
    ("paused", "Play", 42),
    ("fast", "3x", 42),
]:
    fill = panel
    tone = mint if name in ("hud1", "hud6", "hud7", "hud8", "hud9", "hud10") else white
    if name == "sectorsReady":
        fill = gold
        tone = ink
    if name in ("ortho", "paused", "fast"):
        fill = gold if name == "fast" else mint
        tone = ink
    face = rect(0, 0, w, 26, fill, 8)
    if title == "II":
        face += rect(-2.3, 0, 2.4, 10, white, 0.6) + rect(2.3, 0, 2.4, 10, white, 0.6)
    else:
        face += txt(0, 0, title, 16 if title in ("−", "+") else 11, tone)
    save(name, w + 2, 28, face)

# Camera actions live on the map. Each has a distinct silhouette, with
# a text hint on hover and a filled state for the chosen drag behavior.
for tool, name in enumerate(("Orbit", "Pan", "Reset"), 1):
    save("hint" + str(tool), 54, 24, rect(0, 0, 52, 22, ink, 8) + txt(0, 0, name, 11))
    for active in range(2 if tool < 3 else 1):
        c = ink if active else "#dceff6"
        bg = mint if active else "#19364d"
        rim = "#9cf6de" if active else "#496a81"
        face = ring(0, -1.5, 16, "none", "#07152588") + ring(0, 0, 15, rim, bg, 1)
        if tool == 1:
            face += ring(0, 0, 2.5, c, c, 0) + path(
                "M6.7 -5.8 C4 -7.1 -1 -5.1 -4.9 -2.0 C-12.4 4.1 -7.6 8.2 0.1 4.5 C4.1 2.7 8.6 -1.3 8.4 -4.1",
                c,
                1.65,
            )
            face += path("M3.6 -7.7 L7.7 -6 5 -2.9", c, 1.6)
        elif tool == 2:
            face += path(
                "M-8 0H8 M0 -8V8 M-2.7 -5.4 L0 -8.2 2.7 -5.4 M-2.7 5.4 L0 8.2 2.7 5.4 M-5.4 -2.7 L-8.2 0 -5.4 2.7 M5.4 -2.7 L8.2 0 5.4 2.7",
                c,
                1.55,
            )
        else:
            face += path(
                "M-6.6 -2.7 A7 7 0 1 1 -6.3 3.4 M-7 -7 L-7 -2.1 -2.2 -2.1", c, 1.7
            ) + ring(0, 0, 1.6, c, c, 0)
        save(("active" if active else "tool") + str(tool), 38, 38, face)

save("hit", 50, 50, ring(0, 0, 24, ink, ink))
