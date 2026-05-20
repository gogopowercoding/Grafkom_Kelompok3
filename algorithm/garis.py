from __future__ import annotations

from typing import List, Tuple

Point = Tuple[int, int]


def line_dda(x1: int, y1: int, x2: int, y2: int) -> List[Point]:
    """Digital Differential Analyzer (DDA)."""
    dx = x2 - x1
    dy = y2 - y1
    steps = int(max(abs(dx), abs(dy)))
    if steps == 0:
        return [(x1, y1)]

    x_inc = dx / steps
    y_inc = dy / steps
    x = float(x1)
    y = float(y1)

    points: List[Point] = []
    for _ in range(steps + 1):
        points.append((round(x), round(y)))
        x += x_inc
        y += y_inc
    return points


def line_bresenham(x1: int, y1: int, x2: int, y2: int) -> List[Point]:
    """Bresenham line untuk semua arah/kemiringan garis."""
    points: List[Point] = []
    dx = abs(x2 - x1)
    dy = abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    err = dx - dy

    x, y = x1, y1
    while True:
        points.append((x, y))
        if x == x2 and y == y2:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x += sx
        if e2 < dx:
            err += dx
            y += sy
    return points


def line_points(p1: Point, p2: Point, algorithm: str = "bresenham") -> List[Point]:
    """Wrapper pemilihan algoritma garis."""
    if algorithm == "dda":
        return line_dda(p1[0], p1[1], p2[0], p2[1])
    return line_bresenham(p1[0], p1[1], p2[0], p2[1])
