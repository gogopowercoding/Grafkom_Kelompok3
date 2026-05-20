from __future__ import annotations

import math
from typing import List, Tuple

Point = Tuple[int, int]


def circle_midpoint(xc: int, yc: int, radius: int) -> List[Point]:
    """Circle Midpoint dengan simetri 8 titik."""
    radius = abs(int(radius))
    x = 0
    y = radius
    p = 1 - radius
    points: set[Point] = set()

    def plot(px: int, py: int) -> None:
        candidates = [
            (xc + px, yc + py),
            (xc - px, yc + py),
            (xc + px, yc - py),
            (xc - px, yc - py),
            (xc + py, yc + px),
            (xc - py, yc + px),
            (xc + py, yc - px),
            (xc - py, yc - px),
        ]
        points.update(candidates)

    plot(x, y)
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * x - 2 * y + 1
        plot(x, y)
    return list(points)


def ellipse_midpoint(xc: int, yc: int, rx: int, ry: int) -> List[Point]:
    """Midpoint ellipse algorithm dengan simetri 4 titik."""
    rx = abs(int(rx))
    ry = abs(int(ry))
    if rx == 0 and ry == 0:
        return [(xc, yc)]
    if rx == 0:
        return [(xc, y) for y in range(yc - ry, yc + ry + 1)]
    if ry == 0:
        return [(x, yc) for x in range(xc - rx, xc + rx + 1)]

    points: set[Point] = set()

    def plot(px: int, py: int) -> None:
        points.update({
            (xc + px, yc + py),
            (xc - px, yc + py),
            (xc + px, yc - py),
            (xc - px, yc - py),
        })

    x = 0
    y = ry
    rx2 = rx * rx
    ry2 = ry * ry
    tworx2 = 2 * rx2
    twory2 = 2 * ry2

    px = 0
    py = tworx2 * y

    p = round(ry2 - (rx2 * ry) + (0.25 * rx2))
    while px < py:
        plot(x, y)
        x += 1
        px += twory2
        if p < 0:
            p += ry2 + px
        else:
            y -= 1
            py -= tworx2
            p += ry2 + px - py

    p = round(ry2 * ((x + 0.5) ** 2) + rx2 * ((y - 1) ** 2) - rx2 * ry2)
    while y >= 0:
        plot(x, y)
        y -= 1
        py -= tworx2
        if p > 0:
            p += rx2 - py
        else:
            x += 1
            px += twory2
            p += rx2 - py + px

    return list(points)


def circle_control_points(center: Point, edge: Point, step_degrees: int = 5) -> List[Point]:
    """Mengubah lingkaran menjadi titik kontrol poligon untuk transformasi umum."""
    cx, cy = center
    ex, ey = edge
    radius = round(math.hypot(ex - cx, ey - cy))
    return [
        (round(cx + radius * math.cos(math.radians(deg))), round(cy + radius * math.sin(math.radians(deg))))
        for deg in range(0, 360, step_degrees)
    ]


def ellipse_control_points(corner1: Point, corner2: Point, step_degrees: int = 5) -> List[Point]:
    """Mengubah elips bounding-box menjadi titik kontrol poligon untuk transformasi umum."""
    x1, y1 = corner1
    x2, y2 = corner2
    cx = (x1 + x2) / 2
    cy = (y1 + y2) / 2
    rx = abs(x2 - x1) / 2
    ry = abs(y2 - y1) / 2
    return [
        (round(cx + rx * math.cos(math.radians(deg))), round(cy + ry * math.sin(math.radians(deg))))
        for deg in range(0, 360, step_degrees)
    ]
