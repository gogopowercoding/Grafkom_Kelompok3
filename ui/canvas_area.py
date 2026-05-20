from __future__ import annotations

import math
import tkinter as tk
from typing import Iterable, List, Sequence, Tuple

from algorithm.atribut import apply_line_style
from algorithm.bangun_datar import polygon_points
from algorithm.fill import boundary_fill, flood_fill
from algorithm.garis import line_points
from algorithm.lingkaran import circle_control_points, circle_midpoint, ellipse_control_points, ellipse_midpoint
from ui.constants import AXIS, CANVAS_HEIGHT, CANVAS_WIDTH, WHITE
from ui.tool import DrawableItem, FillAction, ShapeObject, StrokeObject

Point = Tuple[int, int]


class PixelCanvas:
    """Kanvas berbasis piksel dengan koordinat kartesius di tengah canvas."""
    def __init__(self, parent: tk.Widget, width: int = CANVAS_WIDTH, height: int = CANVAS_HEIGHT) -> None:
        self.width = width
        self.height = height
        self.center_x = width // 2
        self.center_y = height // 2
        self.pixels: List[List[str]] = [[WHITE for _ in range(width)] for _ in range(height)]
        self.image = tk.PhotoImage(width=width, height=height)

        self.canvas = tk.Canvas(parent, width=width, height=height, bg="#64748b", highlightthickness=0, cursor="crosshair")
        self.image_id = self.canvas.create_image(0, 0, image=self.image, anchor="nw")
        self.preview_id: int | None = None
        self.selection_id: int | None = None
        self.coord_text_id: int | None = None
        self.show_coordinates = True
        self.show_axes = True
        self.axis_items: List[int] = []

        self.clear_pixels()
        self.draw_axes()

    # Koordinat
    def logical_to_screen(self, point: Point) -> Point:
        x, y = point
        return (self.center_x + int(round(x)), self.center_y - int(round(y)))

    def screen_to_logical(self, sx: int, sy: int) -> Point:
        return (int(round(sx - self.center_x)), int(round(self.center_y - sy)))

    def inside_screen(self, sx: int, sy: int) -> bool:
        return 0 <= sx < self.width and 0 <= sy < self.height

    def inside_logical(self, point: Point) -> bool:
        sx, sy = self.logical_to_screen(point)
        return self.inside_screen(sx, sy)

    # Pixel helper
    def clear_pixels(self) -> None:
        self.pixels = [[WHITE for _ in range(self.width)] for _ in range(self.height)]
        self.image.put(WHITE, to=(0, 0, self.width, self.height))

    def _set_pixel_screen(self, sx: int, sy: int, color: str, thickness: int = 1) -> None:
        radius = max(0, thickness // 2)
        for yy in range(sy - radius, sy + radius + 1):
            for xx in range(sx - radius, sx + radius + 1):
                if self.inside_screen(xx, yy):
                    self.pixels[yy][xx] = color

    def draw_points_logical(self, points: Sequence[Point], color: str, thickness: int = 1, style: str = "solid") -> None:
        for point in apply_line_style(points, style):
            sx, sy = self.logical_to_screen(point)
            self._set_pixel_screen(sx, sy, color, thickness)
        self.flush_pixels()


    def draw_points_logical_live(self, points: Sequence[Point], color: str, thickness: int = 1, style: str = "solid") -> None:
        """Gambar inkremental untuk brush/eraser saat drag agar tidak render ulang satu canvas penuh."""
        changed: set[Point] = set()
        radius = max(0, thickness // 2)
        for point in apply_line_style(points, style):
            sx, sy = self.logical_to_screen(point)
            for yy in range(sy - radius, sy + radius + 1):
                for xx in range(sx - radius, sx + radius + 1):
                    if self.inside_screen(xx, yy):
                        self.pixels[yy][xx] = color
                        changed.add((xx, yy))
        for xx, yy in changed:
            self.image.put(color, to=(xx, yy, xx + 1, yy + 1))
        self.raise_overlays()

    def flush_pixels(self) -> None:
        """Render seluruh frame buffer ke PhotoImage."""
        for y, row in enumerate(self.pixels):
            self.image.put("{" + " ".join(row) + "}", to=(0, y))
        self.raise_overlays()

    def draw_axes(self) -> None:
        for item in self.axis_items:
            self.canvas.delete(item)
        self.axis_items.clear()

        if not self.show_axes:
            self.raise_overlays()
            return

        self.axis_items.append(
            self.canvas.create_line(0, self.center_y, self.width, self.center_y, fill=AXIS, dash=(5, 5), width=1, tags="axis")
        )
        self.axis_items.append(
            self.canvas.create_line(self.center_x, 0, self.center_x, self.height, fill=AXIS, dash=(5, 5), width=1, tags="axis")
        )
        self.axis_items.append(
            self.canvas.create_text(self.center_x + 18, self.center_y - 14, text="(0,0)", fill=AXIS, font=("Segoe UI", 9, "bold"), tags="axis")
        )
        self.axis_items.append(
            self.canvas.create_text(self.width - 20, self.center_y - 12, text="+X", fill=AXIS, font=("Segoe UI", 8, "bold"), tags="axis")
        )
        self.axis_items.append(
            self.canvas.create_text(self.center_x + 16, 14, text="+Y", fill=AXIS, font=("Segoe UI", 8, "bold"), tags="axis")
        )
        self.raise_overlays()

    def raise_overlays(self) -> None:
        self.canvas.tag_raise("axis")
        self.canvas.tag_raise("preview")
        self.canvas.tag_raise("selection")
        self.canvas.tag_raise("coord")

    def set_show_axes(self, show: bool) -> None:
        """Tampilkan/sembunyikan garis bantu sumbu X, Y, label origin, +X, dan +Y."""
        self.show_axes = bool(show)
        self.draw_axes()

    def set_show_coordinates(self, show: bool) -> None:
        self.show_coordinates = bool(show)
        if not self.show_coordinates and self.coord_text_id is not None:
            self.canvas.delete(self.coord_text_id)
            self.coord_text_id = None

    # Renderer item
    def render_items(self, items: Sequence[DrawableItem]) -> None:
        self.clear_pixels()
        for item in items:
            if isinstance(item, ShapeObject):
                self._render_shape(item)
            elif isinstance(item, StrokeObject):
                self._render_stroke(item)
            elif isinstance(item, FillAction):
                self._render_fill(item)
        self.flush_pixels()

    def _render_shape(self, item: ShapeObject) -> None:
        points = self.shape_to_draw_points(item)
        for point in apply_line_style(points, item.line_style):
            sx, sy = self.logical_to_screen(point)
            self._set_pixel_screen(sx, sy, item.color, item.thickness)

    def _render_stroke(self, item: StrokeObject) -> None:
        if len(item.points) == 1:
            points = [item.points[0]]
        else:
            points: List[Point] = []
            for p1, p2 in zip(item.points, item.points[1:]):
                points += line_points(p1, p2, item.algorithm)
        for point in apply_line_style(points, item.line_style):
            sx, sy = self.logical_to_screen(point)
            self._set_pixel_screen(sx, sy, item.color, item.thickness)

    def _render_fill(self, item: FillAction) -> None:
        sx, sy = self.logical_to_screen(item.point)
        if item.algorithm == "boundary":
            boundary_fill(self.pixels, sx, sy, item.fill_color, item.boundary_color)
        else:
            flood_fill(self.pixels, sx, sy, item.fill_color)

    def shape_to_draw_points(self, item: ShapeObject) -> List[Point]:
        v = item.vertices
        if not v:
            return []
        if item.kind == "line" and len(v) >= 2:
            return line_points(v[0], v[1], item.algorithm)
        if item.kind == "circle" and len(v) >= 2:
            cx, cy = v[0]
            ex, ey = v[1]
            radius = round(math.hypot(ex - cx, ey - cy))
            return circle_midpoint(cx, cy, radius)
        if item.kind == "ellipse" and len(v) >= 2:
            x1, y1 = v[0]
            x2, y2 = v[1]
            cx = round((x1 + x2) / 2)
            cy = round((y1 + y2) / 2)
            rx = round(abs(x2 - x1) / 2)
            ry = round(abs(y2 - y1) / 2)
            return ellipse_midpoint(cx, cy, rx, ry)
        return polygon_points(v, item.algorithm, closed=True)

    def item_control_points(self, item: ShapeObject | StrokeObject) -> List[Point]:
        if isinstance(item, StrokeObject):
            return item.points[:]
        if item.kind == "circle" and len(item.vertices) >= 2:
            return circle_control_points(item.vertices[0], item.vertices[1])
        if item.kind == "ellipse" and len(item.vertices) >= 2:
            return ellipse_control_points(item.vertices[0], item.vertices[1])
        return item.vertices[:]

    # Preview dan seleksi
    def clear_preview(self) -> None:
        if self.preview_id is not None:
            self.canvas.delete(self.preview_id)
            self.preview_id = None

    def draw_preview(self, kind: str, vertices: Sequence[Point], color: str = "#38bdf8") -> None:
        self.clear_preview()
        if not vertices:
            return
        screen_points = [self.logical_to_screen(p) for p in vertices]

        if kind == "line" and len(screen_points) >= 2:
            self.preview_id = self.canvas.create_line(*screen_points[0], *screen_points[1], fill=color, dash=(4, 4), width=2, tags="preview")
        elif kind == "circle" and len(screen_points) >= 2:
            c = screen_points[0]
            e = screen_points[1]
            r = round(math.hypot(e[0] - c[0], e[1] - c[1]))
            self.preview_id = self.canvas.create_oval(c[0] - r, c[1] - r, c[0] + r, c[1] + r, outline=color, dash=(4, 4), width=2, tags="preview")
        elif kind == "ellipse" and len(screen_points) >= 2:
            p1 = screen_points[0]
            p2 = screen_points[1]
            self.preview_id = self.canvas.create_oval(p1[0], p1[1], p2[0], p2[1], outline=color, dash=(4, 4), width=2, tags="preview")
        else:
            flat: List[int] = []
            for sx, sy in screen_points:
                flat.extend([sx, sy])
            if len(screen_points) == 2:
                self.preview_id = self.canvas.create_line(*screen_points[0], *screen_points[1], fill=color, dash=(4, 4), width=2, tags="preview")
            elif len(screen_points) >= 3:
                self.preview_id = self.canvas.create_polygon(flat, outline=color, fill="", dash=(4, 4), width=2, tags="preview")
        self.raise_overlays()

    def update_coord_text(self, sx: int, sy: int) -> None:
        if not self.show_coordinates:
            return
        lx, ly = self.screen_to_logical(sx, sy)
        if self.coord_text_id is not None:
            self.canvas.delete(self.coord_text_id)
        self.coord_text_id = self.canvas.create_text(
            82,
            self.height - 16,
            text=f"x={lx}, y={ly}",
            fill=AXIS,
            font=("Consolas", 9, "bold"),
            tags="coord",
        )
        self.raise_overlays()

    def clear_selection_box(self) -> None:
        if self.selection_id is not None:
            self.canvas.delete(self.selection_id)
            self.selection_id = None

    def update_selection_box(self, item: ShapeObject | StrokeObject | None) -> None:
        self.clear_selection_box()
        if item is None:
            return
        bounds = self.item_screen_bounds(item)
        if bounds is None:
            return
        x1, y1, x2, y2 = bounds
        pad = 7
        self.selection_id = self.canvas.create_rectangle(
            x1 - pad,
            y1 - pad,
            x2 + pad,
            y2 + pad,
            outline="#fbbf24",
            dash=(6, 3),
            width=2,
            tags="selection",
        )
        self.raise_overlays()

    def item_screen_bounds(self, item: ShapeObject | StrokeObject) -> tuple[int, int, int, int] | None:
        points = self.item_control_points(item) if isinstance(item, ShapeObject) else item.points
        if not points:
            return None
        screen_points = [self.logical_to_screen(p) for p in points]
        xs = [p[0] for p in screen_points]
        ys = [p[1] for p in screen_points]
        return (min(xs), min(ys), max(xs), max(ys))
