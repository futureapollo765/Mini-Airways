"""Original archipelago charts and instrument artwork. Coordinates in stage units."""

import random, math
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


def chart(seed, points, transparent=False):
    rng = random.Random(seed)
    out = (
        ""
        if transparent
        else wash("sea", "#112b41", "#081626") + rect(0, 0, 480, 360, "url(#sea)")
    )
    out += wash("land", "#24465c", "#172e44")
    for x in [] if transparent else range(-220, 221, 40):
        for y in range(-120, 121, 40):
            out += ring(x, y, 0.85, "none", "#2a455b")
    for x, y in points:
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


def layout(i):
    if i == 0:
        return points + outer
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
    return [
        (x + rng.randint(-25, 25), y + rng.randint(-22, 18)) for x, y in anchors
    ] + outer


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


for i, region in enumerate(regions):
    card = rect(0, 0, 396, 302, ink, 24)
    card += txt(0, 125, "N E W    G A M E", 10, mint)
    card += txt(0, 86, "Choose a region", 28) + txt(
        0, 53, "Connect the islands and keep passengers moving.", 12, dim, weight=400
    )
    card += (
        rect(0, -9, 344, 78, panel, 15)
        + path("M-144 2 L-151 9 -144 16 M144 2 L151 9 144 16", mint, 2)
        + region_map(i)
    )
    card += txt(60, 2, region, 16) + txt(
        60,
        -19,
        ("01  /  STARTER" if i == 0 else f"0{i+1}  /  {thresholds[i]:,} PAX"),
        10,
        dim,
    )
    card += button(95, -77, 117, "Daily run", gold)
    card += (
        txt(-132, -117, "CAREER", 10, dim)
        + txt(9, -117, "BEST", 10, dim)
        + rect(138, -117, 66, 23, panel, 7)
        + txt(138, -117, "Logbook", 11, mint)
    )
    save("menu" + str(i + 1), 480, 360, card)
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
        "compact" + str(i),
        34,
        34,
        rect(0, 0, 32, 31, c, 10) + rect(0, 0, 29.2, 28.2, ink, 8.5),
    )
for i, code in enumerate(codes, 1):
    save("tag" + str(i), 32, 12, txt(0, 0, code, 9, dim))
for level in range(11):
    c = mint if level < 7 else gold if level < 10 else red
    gauge = ring(0, 0, 16, "#478b8f", ink, 1.6)
    if level == 0:
        gauge += ring(0, 16, 1.45, mint, mint, 0)
    elif level == 10:
        gauge += ring(0, 0, 16, red, "#412437", 2.6)
    else:
        a = level * math.pi / 5
        gauge += path(
            f"M0 -16 A16 16 0 {int(level>5)} 1 {16*math.sin(a)} {-16*math.cos(a)}",
            c,
            2.8,
        )
    save("gauge" + str(level), 40, 40, gauge)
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
        "Drag water to orbit   •   Choose Pan to move",
        "The other plane will return after landing",
        "A change is already scheduled on this link",
    ]
):
    save(
        "tip" + str(n),
        310,
        26,
        rect(0, 0, 310, 26, panel, 10)
        + txt(0, 0, t, 11, gold if n in [2, 3, 4, 6, 7, 8, 12] else mint),
    )
save("paused", 42, 26, rect(0, 0, 42, 26, mint, 6) + txt(0, 0, "Play", 11, ink))
save("fast", 42, 26, rect(0, 0, 42, 26, gold, 6) + txt(0, 0, "3x", 11, ink))


def modal(t, sub):
    return (
        wash("sheet", "#1b344d", "#13263b")
        + rect(0, 0, 394, 274, "#2c455b", 21)
        + rect(0, 0, 392, 272, "url(#sheet)", 20)
        + txt(0, 102, t, 23)
        + txt(0, 73, sub, 12, dim, weight=400)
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
    + row(-62, ["Connect", "Hall +30", "Gate +1"], primary=0)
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
        + row(-62, ["Seats +12", "Reroute", "Close link"], destructive=2)
        + row(
            -104,
            (
                ["Other plane", "Back", "Recall other"]
                if paired
                else ["Add plane", "Back", "Routes"]
            ),
        )
    )
    save("paired" if paired else "route", 480, 360, s)

