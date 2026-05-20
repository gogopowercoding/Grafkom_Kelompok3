from __future__ import annotations

import math
from typing import List, Sequence, Tuple

Point = Tuple[int, int]
FloatPoint = Tuple[float, float]


def centroid(points: Sequence[Point]) -> FloatPoint:
    if not points:
        return (0.0, 0.0)
    return (sum(x for x, _ in points) / len(points), sum(y for _, y in points) / len(points))


def translate(points: Sequence[Point], tx: float, ty: float) -> List[Point]:
    return [(round(x + tx), round(y + ty)) for x, y in points]


def scale(points: Sequence[Point], sx: float, sy: float, pivot: FloatPoint | None = None) -> List[Point]:
    px, py = pivot if pivot is not None else centroid(points)
    return [(round(px + (x - px) * sx), round(py + (y - py) * sy)) for x, y in points]


def rotate(points: Sequence[Point], angle_degrees: float, pivot: FloatPoint | None = None) -> List[Point]:
    px, py = pivot if pivot is not None else centroid(points)
    theta = math.radians(angle_degrees)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    rotated: List[Point] = []
    for x, y in points:
        dx = x - px
        dy = y - py
        nx = px + dx * cos_t - dy * sin_t
        ny = py + dx * sin_t + dy * cos_t
        rotated.append((round(nx), round(ny)))
    return rotated


def shear(points: Sequence[Point], shx: float = 0.0, shy: float = 0.0, pivot: FloatPoint | None = None) -> List[Point]:
    """
    Shear 2D memakai matriks affine terhadap pivot tertentu.

    Rumus setelah titik dipindahkan relatif terhadap pivot:
        x' = x + shx * y
        y' = shy * x + y

    Karena aplikasi memakai koordinat kartesius dengan pusat canvas sebagai (0,0),
    pivot dapat berupa centroid objek atau origin global (0,0).
    """
    if not points:
        return []

    px, py = pivot if pivot is not None else centroid(points)
    sheared: List[Point] = []
    for x, y in points:
        dx = x - px
        dy = y - py
        nx = px + dx + (shx * dy)
        ny = py + (shy * dx) + dy
        sheared.append((round(nx), round(ny)))
    return sheared


def reflect_global(points: Sequence[Point], axis: str) -> List[Point]:
    """
    Refleksi terhadap sumbu global canvas.
    - x: terhadap sumbu X global, y menjadi -y
    - y: terhadap sumbu Y global, x menjadi -x
    - origin: terhadap titik pusat (0,0)
    - y=x: terhadap garis y=x
    - y=-x: terhadap garis y=-x
    """
    reflected: List[Point] = []
    for x, y in points:
        if axis == "x":
            reflected.append((x, -y))
        elif axis == "y":
            reflected.append((-x, y))
        elif axis == "origin":
            reflected.append((-x, -y))
        elif axis == "y=x":
            reflected.append((y, x))
        elif axis == "y=-x":
            reflected.append((-y, -x))
        else:
            reflected.append((x, y))
    return reflected
