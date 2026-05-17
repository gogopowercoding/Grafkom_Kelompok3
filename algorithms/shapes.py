"""
Template Bangun Datar
Menghasilkan vertices untuk berbagai bentuk geometri
"""

import math


class ShapeTemplates:
    """
    Factory class untuk menghasilkan vertices berbagai bangun datar.
    Semua bentuk di-center di (cx, cy).
    """

    @staticmethod
    def circle(cx, cy, r):
        """Lingkaran → pakai Midpoint Circle di canvas"""
        return {'type': 'circle', 'cx': cx, 'cy': cy, 'r': r}

    @staticmethod
    def ellipse(cx, cy, rx, ry):
        """Elips → pakai Midpoint Ellipse di canvas"""
        return {'type': 'ellipse', 'cx': cx, 'cy': cy, 'rx': rx, 'ry': ry}

    @staticmethod
    def triangle_equilateral(cx, cy, size):
        """Segitiga sama sisi"""
        h = size * math.sqrt(3) / 2
        return [
            (cx,              cy - h * 2 / 3),
            (cx - size / 2,   cy + h / 3),
            (cx + size / 2,   cy + h / 3),
        ]

    @staticmethod
    def triangle_right(cx, cy, w, h):
        """Segitiga siku-siku"""
        return [
            (cx - w // 2, cy + h // 2),
            (cx - w // 2, cy - h // 2),
            (cx + w // 2, cy + h // 2),
        ]

    @staticmethod
    def triangle_isoceles(cx, cy, w, h):
        """Segitiga sama kaki"""
        return [
            (cx,          cy - h // 2),
            (cx - w // 2, cy + h // 2),
            (cx + w // 2, cy + h // 2),
        ]

    @staticmethod
    def square(cx, cy, size):
        """Persegi"""
        half = size // 2
        return [
            (cx - half, cy - half),
            (cx + half, cy - half),
            (cx + half, cy + half),
            (cx - half, cy + half),
        ]

    @staticmethod
    def rectangle(cx, cy, w, h):
        """Persegi panjang"""
        hw, hh = w // 2, h // 2
        return [
            (cx - hw, cy - hh),
            (cx + hw, cy - hh),
            (cx + hw, cy + hh),
            (cx - hw, cy + hh),
        ]

    @staticmethod
    def diamond(cx, cy, w, h):
        """Belah ketupat"""
        hw, hh = w // 2, h // 2
        return [
            (cx,      cy - hh),
            (cx + hw, cy),
            (cx,      cy + hh),
            (cx - hw, cy),
        ]

    @staticmethod
    def kite(cx, cy, w, h):
        """
        Layang-layang:
        top vertex di 1/4 dari atas, bottom di bawah,
        left & right di tengah vertikal
        """
        hw = w // 2
        top_y    = cy - h * 3 // 4
        bottom_y = cy + h // 4
        mid_y    = cy - h // 4
        return [
            (cx,      top_y),
            (cx + hw, mid_y),
            (cx,      bottom_y),
            (cx - hw, mid_y),
        ]

    @staticmethod
    def parallelogram(cx, cy, w, h, skew=40):
        """Jajar genjang"""
        hw, hh = w // 2, h // 2
        return [
            (cx - hw + skew, cy - hh),
            (cx + hw + skew, cy - hh),
            (cx + hw - skew, cy + hh),
            (cx - hw - skew, cy + hh),
        ]

    @staticmethod
    def trapezoid(cx, cy, w_top, w_bot, h):
        """Trapesium"""
        hw_top = w_top // 2
        hw_bot = w_bot // 2
        hh = h // 2
        return [
            (cx - hw_top, cy - hh),
            (cx + hw_top, cy - hh),
            (cx + hw_bot, cy + hh),
            (cx - hw_bot, cy + hh),
        ]

    @staticmethod
    def regular_polygon(cx, cy, r, n):
        """Regular polygon dengan n sisi"""
        vertices = []
        for i in range(n):
            angle = math.radians(360 * i / n - 90)
            vertices.append((
                int(cx + r * math.cos(angle)),
                int(cy + r * math.sin(angle))
            ))
        return vertices

    @staticmethod
    def star(cx, cy, r_outer, r_inner, n=5):
        """Bintang dengan n sudut"""
        vertices = []
        for i in range(2 * n):
            angle = math.radians(360 * i / (2 * n) - 90)
            r = r_outer if i % 2 == 0 else r_inner
            vertices.append((
                int(cx + r * math.cos(angle)),
                int(cy + r * math.sin(angle))
            ))
        return vertices

    @staticmethod
    def get_center(vertices):
        """Hitung centroid dari vertices"""
        n = len(vertices)
        cx = sum(v[0] for v in vertices) / n
        cy = sum(v[1] for v in vertices) / n
        return (cx, cy)