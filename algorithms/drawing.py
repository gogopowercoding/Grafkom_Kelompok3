"""
Algoritma Pembentukan Garis dan Kurva
- DDA (Digital Differential Analyzer)
- Bresenham Line
- Midpoint Circle
- Midpoint Ellipse
"""

import math


# ─────────────────────────────────────────────────────────────
# ALGORITMA GARIS
# ─────────────────────────────────────────────────────────────

def dda_line(x0, y0, x1, y1):
    """
    Digital Differential Analyzer (DDA) Line Algorithm.
    Menghitung titik-titik sepanjang garis dari (x0,y0) ke (x1,y1).
    Returns: list of (x, y) integer points
    """
    points = []
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return [(x0, y0)]
    x_inc = dx / steps
    y_inc = dy / steps
    x, y = float(x0), float(y0)
    for _ in range(int(steps) + 1):
        points.append((round(x), round(y)))
        x += x_inc
        y += y_inc
    return points


def bresenham_line(x0, y0, x1, y1):
    """
    Bresenham's Line Algorithm.
    Menggunakan integer arithmetic untuk efisiensi.
    Returns: list of (x, y) integer points
    """
    points = []
    dx = abs(x1 - x0)
    dy = abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy

    while True:
        points.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy
            x0 += sx
        if e2 < dx:
            err += dx
            y0 += sy
    return points


def dashed_line_points(x0, y0, x1, y1, dash_len=10, gap_len=5, algorithm='bresenham'):
    """
    Menghasilkan segmen putus-putus.
    Returns: list of list of points (setiap sub-list = satu segmen dash)
    """
    all_points = (bresenham_line if algorithm == 'bresenham' else dda_line)(x0, y0, x1, y1)
    segments = []
    i = 0
    while i < len(all_points):
        seg = all_points[i:i + dash_len]
        if seg:
            segments.append(seg)
        i += dash_len + gap_len
    return segments


def dotted_line_points(x0, y0, x1, y1, gap=4):
    """
    Menghasilkan titik-titik (dotted line).
    """
    all_points = bresenham_line(x0, y0, x1, y1)
    return all_points[::gap]


# ─────────────────────────────────────────────────────────────
# ALGORITMA LINGKARAN & ELIPS
# ─────────────────────────────────────────────────────────────

def midpoint_circle(cx, cy, r):
    """
    Midpoint Circle Algorithm.
    Menggambar lingkaran dengan pusat (cx,cy) dan jari-jari r.
    Returns: list of (x, y) points (semua 8 oktan)
    """
    points = []
    x = 0
    y = r
    p = 1 - r  # parameter awal

    def plot_circle_points(cx, cy, x, y):
        pts = [
            (cx + x, cy + y), (cx - x, cy + y),
            (cx + x, cy - y), (cx - x, cy - y),
            (cx + y, cy + x), (cx - y, cy + x),
            (cx + y, cy - x), (cx - y, cy - x),
        ]
        return pts

    points.extend(plot_circle_points(cx, cy, x, y))
    while x < y:
        x += 1
        if p < 0:
            p += 2 * x + 1
        else:
            y -= 1
            p += 2 * (x - y) + 1
        points.extend(plot_circle_points(cx, cy, x, y))

    return points


def midpoint_ellipse(cx, cy, rx, ry):
    """
    Midpoint Ellipse Algorithm.
    Menggambar elips dengan pusat (cx,cy), semi-axis rx dan ry.
    Returns: list of (x, y) points
    """
    points = []
    x = 0
    y = ry

    # Region 1
    d1 = (ry * ry) - (rx * rx * ry) + (0.25 * rx * rx)
    dx = 2 * ry * ry * x
    dy = 2 * rx * rx * y

    while dx < dy:
        points += [(cx + x, cy + y), (cx - x, cy + y),
                   (cx + x, cy - y), (cx - x, cy - y)]
        x += 1
        dx += 2 * ry * ry
        if d1 < 0:
            d1 += dx + ry * ry
        else:
            y -= 1
            dy -= 2 * rx * rx
            d1 += dx - dy + ry * ry

    # Region 2
    d2 = ((ry * ry) * ((x + 0.5) ** 2) +
          (rx * rx) * ((y - 1) ** 2) -
          (rx * rx * ry * ry))

    while y >= 0:
        points += [(cx + x, cy + y), (cx - x, cy + y),
                   (cx + x, cy - y), (cx - x, cy - y)]
        y -= 1
        dy -= 2 * rx * rx
        if d2 > 0:
            d2 += rx * rx - dy
        else:
            x += 1
            dx += 2 * ry * ry
            d2 += dx - dy + rx * rx

    return points


def polygon_points(vertices):
    """
    Menghasilkan titik-titik batas polygon dari daftar vertices.
    Menghubungkan setiap sisi dengan Bresenham.
    """
    points = []
    n = len(vertices)
    for i in range(n):
        x0, y0 = vertices[i]
        x1, y1 = vertices[(i + 1) % n]
        points.extend(bresenham_line(x0, y0, x1, y1))
    return points