"""
Transformasi Geometri berbasis Matriks 3x3 (Homogeneous Coordinates)
- Translasi
- Rotasi
- Scaling
- Refleksi (X, Y, origin, y=x)
- Shear (X, Y)
"""

import math


class TransformMatrix:
    """
    Representasi matriks transformasi 3x3 dengan koordinat homogen.
    Titik 2D direpresentasikan sebagai [x, y, 1].
    """

    def __init__(self, matrix=None):
        if matrix is None:
            self.m = self._identity()
        else:
            self.m = [row[:] for row in matrix]

    @staticmethod
    def _identity():
        return [[1, 0, 0],
                [0, 1, 0],
                [0, 0, 1]]

    @staticmethod
    def identity():
        return TransformMatrix()

    def multiply(self, other):
        """Perkalian matriks: self × other"""
        result = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        for i in range(3):
            for j in range(3):
                for k in range(3):
                    result[i][j] += self.m[i][k] * other.m[k][j]
        return TransformMatrix(result)

    def apply(self, x, y):
        """Transformasi titik (x, y) → (x', y')"""
        m = self.m
        xp = m[0][0] * x + m[0][1] * y + m[0][2]
        yp = m[1][0] * x + m[1][1] * y + m[1][2]
        w  = m[2][0] * x + m[2][1] * y + m[2][2]
        if w != 0:
            return (xp / w, yp / w)
        return (xp, yp)

    def apply_points(self, points):
        """Transformasi list of (x, y) → list of (x', y')"""
        return [self.apply(px, py) for (px, py) in points]

    def apply_int(self, x, y):
        """Apply dan kembalikan integer"""
        xp, yp = self.apply(x, y)
        return (int(round(xp)), int(round(yp)))

    # ─── Factory methods ──────────────────────────────────────

    @staticmethod
    def translation(tx, ty):
        """Matriks translasi: geser sebesar (tx, ty)"""
        m = [[1, 0, tx],
             [0, 1, ty],
             [0, 0,  1]]
        return TransformMatrix(m)

    @staticmethod
    def rotation(angle_deg, cx=0, cy=0):
        """
        Matriks rotasi sebesar angle_deg derajat.
        Rotasi terhadap titik (cx, cy).
        """
        a = math.radians(angle_deg)
        cos_a = math.cos(a)
        sin_a = math.sin(a)
        # T(-cx,-cy) · R · T(cx,cy)
        m = [[cos_a, -sin_a, -cx * cos_a + cy * sin_a + cx],
             [sin_a,  cos_a, -cx * sin_a - cy * cos_a + cy],
             [0,      0,      1]]
        return TransformMatrix(m)

    @staticmethod
    def scaling(sx, sy, cx=0, cy=0):
        """
        Matriks scaling dengan faktor (sx, sy).
        Scaling terhadap titik pusat (cx, cy).
        """
        m = [[sx, 0,  cx * (1 - sx)],
             [0,  sy, cy * (1 - sy)],
             [0,  0,  1]]
        return TransformMatrix(m)

    # ─── Refleksi ─────────────────────────────────────────────

    @staticmethod
    def reflection_x():
        """Refleksi terhadap sumbu X: y → -y"""
        m = [[1,  0, 0],
             [0, -1, 0],
             [0,  0, 1]]
        return TransformMatrix(m)

    @staticmethod
    def reflection_y():
        """Refleksi terhadap sumbu Y: x → -x"""
        m = [[-1, 0, 0],
             [0,  1, 0],
             [0,  0, 1]]
        return TransformMatrix(m)

    @staticmethod
    def reflection_origin():
        """Refleksi terhadap titik pusat (0,0): x→-x, y→-y"""
        m = [[-1,  0, 0],
             [0,  -1, 0],
             [0,   0, 1]]
        return TransformMatrix(m)

    @staticmethod
    def reflection_yx():
        """Refleksi terhadap garis y = x: swap x dan y"""
        m = [[0, 1, 0],
             [1, 0, 0],
             [0, 0, 1]]
        return TransformMatrix(m)

    # ─── Shear ────────────────────────────────────────────────

    @staticmethod
    def shear_x(shx):
        """Shear terhadap sumbu X: x' = x + shx*y"""
        m = [[1, shx, 0],
             [0, 1,   0],
             [0, 0,   1]]
        return TransformMatrix(m)

    @staticmethod
    def shear_y(shy):
        """Shear terhadap sumbu Y: y' = y + shy*x"""
        m = [[1,   0, 0],
             [shy, 1, 0],
             [0,   0, 1]]
        return TransformMatrix(m)

    # ─── Komposisi ────────────────────────────────────────────

    def then(self, other):
        """Komposisi transformasi: aplikasikan self terlebih dahulu, lalu other"""
        return other.multiply(self)

    def __repr__(self):
        rows = '\n'.join(['  ' + str(row) for row in self.m])
        return f"TransformMatrix(\n{rows}\n)"


def transform_vertices(vertices, matrix):
    """
    Terapkan matriks transformasi pada list vertices.
    vertices: list of (x, y)
    Returns: list of (x, y) after transform (float)
    """
    return [matrix.apply(x, y) for x, y in vertices]


def transform_vertices_int(vertices, matrix):
    """
    Terapkan matriks transformasi dan kembalikan integer.
    """
    return [(int(round(matrix.apply(x, y)[0])),
             int(round(matrix.apply(x, y)[1])))
            for x, y in vertices]