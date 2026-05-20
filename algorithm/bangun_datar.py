from __future__ import annotations

from typing import List, Sequence, Tuple

from .garis import line_points

Point = Tuple[int, int]


def polygon_points(vertices: Sequence[Point], algorithm: str = "bresenham", closed: bool = True) -> List[Point]:
    if len(vertices) < 2:
        return list(vertices)

    points: List[Point] = []
    edge_count = len(vertices) if closed else len(vertices) - 1
    for i in range(edge_count):
        points += line_points(vertices[i], vertices[(i + 1) % len(vertices)], algorithm)
    return points


def rectangle_vertices(p1: Point, p2: Point) -> List[Point]:
    x1, y1 = p1
    x2, y2 = p2
    return [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]


def right_triangle_vertices(p1: Point, p2: Point) -> List[Point]:
    """Segitiga siku-siku di dalam bounding box dua titik."""
    x1, y1 = p1
    x2, y2 = p2
    return [(x1, y1), (x2, y1), (x1, y2)]


def kite_vertices(p1: Point, p2: Point) -> List[Point]:
    """Layang-layang dari bounding box dua titik."""
    x1, y1 = p1
    x2, y2 = p2
    left, right = sorted((x1, x2))
    bottom, top = sorted((y1, y2))
    cx = round((left + right) / 2)
    width = right - left
    upper_mid_y = round(top - 0.35 * (top - bottom))
    return [
        (cx, top),
        (right, upper_mid_y),
        (cx, bottom),
        (left + round(width * 0.18), upper_mid_y),
    ]


def trapezoid_vertices(p1: Point, p2: Point) -> List[Point]:
    """Trapesium sama kaki dari bounding box dua titik."""
    x1, y1 = p1
    x2, y2 = p2
    left, right = sorted((x1, x2))
    bottom, top = sorted((y1, y2))
    inset = round((right - left) * 0.22)
    return [(left + inset, top), (right - inset, top), (right, bottom), (left, bottom)]