for n, title, sub in [
    (
        "help",
        "Flight manual",
        "Tap an airport for demand or a route dot for its flights.",
    ),
    (
        "options",
        "Network paused",
        "Save your network before returning to the main menu.",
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
                "3D view   /   Drag to orbit. A and D rotate. W and S tilt.",
                "Space pauses. Use 3x to speed up. Plan while paused.",
                "Arrow keys pan. Z and X zoom. Fit shows all airports.",
            ]
        ):
            s += txt(0, 43 - i * 22, t, 11)
        s += row(-104, ["Back"]) + button(120, -104, 111, "Events ›", gold)
    elif n == "options":
        s += (
            txt(0, 35, "PASSENGERS DELIVERED", 11, mint)
            + button(-107, 4, 126, "Save Game", gold)
            + row(-90, ["Resume", "Main menu"], primary=0)
            + row(-39, ["Labels", "Sound", "Routes"])
        )
    else:
        s += (
            txt(-112, 40, "Delivered", 11, dim)
            + txt(0, 40, "Transfers", 11, dim)
            + txt(112, 40, "Days", 11, dim)
            + txt(-95, -24, "Overflow at", 11, dim)
            + txt(58, -24, "Charters", 11, dim)
            + row(-90, ["Same seed", "Main menu"], primary=0)
        )
    save(n, 480, 360, s)

s = modal("Network events", "Open the menu to save a run or find a crowded route.")
for j, text in enumerate(
    [
        "A full terminal ends the run after 20 seconds.",
        "Locate centers a full terminal or the newest airport.",
        "A storm slows flights. A moon marks a departure curfew.",
        "Fly a passenger directly along a charter to earn a seat kit.",
        "Each week adds planes and links. Pick one more bonus.",
        "Add gates or seats from the airport or route panel.",
    ]
):
    s += txt(0, 43 - j * 22, text, 11)
s += button(-120, -104, 111, "‹ Controls", gold) + row(-104, ["Back"])
save("events", 480, 360, s)
s = modal("Logbook", "Session records   /   Best passenger totals")
for i in range(3):
    s += txt(i * 110 - 110, 45, ["1st", "2nd", "3rd"][i], 11, gold)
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
    y = -12 - i // 3 * 34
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
for page in (0, 1):
    save(
        "directory" + str(page),
        480,
        360,
        modal(
            "Route index",
            f"Page {page+1} of 2    /    Tap a service to manage its flights.",
        )
        + row(-104, ["Back"])
        + button(
            -120 if page else 120, -104, 111, "‹ Previous" if page else "Next ›", gold
        ),
    )
for i in range(2):
    save(
        "chip" + str(i),
        86,
        23,
        rect(0, 0, 86, 23, ink, 6) + txt(0, 0, "–", 10, [mint, gold][i]),
    )

save("base", 480, 360, chart(35, [(-237, 108), (229, -86), (-200, -163), (166, 180)]))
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
cover = home + f'<g transform="translate(0 -118)">{logo}</g>'
for sign, t in [(1, 0.44), (-1, 0.33)]:
    x, y = -253 + 130 * t + 90 * t * t, 59 + 160 * t - 26 * t * t
    angle = -math.degrees(math.atan((160 - 52 * t) / (130 + 180 * t)))
    cover += plane(
        sign * x, sign * y, 0.84, angle + (180 if sign < 0 else 0), "#91d7d0"
    )
for j, t in enumerate(["Start Game", "Settings", "About"]):
    y = 3 - j * 47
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
    cover += f'<g transform="translate(0 {-y})">{face}</g>'
save("cover", 480, 360, cover)
save("backHome", 64, 22, rect(0, 0, 64, 22, panel, 7) + txt(0, 0, "‹  Home", 11, mint))
s = modal("Settings", "Set your map, sound and motion preferences.")
for j, t in enumerate(["Airport labels", "Sound effects", "Reduce motion"]):
    y = 31 - j * 42
    s += rect(0, y, 312, 34, ink, 9) + txt(-135, y, t, 12, white, "start")
save("settings", 480, 360, s + row(-104, ["Back"]))
for j in range(2):
    save(
        "switch" + str(j),
        54,
        24,
        rect(0, 0, 52, 22, [panel, mint][j], 11)
        + ring(j * 28 - 14, 0, 8, white, white)
        + txt(11 - j * 22, 0, ["Off", "On"][j], 10, [dim, ink][j]),
    )
s = modal("About", "Mini Airways    /    Unofficial Scratch edition")
for j, t in enumerate(
    [
        "Build an island airline, one connection at a time.",
        "Drag between airports to launch your first flight.",
        "Week by week, improve terminals and grow your fleet.",
        "Inspired by the browser game at miniairways.co.",
        "Original charts, artwork, sounds and Scratch scripts.",
        "Use Menu / Save Game to keep a network.",
    ]
):
    s += txt(0, 43 - j * 21, t, 12, white if j < 3 else dim, weight=400)
