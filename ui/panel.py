from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable

from ui.constants import ACCENT, ACCENT_2, DARK, DANGER, MUTED, PANEL, PANEL_2, TEXT, WHITE


class PanelBuilder:
    def __init__(self, app: object) -> None:
        self.app = app

    def build_layout(self) -> tuple[tk.Frame, tk.Frame, tk.Frame]:
        root = self.app
        root.columnconfigure(1, weight=1)
        root.rowconfigure(1, weight=1)

        # title = tk.Frame(root, bg=DARK, height=56)
        # title.grid(row=0, column=0, columnspan=3, sticky="ew")
        # title.columnconfigure(1, weight=1)
        # tk.Label(title, text="Grafika Paint 2D", bg=DARK, fg=TEXT, font=("Segoe UI", 18, "bold")).grid(row=0, column=0, padx=18, pady=10, sticky="w")
        # tk.Label(
        #     title,
        #     text="Vector object + frame buffer manual | pusat canvas = koordinat (0,0)",
        #     bg=DARK,
        #     fg=MUTED,
        #     font=("Segoe UI", 10),
        # ).grid(row=0, column=1, sticky="w")

        left_shell = tk.Frame(root, bg=PANEL, width=210)
        left_shell.grid(row=1, column=0, sticky="ns")
        left_shell.grid_propagate(False)
        left = self._scrollable_panel(left_shell)

        center = tk.Frame(root, bg=DARK)
        center.grid(row=1, column=1, sticky="nsew", padx=10, pady=4)
        center.rowconfigure(1, weight=1)
        center.columnconfigure(0, weight=1)

        right_shell = tk.Frame(root, bg=PANEL, width=315)
        right_shell.grid(row=1, column=2, sticky="ns")
        right_shell.grid_propagate(False)
        right = self._scrollable_panel(right_shell)
        return left, center, right

    def _scrollable_panel(self, shell: tk.Frame) -> tk.Frame:
        """Membuat panel vertikal yang bisa di-scroll jika kontennya melebihi tinggi window."""
        shell.rowconfigure(0, weight=1)
        shell.columnconfigure(0, weight=1)

        canvas = tk.Canvas(shell, bg=PANEL, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(shell, orient="vertical", command=canvas.yview)
        content = tk.Frame(canvas, bg=PANEL)
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")

        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

        def update_scroll_region(_event: tk.Event | None = None) -> None:
            canvas.configure(scrollregion=canvas.bbox("all"))

        def fit_content_width(event: tk.Event) -> None:
            canvas.itemconfigure(window_id, width=event.width)

        def on_mousewheel(event: tk.Event) -> None:
            if event.delta:
                canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        def on_linux_scroll_up(_event: tk.Event) -> None:
            canvas.yview_scroll(-3, "units")

        def on_linux_scroll_down(_event: tk.Event) -> None:
            canvas.yview_scroll(3, "units")

        def bind_scroll(_event: tk.Event) -> None:
            canvas.bind_all("<MouseWheel>", on_mousewheel)
            canvas.bind_all("<Button-4>", on_linux_scroll_up)
            canvas.bind_all("<Button-5>", on_linux_scroll_down)

        def unbind_scroll(_event: tk.Event) -> None:
            canvas.unbind_all("<MouseWheel>")
            canvas.unbind_all("<Button-4>")
            canvas.unbind_all("<Button-5>")

        content.bind("<Configure>", update_scroll_region)
        canvas.bind("<Configure>", fit_content_width)
        content.bind("<Enter>", bind_scroll)
        content.bind("<Leave>", unbind_scroll)
        canvas.bind("<Enter>", bind_scroll)
        canvas.bind("<Leave>", unbind_scroll)
        return content

    def build_tool_panel(self, parent: tk.Frame) -> None:
        app = self.app
        self._section_label(parent, "TOOLS")
        tools = [
            ("select", "☝ Select"),
            ("brush", "✎ Brush"),
            ("eraser", "⌫ Penghapus"),
            ("line", "╱ Line"),
            ("circle", "○ Circle"),
            ("rect", "□ Rectangle"),
            ("ellipse", "⬭ Elips"),
            ("triangle_right", "◺ Segitiga Siku-siku"),
            ("kite", "◇ Layang-layang"),
            ("trapezoid", "▱ Trapesium"),
            ("polygon", "⬡ Polygon"),
            ("fill", "▣ Fill"),
        ]
        for value, label in tools:
            tk.Radiobutton(
                parent,
                text=label,
                value=value,
                variable=app.tool_var,
                indicatoron=False,
                selectcolor=ACCENT,
                bg=PANEL_2,
                fg=TEXT,
                activebackground=ACCENT,
                activeforeground="#06111f",
                font=("Segoe UI", 9, "bold"),
                relief="flat",
                command=app.cancel_preview,
            ).pack(fill="x", padx=14, pady=3, ipady=6)

        self._section_label(parent, "WARNA")
        color_grid = tk.Frame(parent, bg=PANEL)
        color_grid.pack(padx=14, anchor="w")
        palette = [
            "#000000", "#ffffff", "#ef4444", "#f97316",
            "#facc15", "#22c55e", "#06b6d4", "#2563eb",
            "#7c3aed", "#db2777", "#92400e", "#64748b",
        ]
        for index, color in enumerate(palette):
            tk.Button(color_grid, bg=color, width=3, height=1, relief="flat", command=lambda c=color: app.set_color(c)).grid(
                row=index // 4, column=index % 4, padx=3, pady=3
            )

        tk.Button(parent, text="Pilih warna...", bg=PANEL_2, fg=TEXT, activebackground=ACCENT, relief="flat", command=app.choose_color).pack(
            fill="x", padx=14, pady=(8, 4), ipady=5
        )
        app.color_preview = tk.Label(parent, text="Current", bg=app.current_color, fg=WHITE, font=("Segoe UI", 9, "bold"))
        app.color_preview.pack(fill="x", padx=14, pady=(4, 8), ipady=5)

        tk.Button(parent, text="Set warna batas fill", bg=PANEL_2, fg=TEXT, activebackground=ACCENT, relief="flat", command=app.choose_boundary_color).pack(
            fill="x", padx=14, pady=(2, 4), ipady=5
        )
        app.boundary_preview = tk.Label(parent, text="Boundary", bg=app.boundary_color, fg=WHITE, font=("Segoe UI", 9, "bold"))
        app.boundary_preview.pack(fill="x", padx=14, pady=(0, 8), ipady=5)

        self._section_label(parent, "AKSI")
        actions: list[tuple[str, Callable[[], None], str]] = [
            ("Undo  Ctrl+Z", app.undo, PANEL_2),
            ("Clear Canvas", app.clear_canvas, PANEL_2),
            ("Save PNG/PPM", app.save_image, PANEL_2),
        ]
        for label, command, bg in actions:
            tk.Button(parent, text=label, bg=bg, fg=TEXT, activebackground=ACCENT, relief="flat", command=command).pack(fill="x", padx=14, pady=3, ipady=6)

    def build_top_options(self, parent: tk.Frame) -> None:
        app = self.app
        top = tk.Frame(parent, bg=PANEL, height=104)
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        top.grid_propagate(False)

        self._top_section(top, "ALGORITMA GARIS", 0, app.line_algorithm_var, ["bresenham", "dda"])
        self._top_section(top, "ALGORITMA FILL", 1, app.fill_algorithm_var, ["flood", "boundary"])
        self._top_section(top, "TIPE GARIS", 2, app.line_style_var, ["solid", "dashed", "dotted", "dashdot"])

        width_box = tk.Frame(top, bg=PANEL)
        width_box.grid(row=0, column=3, padx=12, pady=8, sticky="nsw")
        tk.Label(width_box, text="TEBAL / ERASER", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Scale(
            width_box,
            from_=1,
            to=24,
            orient="horizontal",
            variable=app.thickness_var,
            bg=PANEL,
            fg=TEXT,
            highlightthickness=0,
            troughcolor=PANEL_2,
            length=155,
        ).pack(anchor="w")

        poly_box = tk.Frame(top, bg=PANEL)
        poly_box.grid(row=0, column=4, padx=12, pady=8, sticky="nsw")
        tk.Label(poly_box, text="POLYGON", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Button(poly_box, text="Finish Polygon (Enter)", bg=ACCENT, fg="#06111f", relief="flat", command=app.finish_polygon).pack(anchor="w", pady=4, ipady=3)

        coord_box = tk.Frame(top, bg=PANEL)
        coord_box.grid(row=0, column=5, padx=12, pady=8, sticky="nsw")
        tk.Label(coord_box, text="GARIS BANTU", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Checkbutton(
            coord_box,
            text="Tampilkan sumbu X/Y",
            variable=app.show_axes_var,
            bg=PANEL,
            fg=TEXT,
            selectcolor=PANEL_2,
            activebackground=PANEL,
            activeforeground=TEXT,
        ).pack(anchor="w", pady=(2, 0))
        tk.Checkbutton(
            coord_box,
            text="Tampilkan x,y cursor",
            variable=app.show_coordinates_var,
            bg=PANEL,
            fg=TEXT,
            selectcolor=PANEL_2,
            activebackground=PANEL,
            activeforeground=TEXT,
        ).pack(anchor="w", pady=(0, 2))

    def build_transform_panel(self, parent: tk.Frame) -> None:
        app = self.app
        self._section_label(parent, "OBJECT LAYER")
        tk.Label(
            parent,
            text="Pilih objek dengan tool Select atau dropdown. Transformasi default mengganti objek lama.",
            bg=PANEL,
            fg=MUTED,
            justify="left",
            wraplength=250,
            font=("Segoe UI", 9),
        ).pack(anchor="w", padx=14, pady=(0, 8))

        app.object_combo = ttk.Combobox(parent, textvariable=app.selected_object_label_var, values=[], width=25, state="readonly")
        app.object_combo.pack(fill="x", padx=14, pady=(0, 8), ipady=2)
        app.object_combo.bind("<<ComboboxSelected>>", app.on_object_combo_selected)

        tk.Checkbutton(
            parent,
            text="Ganti objek lama saat transform",
            variable=app.replace_object_var,
            bg=PANEL,
            fg=TEXT,
            selectcolor=PANEL_2,
            activebackground=PANEL,
            activeforeground=TEXT,
        ).pack(anchor="w", padx=14, pady=(0, 8))

        self._section_label(parent, "TRANSFORM")
        self._entry_row(parent, "tx", app.tx_var, "ty", app.ty_var)
        tk.Button(parent, text="Translasi Objek Terpilih", bg=PANEL_2, fg=TEXT, relief="flat", command=app.transform_translate).pack(fill="x", padx=14, pady=4, ipady=6)

        self._entry_row(parent, "sx", app.sx_var, "sy", app.sy_var)
        tk.Button(parent, text="Skala", bg=PANEL_2, fg=TEXT, relief="flat", command=app.transform_scale).pack(fill="x", padx=14, pady=4, ipady=6)

        self._single_entry(parent, "Sudut rotasi", app.angle_var)
        tk.Button(parent, text="Rotasi", bg=PANEL_2, fg=TEXT, relief="flat", command=app.transform_rotate).pack(fill="x", padx=14, pady=4, ipady=6)

        tk.Label(parent, text="Pivot Skala/Rotasi/Shear", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(8, 3))
        ttk.Combobox(parent, textvariable=app.pivot_mode_var, values=["pivot objek", "origin (0,0)"], width=20, state="readonly").pack(fill="x", padx=14, pady=(0, 6), ipady=2)

        tk.Label(parent, text="SHEAR / GESER MIRING", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(12, 3))
        tk.Label(
            parent,
            text="Isi shx atau shy. Contoh: shx=0.35 membuat objek condong horizontal.",
            bg=PANEL,
            fg=MUTED,
            justify="left",
            wraplength=250,
            font=("Segoe UI", 8),
        ).pack(anchor="w", padx=14, pady=(0, 3))
        self._entry_row(parent, "shx", app.shx_var, "shy", app.shy_var)
        tk.Button(parent, text="Terapkan Shear", bg=PANEL_2, fg=TEXT, relief="flat", command=app.transform_shear).pack(fill="x", padx=14, pady=4, ipady=6)

        tk.Label(parent, text="REFLEKSI GLOBAL CANVAS", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(12, 5))
        for label, axis in [
            ("Terhadap Sumbu X", "x"),
            ("Terhadap Sumbu Y", "y"),
            ("Terhadap Origin (0,0)", "origin"),
            ("Terhadap y = x", "y=x"),
            ("Terhadap y = -x", "y=-x"),
        ]:
            tk.Button(parent, text=label, bg=PANEL_2, fg=TEXT, relief="flat", command=lambda a=axis: app.transform_reflect(a)).pack(fill="x", padx=14, pady=2, ipady=5)

        tk.Button(parent, text="Hapus Objek Terpilih", bg=DANGER, fg="#1f0a12", relief="flat", command=app.delete_selected_object).pack(fill="x", padx=14, pady=(10, 4), ipady=6)

    def build_statusbar(self) -> None:
        app = self.app
        status = tk.Frame(app, bg=DARK, height=30)
        status.grid(row=2, column=0, columnspan=3, sticky="ew")
        tk.Label(status, textvariable=app.status_var, bg=DARK, fg=MUTED, anchor="w", font=("Segoe UI", 9)).pack(fill="x", padx=12, pady=5)

    def _section_label(self, parent: tk.Frame, text: str) -> None:
        tk.Label(parent, text=text, bg=PANEL, fg=MUTED, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=14, pady=(14, 7))

    def _top_section(self, parent: tk.Frame, label: str, column: int, variable: tk.StringVar, values: list[str]) -> None:
        box = tk.Frame(parent, bg=PANEL)
        box.grid(row=0, column=column, padx=12, pady=8, sticky="nsw")
        tk.Label(box, text=label, bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        ttk.Combobox(box, textvariable=variable, values=values, width=13, state="readonly").pack(anchor="w", pady=4)

    def _entry_row(self, parent: tk.Frame, label1: str, var1: tk.StringVar, label2: str, var2: tk.StringVar) -> None:
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=14, pady=(5, 2))
        for label, var in [(label1, var1), (label2, var2)]:
            cell = tk.Frame(row, bg=PANEL)
            cell.pack(side="left", fill="x", expand=True, padx=(0, 8))
            tk.Label(cell, text=label, bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
            tk.Entry(cell, textvariable=var, bg=PANEL_2, fg=TEXT, insertbackground=TEXT, relief="flat", width=8).pack(fill="x", ipady=4)

    def _single_entry(self, parent: tk.Frame, label: str, var: tk.StringVar) -> None:
        row = tk.Frame(parent, bg=PANEL)
        row.pack(fill="x", padx=14, pady=(6, 2))
        tk.Label(row, text=label, bg=PANEL, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
        tk.Entry(row, textvariable=var, bg=PANEL_2, fg=TEXT, insertbackground=TEXT, relief="flat").pack(fill="x", ipady=4)
