"""Bake shared island contours into world-space paths for Scratch Pen."""

from art import outline, sector_outline
import random


def terrain_lists():
    rows = {"LandX": [], "LandY": [], "LandZ": [], "IslandStart": [], "Runs": []}

    def point(x, y, z):
        for axis, value in zip("XYZ", (x, y, z)):
            rows["Land" + axis].append(round(value, 2))

    def loop(points, z):
        rows["Runs"].append(len(points))
        for x, y in [*points, points[0]]:
            point(x, y, z)

    def surface(points, z):
        # Sweep across the original polygon, retaining inlets and bays.
        spans = 0
        for y in range(-94, 95, 4):
            intersections = []
            for (u, v), (x, w) in zip(points, points[1:] + points[:1]):
                if (w > y) != (v > y):
                    intersections.append(x + (u - x) * (y - w) / (v - w))
            intersections.sort()
            for l, r in zip(intersections[::2], intersections[1::2]):
                if r - l > 2.8:
                    point(l + 1.4, y, z)
                    point(r - 1.4, y, z)
                    spans += 1
        rows["Runs"].append(spans)
        loop(points, z)

    # Existing regions share six forms. Each new sector has a distinct
    # coastline and peak, from high northern ridges to low southern reefs.
    for seed in range(9, 23):
        rows["IslandStart"].append(len(rows["LandX"]))
        if seed < 15:
            coast = outline(random.Random(seed), seed, 0, 0)
            height = 16 + (seed * 11) % 15
        else:
            sector = seed - 15
            coast = sector_outline([1, 2, 3, 4, 6, 7, 8, 9][sector])
            height = [43, 39, 34, 32, 26, 17, 13, 19][sector]
        raw = [(x, -y) for x, y in coast]
        peak = max(raw, key=lambda p: p[0] * p[0] + p[1] * p[1])
        loop([(x * 1.105, y * 1.105) for x, y in raw[::3]], -3)
        surface(raw[::2], 0)
        for fraction, radius, offset, skip in [
            (0.24, 0.72, 0.11, 3),
            (0.55, 0.45, 0.25, 4),
            (0.82, 0.26, 0.38, 6),
            (1, 0.13, 0.47, 8),
        ]:
            points = [
                (x * radius + peak[0] * offset, y * radius + peak[1] * offset)
                for x, y in raw[::skip]
            ]
            surface(points, height * fraction)
    return rows