save("about", 480, 360, s + row(-104, ["Back"]))
save(
    "choose",
    480,
    360,
    modal("Start Game", "Create a network or continue from a save code.")
    + button(0, 27, 212, "New Game")
    + button(0, -26, 212, "Load Game", gold)
    + row(-104, ["Back"]),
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
    modal("Check your code", "Paste the complete MA1 code, including the prefix.")
    + txt(0, 5, "The code is incomplete or damaged.", 13, gold)
    + row(-104, ["Back"]),
)
# A chart with a stationary instrument strip over moving geography.
save("sea", 480, 360, chart(1, []))
for i in range(6):
    save("isle" + str(i), 224, 186, chart(9 + i, [(0, 0)], True))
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
for x, t, w in [(56, "Fit", 36), (108, "II", 41), (155, "3x", 41), (204, "Menu", 45)]:
    hud += rect(x, 160, w, 26, panel, 9) + (
        rect(x - 2.3, 160, 2.4, 10, white, 0.6)
        + rect(x + 2.3, 160, 2.4, 10, white, 0.6)
        if t == "II"
        else txt(x, 160, t, 11)
    )
for x, t in [(32, "−"), (70, "+"), (122, "Locate"), (191, "Guide")]:
    hud += rect(x, -159, 32 if x < 100 else 60, 26, panel, 9) + txt(
        x, -159, t, 16 if x < 100 else 11, mint
    )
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
hud += rect(-91, 160, 36, 26, panel, 9) + txt(-91, 160, "3D", 11, mint)
save("hud", 480, 360, hud)
save("ortho", 38, 28, rect(0, 0, 36, 26, mint, 9) + txt(0, 0, "2D", 11, ink))
for j in range(2):
    nav = rect(0, 0, 228, 38, "#0f2033")
    for b, (x, label) in enumerate([(-67, "Orbit"), (16, "Pan")]):
        nav += rect(x, 0, 77, 26, mint if b == j else panel, 9) + txt(
            x, 0, label, 11, ink if b == j else white
        )
    nav += rect(82, 0, 42, 26, panel, 9) + txt(82, 0, "Reset", 10, white)
    save("navigation" + str(j), 228, 38, nav)
water = (
    """<defs><linearGradient id="water" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#203f5a"/><stop offset=".65" stop-color="#0c2035"/><stop offset="1" stop-color="#08192b"/></linearGradient></defs>"""
    + rect(0, 0, 480, 360, "url(#water)")
)
for rowIndex in range(14):
    for colIndex in range(18):
        water += rect(
            -235 + colIndex * 28 + 14 * (rowIndex % 2),
            135 - rowIndex * 20,
            2,
            1,
            "#2b4a60",
        )
save("deep", 480, 360, water)
for band in range(10):
    squash = math.sin(math.radians(22 + band * 6))
    for layer, col in enumerate(
        [
            "#183b54",
            "#28556d",
            "#3e7781",
            "#376967",
            "#377365",
            "#498574",
            "#62a189",
            "#9bc6ac",
        ]
    ):
        edge = [
            "#245069",
            "#34647a",
            "#63a8ad",
            "#53938a",
            "#4a8676",
            "#68a390",
            "#8cb9a3",
            "#bdd6c4",
        ][layer]
        # Cross-sections of round terrain features project as ellipses.
        palette = [
            "#152e49",
            "#24516a",
            "#467b87",
            "#2d5a63",
            "#346e70",
            "#478f86",
            "#76af9d",
            "#b0d9c4",
        ]
        shadow = [
            "#10253c",
            "#1a394f",
            "#2a5369",
            "#204153",
            "#224b58",
            "#2d6467",
            "#3d827a",
            "#639585",
        ]
        y = 48 * squash
        profile = f'<defs><linearGradient id="lit" x1="0" x2="0.75" y1="0" y2="1"><stop offset="0" stop-color="{palette[layer]}"/><stop offset="1" stop-color="{shadow[layer]}"/></linearGradient></defs>'
        profile += f'<ellipse cy="3" rx="48" ry="{y}" fill="{shadow[layer]}"/><ellipse rx="48" ry="{y}" fill="url(#lit)"/>'
        if layer > 3:
            profile += path(f"M-36 {-0.56*y} Q-15 {-1.12*y} 9 {-0.93*y}", edge, 1.8)
        save(f"stratum{band}_{layer}", 100, 100, profile)
    shoreline = ""
    for n in range(4):
        rx = 48 - 5 * n
        ry = rx * squash
        depth = (9 - 3 * n) * math.cos(math.radians(22 + band * 6))
        name = "coast" + str(n)
        shoreline += wash(name, palette[n], shadow[n])
        shoreline += f'<ellipse cy="{depth}" rx="{rx}" ry="{ry}" fill="url(#{name})"/>'
    save(f"shore{band}", 100, 100, shoreline)
save("hit", 50, 50, ring(0, 0, 24, ink, ink))
