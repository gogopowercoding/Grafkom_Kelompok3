from __future__ import annotations

import copy
import os
import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from typing import List, Sequence, Tuple

from algorithm import transformasi
from algorithm.bangun_datar import kite_vertices, rectangle_vertices, right_triangle_vertices, trapezoid_vertices
from algorithm.garis import line_points
from algorithm.lingkaran import circle_control_points, ellipse_control_points
from ui.canvas_area import PixelCanvas
from ui.constants import BLACK, CANVAS_HEIGHT, CANVAS_WIDTH, DARK, PANEL, TEXT, WHITE
from ui.panel import PanelBuilder
from ui.tool import DrawableItem, FillAction, KIND_NAMES, SelectableItem, ShapeObject, StrokeObject, TOOL_LABELS

Point = Tuple[int, int]


class GrafikaPaint2D(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Grafika Paint 2D - Object Transform + Axis Center")
        self.geometry("1460x780")
        self.minsize(1240, 720)
        self.configure(bg=DARK)

        self.tool_var = tk.StringVar(value="select")
        self.line_algorithm_var = tk.StringVar(value="bresenham")
        self.fill_algorithm_var = tk.StringVar(value="flood")
        self.line_style_var = tk.StringVar(value="solid")
        self.thickness_var = tk.IntVar(value=2)
        self.replace_object_var = tk.BooleanVar(value=True)
        # Garis bantu/sumbu kartesius yang melewati pusat canvas (0,0)
        self.show_axes_var = tk.BooleanVar(value=True)
        # Teks koordinat cursor di pojok bawah canvas
        self.show_coordinates_var = tk.BooleanVar(value=True)
        self.pivot_mode_var = tk.StringVar(value="pivot objek")
        self.selected_object_label_var = tk.StringVar(value="")

        self.current_color = BLACK
        self.boundary_color = BLACK
        self.status_var = tk.StringVar(value="Gunakan tool Select untuk memilih objek. Titik tengah canvas adalah koordinat (0,0).")

        self.tx_var = tk.StringVar(value="80")
        self.ty_var = tk.StringVar(value="40")
        self.sx_var = tk.StringVar(value="1.25")
        self.sy_var = tk.StringVar(value="1.25")
        self.angle_var = tk.StringVar(value="30")
        self.shx_var = tk.StringVar(value="0.35")
        self.shy_var = tk.StringVar(value="0.00")

        self.items: List[DrawableItem] = []
        self.history: List[tuple[List[DrawableItem], int | None]] = []
        self.next_id = 1
        self.selected_item_id: int | None = None

        self.start_point: Point | None = None
        self.current_stroke_points: List[Point] = []
        self.polygon_vertices: List[Point] = []
        self.polygon_started_with_history = False

        self.color_preview: tk.Label | None = None
        self.boundary_preview: tk.Label | None = None
        self.object_combo = None

        self._build_ui()
        self._bind_events()
        self.refresh_scene()

    # UI setup
    def _build_ui(self) -> None:
        builder = PanelBuilder(self)
        left, center, right = builder.build_layout()
        builder.build_tool_panel(left)
        builder.build_top_options(center)

        canvas_wrap = tk.Frame(center, bg=PANEL)
        canvas_wrap.grid(row=1, column=0, sticky="nsew")
        canvas_wrap.rowconfigure(0, weight=1)
        canvas_wrap.columnconfigure(0, weight=1)
        self.pixel_canvas = PixelCanvas(canvas_wrap, CANVAS_WIDTH, CANVAS_HEIGHT)
        self.pixel_canvas.canvas.grid(row=0, column=0, padx=8, pady=8)

        builder.build_transform_panel(right)
        builder.build_statusbar()

    def _bind_events(self) -> None:
        self.show_axes_var.trace_add("write", lambda *_args: self.toggle_axes())
        self.show_coordinates_var.trace_add("write", lambda *_args: self.toggle_coordinates())
        canvas = self.pixel_canvas.canvas
        canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        canvas.bind("<B1-Motion>", self.on_mouse_drag)
        canvas.bind("<Motion>", self.on_mouse_move)
        canvas.bind("<ButtonRelease-1>", self.on_mouse_up)
        canvas.bind("<ButtonPress-3>", lambda _event: self.finish_polygon())
        self.bind("<Return>", lambda _event: self.finish_polygon())
        self.bind("<Escape>", lambda _event: self.cancel_preview())
        self.bind("<Control-z>", lambda _event: self.undo())
        self.bind("<Delete>", lambda _event: self.delete_selected_object())

    def toggle_axes(self) -> None:
        show = self.show_axes_var.get()
        self.pixel_canvas.set_show_axes(show)
        self.status_var.set("Garis bantu sumbu X/Y ditampilkan." if show else "Garis bantu sumbu X/Y disembunyikan.")

    def toggle_coordinates(self) -> None:
        show = self.show_coordinates_var.get()
        self.pixel_canvas.set_show_coordinates(show)
        self.status_var.set("Koordinat cursor ditampilkan." if show else "Koordinat cursor disembunyikan.")

    # Object utility
    def _new_id(self) -> int:
        item_id = self.next_id
        self.next_id += 1
        return item_id

    def _make_name(self, item_id: int, kind: str) -> str:
        return f"{item_id} - {KIND_NAMES.get(kind, kind)}"

    def _push_history(self) -> None:
        if len(self.history) >= 20:
            self.history.pop(0)
        self.history.append((copy.deepcopy(self.items), self.selected_item_id))

    def undo(self) -> None:
        if not self.history:
            self.status_var.set("Tidak ada aksi yang bisa di-undo.")
            return
        self.items, self.selected_item_id = self.history.pop()
        self.refresh_scene()
        self.status_var.set("Undo berhasil.")

    def clear_canvas(self) -> None:
        self._push_history()
        self.items.clear()
        self.selected_item_id = None
        self.polygon_vertices.clear()
        self.polygon_started_with_history = False
        self.cancel_preview()
        self.refresh_scene()
        self.status_var.set("Kanvas dibersihkan.")

    def refresh_scene(self) -> None:
        self.pixel_canvas.render_items(self.items)
        self.pixel_canvas.draw_axes()
        self._refresh_object_combo()
        self._refresh_selection_box()

    def _refresh_object_combo(self) -> None:
        labels = [item.name for item in self.items if self._is_selectable(item)]
        if self.object_combo is not None:
            self.object_combo.configure(values=labels)

        selected = self.get_selected_item()
        if selected is not None:
            self.selected_object_label_var.set(selected.name)
        else:
            self.selected_object_label_var.set("")

    def _refresh_selection_box(self) -> None:
        item = self.get_selected_item()
        self.pixel_canvas.update_selection_box(item)

    def _is_selectable(self, item: DrawableItem) -> bool:
        return isinstance(item, (ShapeObject, StrokeObject))

    def get_selected_item(self) -> SelectableItem | None:
        if self.selected_item_id is None:
            return None
        for item in self.items:
            if self._is_selectable(item) and item.item_id == self.selected_item_id:
                return item
        return None

    def on_object_combo_selected(self, _event: tk.Event | None = None) -> None:
        value = self.selected_object_label_var.get()
        try:
            item_id = int(value.split(" - ", 1)[0])
        except (ValueError, IndexError):
            return
        self.selected_item_id = item_id
        self._refresh_selection_box()
        self.status_var.set(f"Objek terpilih: {value}.")

    def _select_item_at_screen(self, sx: int, sy: int) -> None:
        margin = 8
        for item in reversed(self.items):
            if not self._is_selectable(item):
                continue
            bounds = self.pixel_canvas.item_screen_bounds(item)
            if bounds is None:
                continue
            x1, y1, x2, y2 = bounds
            if x1 - margin <= sx <= x2 + margin and y1 - margin <= sy <= y2 + margin:
                self.selected_item_id = item.item_id
                self._refresh_object_combo()
                self._refresh_selection_box()
                self.status_var.set(f"Objek terpilih: {item.name}. Silakan transformasi di panel kanan.")
                return
        self.selected_item_id = None
        self._refresh_object_combo()
        self._refresh_selection_box()
        self.status_var.set("Tidak ada objek yang terkena klik. Coba klik dekat bentuk/bounding box.")

    # Mouse handling
    def _event_logical_point(self, event: tk.Event) -> Point:
        return self.pixel_canvas.screen_to_logical(int(event.x), int(event.y))

    def on_mouse_down(self, event: tk.Event) -> None:
        if not self.pixel_canvas.inside_screen(int(event.x), int(event.y)):
            return

        tool = self.tool_var.get()
        point = self._event_logical_point(event)
        self.start_point = point

        if tool == "select":
            self._select_item_at_screen(int(event.x), int(event.y))
            return

        if tool == "fill":
            self._push_history()
            item_id = self._new_id()
            fill = FillAction(
                item_id=item_id,
                name=self._make_name(item_id, "fill_action"),
                point=point,
                fill_color=self.current_color,
                boundary_color=self.boundary_color,
                algorithm=self.fill_algorithm_var.get(),
            )
            self.items.append(fill)
            self.refresh_scene()
            self.status_var.set(f"{self.fill_algorithm_var.get().title()} Fill diterapkan di titik {point}.")
            return

        if tool == "polygon":
            if not self.polygon_vertices:
                self._push_history()
                self.polygon_started_with_history = True
            self.polygon_vertices.append(point)
            self._draw_polygon_preview()
            self.status_var.set(f"Polygon: {len(self.polygon_vertices)} titik. Enter/klik kanan untuk selesai.")
            return

        if tool in {"brush", "eraser"}:
            self._push_history()
            self.current_stroke_points = [point]
            color = WHITE if tool == "eraser" else self.current_color
            self.pixel_canvas.draw_points_logical_live([point], color, self.thickness_var.get(), "solid")
            self.status_var.set("Menggambar brush..." if tool == "brush" else "Menghapus area...")
            return

        # Shape tools memakai preview sampai mouse dilepas.
        self._push_history()
        self.pixel_canvas.clear_preview()

    def on_mouse_drag(self, event: tk.Event) -> None:
        if not self.pixel_canvas.inside_screen(int(event.x), int(event.y)):
            return
        point = self._event_logical_point(event)
        tool = self.tool_var.get()

        if tool in {"brush", "eraser"} and self.current_stroke_points:
            previous = self.current_stroke_points[-1]
            if previous == point:
                return
            self.current_stroke_points.append(point)
            color = WHITE if tool == "eraser" else self.current_color
            points = line_points(previous, point, self.line_algorithm_var.get())
            self.pixel_canvas.draw_points_logical_live(points, color, self.thickness_var.get(), "solid")
            return

        if self.start_point is not None and tool not in {"select", "fill", "polygon"}:
            preview_kind, vertices = self._shape_vertices_for_tool(tool, self.start_point, point)
            self.pixel_canvas.draw_preview(preview_kind, vertices)

    def on_mouse_move(self, event: tk.Event) -> None:
        if self.pixel_canvas.inside_screen(int(event.x), int(event.y)):
            self.pixel_canvas.update_coord_text(int(event.x), int(event.y))

    def on_mouse_up(self, event: tk.Event) -> None:
        if not self.start_point:
            return
        tool = self.tool_var.get()
        if not self.pixel_canvas.inside_screen(int(event.x), int(event.y)):
            self.start_point = None
            return
        end_point = self._event_logical_point(event)

        if tool in {"brush", "eraser"}:
            if self.current_stroke_points:
                item_id = self._new_id()
                color = WHITE if tool == "eraser" else self.current_color
                stroke = StrokeObject(
                    item_id=item_id,
                    name=self._make_name(item_id, "stroke"),
                    points=self.current_stroke_points[:],
                    color=color,
                    thickness=self.thickness_var.get(),
                    algorithm=self.line_algorithm_var.get(),
                    line_style="solid",
                )
                self.items.append(stroke)
                self.selected_item_id = stroke.item_id
                self.current_stroke_points.clear()
                self.refresh_scene()
                self.status_var.set("Stroke penghapus disimpan sebagai objek raster putih." if tool == "eraser" else "Brush stroke selesai.")
            self.start_point = None
            return

        if tool in {"select", "fill", "polygon"}:
            self.start_point = None
            return

        preview_kind, vertices = self._shape_vertices_for_tool(tool, self.start_point, end_point)
        self.pixel_canvas.clear_preview()
        if len(vertices) >= 2 and self.start_point != end_point:
            item_id = self._new_id()
            shape = ShapeObject(
                item_id=item_id,
                name=self._make_name(item_id, tool),
                kind=tool,
                vertices=list(vertices),
                color=self.current_color,
                thickness=self.thickness_var.get(),
                line_style=self.line_style_var.get(),
                algorithm=self.line_algorithm_var.get(),
            )
            self.items.append(shape)
            self.selected_item_id = shape.item_id
            self.refresh_scene()
            self.status_var.set(f"{TOOL_LABELS.get(tool, tool)} dibuat dan otomatis terpilih.")
        else:
            self.undo()
        self.start_point = None

    def _shape_vertices_for_tool(self, tool: str, start: Point, end: Point) -> tuple[str, List[Point]]:
        if tool == "line":
            return "line", [start, end]
        if tool == "circle":
            return "circle", [start, end]
        if tool == "rect":
            return "polygon", rectangle_vertices(start, end)
        if tool == "ellipse":
            return "ellipse", [start, end]
        if tool == "triangle_right":
            return "polygon", right_triangle_vertices(start, end)
        if tool == "kite":
            return "polygon", kite_vertices(start, end)
        if tool == "trapezoid":
            return "polygon", trapezoid_vertices(start, end)
        return "polygon", [start, end]

    def _draw_polygon_preview(self) -> None:
        if not self.polygon_vertices:
            return
        if len(self.polygon_vertices) == 1:
            self.pixel_canvas.draw_preview("line", [self.polygon_vertices[0], self.polygon_vertices[0]])
        else:
            self.pixel_canvas.draw_preview("polygon", self.polygon_vertices)

    def finish_polygon(self) -> None:
        if len(self.polygon_vertices) < 3:
            if self.polygon_vertices:
                self.status_var.set("Polygon minimal membutuhkan 3 titik.")
            return
        item_id = self._new_id()
        shape = ShapeObject(
            item_id=item_id,
            name=self._make_name(item_id, "polygon"),
            kind="polygon",
            vertices=self.polygon_vertices[:],
            color=self.current_color,
            thickness=self.thickness_var.get(),
            line_style=self.line_style_var.get(),
            algorithm=self.line_algorithm_var.get(),
        )
        self.items.append(shape)
        self.selected_item_id = shape.item_id
        self.polygon_vertices.clear()
        self.polygon_started_with_history = False
        self.cancel_preview()
        self.refresh_scene()
        self.status_var.set("Polygon selesai dan otomatis terpilih.")

    def cancel_preview(self) -> None:
        self.pixel_canvas.clear_preview()
        self.start_point = None
        if self.tool_var.get() != "polygon":
            self.polygon_vertices.clear()
            self.polygon_started_with_history = False

    # Transformasi
    def _float_value(self, var: tk.StringVar, default: float) -> float:
        try:
            return float(var.get().replace(",", "."))
        except ValueError:
            return default

    def _pivot(self, points: Sequence[Point]) -> tuple[float, float] | None:
        if self.pivot_mode_var.get() == "origin (0,0)":
            return (0.0, 0.0)
        return transformasi.centroid(points)

    def _selected_points_for_transform(self, item: SelectableItem) -> tuple[List[Point], bool]:
        """Return points dan flag apakah hasil harus dikonversi jadi polygon/stroke umum."""
        if isinstance(item, StrokeObject):
            return item.points[:], False
        if item.kind == "circle" and len(item.vertices) >= 2:
            return circle_control_points(item.vertices[0], item.vertices[1]), True
        if item.kind == "ellipse" and len(item.vertices) >= 2:
            return ellipse_control_points(item.vertices[0], item.vertices[1]), True
        return item.vertices[:], False

    def _apply_transformed_points(self, original: SelectableItem, points: List[Point], convert_to_polygon: bool) -> None:
        if not points:
            return

        if self.replace_object_var.get():
            if isinstance(original, StrokeObject):
                original.points = points
            else:
                if convert_to_polygon:
                    original.kind = "polygon"
                    original.name = self._make_name(original.item_id, "polygon")
                original.vertices = points
            self.selected_item_id = original.item_id
        else:
            item_id = self._new_id()
            if isinstance(original, StrokeObject):
                duplicated = StrokeObject(
                    item_id=item_id,
                    name=self._make_name(item_id, "stroke"),
                    points=points,
                    color=original.color,
                    thickness=original.thickness,
                    algorithm=original.algorithm,
                    line_style=original.line_style,
                )
            else:
                kind = "polygon" if convert_to_polygon else original.kind
                duplicated = ShapeObject(
                    item_id=item_id,
                    name=self._make_name(item_id, kind),
                    kind=kind,
                    vertices=points,
                    color=original.color,
                    thickness=original.thickness,
                    line_style=original.line_style,
                    algorithm=original.algorithm,
                )
            self.items.append(duplicated)
            self.selected_item_id = item_id

        self.refresh_scene()

    def _require_selected(self) -> SelectableItem | None:
        item = self.get_selected_item()
        if item is None:
            self.status_var.set("Pilih objek dulu dengan tool Select atau dropdown Object Layer.")
            return None
        return item

    def transform_translate(self) -> None:
        item = self._require_selected()
        if item is None:
            return
        self._push_history()
        tx = self._float_value(self.tx_var, 0.0)
        ty = self._float_value(self.ty_var, 0.0)

        # Translasi circle/elips tetap mempertahankan tipe aslinya karena cukup menggeser titik kontrolnya.
        if isinstance(item, ShapeObject) and item.kind in {"circle", "ellipse"}:
            points = transformasi.translate(item.vertices, tx, ty)
            self._apply_transformed_points(item, points, convert_to_polygon=False)
        else:
            points, convert = self._selected_points_for_transform(item)
            self._apply_transformed_points(item, transformasi.translate(points, tx, ty), convert_to_polygon=convert)
        self.status_var.set(f"Translasi objek terpilih: tx={tx}, ty={ty}. Objek lama {'diganti' if self.replace_object_var.get() else 'tetap sebagai salinan' }.")

    def transform_scale(self) -> None:
        item = self._require_selected()
        if item is None:
            return
        self._push_history()
        sx = self._float_value(self.sx_var, 1.0)
        sy = self._float_value(self.sy_var, 1.0)
        points, convert = self._selected_points_for_transform(item)
        new_points = transformasi.scale(points, sx, sy, self._pivot(points))
        self._apply_transformed_points(item, new_points, convert_to_polygon=convert)
        self.status_var.set(f"Skala diterapkan: sx={sx}, sy={sy}, pivot={self.pivot_mode_var.get()}.")

    def transform_rotate(self) -> None:
        item = self._require_selected()
        if item is None:
            return
        self._push_history()
        angle = self._float_value(self.angle_var, 0.0)
        points, convert = self._selected_points_for_transform(item)
        new_points = transformasi.rotate(points, angle, self._pivot(points))
        self._apply_transformed_points(item, new_points, convert_to_polygon=convert)
        self.status_var.set(f"Rotasi diterapkan: {angle}° dengan pivot={self.pivot_mode_var.get()}.")

    def transform_reflect(self, axis: str) -> None:
        item = self._require_selected()
        if item is None:
            return
        self._push_history()
        points, convert = self._selected_points_for_transform(item)
        new_points = transformasi.reflect_global(points, axis)
        self._apply_transformed_points(item, new_points, convert_to_polygon=convert)
        self.status_var.set(f"Refleksi global terhadap {axis}. Pusat canvas dianggap (0,0), jadi hasilnya terlihat terhadap sumbu tengah.")

    def transform_shear(self) -> None:
        item = self._require_selected()
        if item is None:
            return

        shx = self._float_value(self.shx_var, 0.0)
        shy = self._float_value(self.shy_var, 0.0)
        if shx == 0 and shy == 0:
            self.status_var.set("Nilai shear masih 0. Isi shx atau shy, contoh shx=0.35 atau shy=0.35.")
            return

        self._push_history()
        points, convert = self._selected_points_for_transform(item)

        # Shear lebih mudah terlihat jika titik kontrol lengkap. Circle/elips otomatis
        # dikonversi ke polygon kontrol oleh _selected_points_for_transform().
        pivot = self._pivot(points)
        new_points = transformasi.shear(points, shx, shy, pivot)
        self._apply_transformed_points(item, new_points, convert_to_polygon=convert)
        self.status_var.set(
            f"Shear berhasil: shx={shx}, shy={shy}, pivot={self.pivot_mode_var.get()}. "
            f"Objek lama {'diganti' if self.replace_object_var.get() else 'dipertahankan sebagai salinan'}."
        )

    def delete_selected_object(self) -> None:
        item = self.get_selected_item()
        if item is None:
            self.status_var.set("Tidak ada objek terpilih untuk dihapus.")
            return
        self._push_history()
        self.items = [x for x in self.items if x.item_id != item.item_id]
        self.selected_item_id = None
        self.refresh_scene()
        self.status_var.set(f"Objek {item.name} dihapus.")

    # Warna dan file
    def set_color(self, color: str) -> None:
        self.current_color = color.lower()
        if self.color_preview is not None:
            fg = "#111111" if self.current_color == WHITE else "#ffffff"
            self.color_preview.configure(bg=self.current_color, fg=fg)
        self.status_var.set(f"Warna aktif: {self.current_color}")

    def choose_color(self) -> None:
        color = colorchooser.askcolor(title="Pilih warna gambar", initialcolor=self.current_color)[1]
        if color:
            self.set_color(color)

    def choose_boundary_color(self) -> None:
        color = colorchooser.askcolor(title="Pilih warna batas Boundary Fill", initialcolor=self.boundary_color)[1]
        if color:
            self.boundary_color = color.lower()
            if self.boundary_preview is not None:
                fg = "#111111" if self.boundary_color == WHITE else "#ffffff"
                self.boundary_preview.configure(bg=self.boundary_color, fg=fg)
            self.status_var.set(f"Warna batas Boundary Fill: {self.boundary_color}")

    def save_image(self) -> None:
        file_path = filedialog.asksaveasfilename(
            title="Simpan gambar",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("PPM Image", "*.ppm"), ("All files", "*.*")],
        )
        if not file_path:
            return

        ext = os.path.splitext(file_path)[1].lower()
        try:
            if ext == ".ppm":
                self._save_ppm(file_path)
            else:
                self.pixel_canvas.image.write(file_path, format="png")
            self.status_var.set(f"Gambar disimpan: {file_path}")
        except Exception as exc:
            fallback = os.path.splitext(file_path)[0] + ".ppm"
            self._save_ppm(fallback)
            messagebox.showinfo(
                "Disimpan sebagai PPM",
                f"Tkinter di perangkat ini gagal menyimpan PNG. File disimpan sebagai:\n{fallback}\n\nDetail: {exc}",
            )

    def _save_ppm(self, file_path: str) -> None:
        with open(file_path, "wb") as file:
            file.write(f"P6\n{CANVAS_WIDTH} {CANVAS_HEIGHT}\n255\n".encode("ascii"))
            for row in self.pixel_canvas.pixels:
                for color in row:
                    c = color.lstrip("#")
                    file.write(bytes((int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16))))
