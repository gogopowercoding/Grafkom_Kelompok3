"""
Algoritma Pewarnaan Area
- Boundary Fill (Stack-based, iterative)
"""


def boundary_fill(surface_array, x, y, fill_color, boundary_color, width, height):
    """
    Boundary Fill Algorithm (4-connected, iterative menggunakan stack).
    
    Parameters:
        surface_array: bytearray atau array 2D representasi pixel [y][x] -> (r,g,b)
        x, y        : titik awal fill
        fill_color  : tuple (r,g,b) warna pengisi
        boundary_color: tuple (r,g,b) warna batas
        width, height : ukuran canvas
    
    Returns:
        set of (x,y) points yang harus diwarnai
    """
    if x < 0 or x >= width or y < 0 or y >= height:
        return set()

    target_color = surface_array.get_at((x, y))[:3]

    # Jika sudah warna isi atau warna batas, stop
    if target_color == fill_color or target_color == boundary_color:
        return set()

    filled = set()
    stack = [(x, y)]

    while stack:
        cx, cy = stack.pop()

        if cx < 0 or cx >= width or cy < 0 or cy >= height:
            continue
        if (cx, cy) in filled:
            continue

        current = surface_array.get_at((cx, cy))[:3]
        if current == boundary_color or current == fill_color:
            continue

        filled.add((cx, cy))

        # 4-connected neighbors
        stack.append((cx + 1, cy))
        stack.append((cx - 1, cy))
        stack.append((cx, cy + 1))
        stack.append((cx, cy - 1))

        # Safety limit untuk mencegah infinite loop pada area sangat besar
        if len(filled) > 500_000:
            break

    return filled


def scanline_fill(vertices, width, height):
    """
    Scanline Fill Algorithm untuk polygon.
    Lebih efisien dari boundary fill untuk polygon yang terdefinisi oleh vertices.
    
    Returns: set of (x,y) points
    """
    if len(vertices) < 3:
        return set()

    filled = set()
    ys = [v[1] for v in vertices]
    y_min = max(0, int(min(ys)))
    y_max = min(height - 1, int(max(ys)))

    for y in range(y_min, y_max + 1):
        intersections = []
        n = len(vertices)
        for i in range(n):
            x0, y0 = vertices[i]
            x1, y1 = vertices[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                if y1 - y0 != 0:
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    intersections.append(int(x))
        intersections.sort()
        for k in range(0, len(intersections) - 1, 2):
            x_start = max(0, intersections[k])
            x_end = min(width - 1, intersections[k + 1])
            for x in range(x_start, x_end + 1):
                filled.add((x, y))

    return filled