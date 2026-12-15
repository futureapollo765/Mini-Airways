"""The static, pre-flag Stage artwork. Keep the center clear for the player."""

import math
import random

from art import ink, mint, outline, path, rect, ring, txt, wash, white


def island(seed, x, y, size, rotation):
    # The same coastline and peak as the islands on the playable chart.
    coast = outline(random.Random(seed), seed, 0, 0)
    px, py = max(coast, key=lambda p: p[0] ** 2 + p[1] ** 2)
    result = ""
    for r, offset, stroke, fill in (
        (1.16, 0, "#214459", "none"),
        (1.08, 0, "#295267", "none"),
        (1, 0, "#3e7485", "#1a3b4f"),
        (0.78, 0.08, "#396579", "#1c4659"),
        (0.55, 0.20, "#396c78", "#265564"),
        (0.36, 0.32, "#427787", "#306976"),
        (0.2, 0.42, "#548f94", "#407f83"),
    ):
        points = " ".join(
            f"{(r*u+px*offset)*size:.2f} {(r*v+py*offset)*size:.2f}" for u, v in coast
        )
        result += path("M" + points + "Z", stroke, 1.2, fill)
    return f'<g transform="translate({x} {-y}) rotate({rotation})">{result}</g>'


def jet():
    # Mirror the wing, engine and tail. The silhouette casts a short shadow.
    wing = path(
        "M18 -5 L-16 -53 Q-18 -56 -21 -56 L-25 -56 L-10 -5 Z", "none", 0, "#d4eaf6"
    )
    wing += path("M-18 -50 L-21 -56 L-25 -56 L-23 -50Z", "none", 0, mint)
    wing += rect(0, 24, 15, 6, "#abcada", 2) + rect(1, 24, 14, 6, white, 2)
    wing += path("M-38 -4 L-52 -21 L-57 -21 L-51 0Z", "none", 0, "#d0e8f6")
    wings = wing + '<g transform="scale(1 -1)">' + wing + "</g>"
    body = path(
        "M63 0 C63 -3 54 -7.6 44 -7.6 L-26 -7.6 C-41 -7.6 -48 -3 -56 -2 L-56 2 C-48 3 -41 7.6 -26 7.6 L44 7.6 C54 7.6 63 3 63 0Z",
        "none",
        0,
        "url(#body)",
    )
    body += path("M-31 0L-57 2.2V-2.2Z", "none", 0, "#62e0c5")
    body += path("M52 -4.9 Q58 0 52 4.9 L50 4 Q54 0 50 -4Z", "none", 0, "#274358")
    return wings + body


def thumbnail():
    art = wash("sea", "#102b43", "#071829") + rect(0, 0, 480, 360, "url(#sea)")
    art += (
        '<defs><linearGradient id="body" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#ffffff"/><stop offset=".54" stop-color="#f4fbff"/>'
        '<stop offset="1" stop-color="#b7d6e5"/></linearGradient></defs>'
    )
    for x in range(-224, 225, 32):
        for y in range(-160, 161, 32):
            art += ring(x, y, 0.9, "none", "#21455c" if y <= 64 else "#193b51")
    for coords in [
        (11, -185, -88, 1.8, -18),
        (10, 4, -185, 1.38, 17),
        (13, 216, -145, 1.84, 29),
        (12, 310, 6, 1.7, -41),
        (14, -295, 34, 1.4, -17),
    ]:
        art += island(*coords)
    art += path(
        "M-270 -11 Q-188 0 -151 85 Q-85 59 4 143 Q89 92 184 114 Q197 53 272 21",
        "#387388",
        2.5,
    )

    # Align the end of the curve with the centerline of the aircraft.
    px, py, size, angle = 125, 8, 1.5, -40
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    tx, ty = px - 55 * size * dx, py - 55 * size * dy
    route = f"M-151 85 C-100 162 {tx-73*dx} {ty-73*dy} {tx} {ty}"
    art += path(route, "#0d273e66", 7.5) + path(route, mint, 5.2)
    for x, y, r in [(-151, -85, 13), (4, -143, 8), (184, -114, 8)]:
        art += (
            ring(x, y, r * 1.7, mint + "44", "none", 1.1)
            + ring(x, y, r * 1.2, ink, ink)
            + ring(x, y, r, mint, ink, 3)
            + ring(x, y, r * 0.45, "none", mint)
        )
    transform = f"translate({px} {py}) rotate({angle}) scale({size})"
    art += (
        f'<g transform="translate(0 7) {transform}" opacity="0.45">'
        + path(
            "M63 0Q59 -8 42 -8H18L-18 -56H-25L-10 -8Q-28 -8 -38 -6L-52 -21H-57L-51 0L-57 21H-52L-38 6Q-28 8 -10 8L-25 56H-18L18 8H42Q59 8 63 0Z",
            "none",
            0,
            "#041524",
        )
        + "</g>"
    )
    art += f'<g transform="{transform}">{jet()}</g>'

    # Give the r and w a little extra separation at card size.
    title = txt(-202, 116, "Mini", 68, white, "start") + txt(
        -53, 116, 'Air<tspan dx="2.1">ways</tspan>', 68, mint, "start"
    )
    return art + '<g letter-spacing="-1.428">' + title + "</g>"
