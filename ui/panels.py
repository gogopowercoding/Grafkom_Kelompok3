"""
Panels UI — Kanan layar [REWRITE v3]

Fix:
- PropertiesPanel : ketebalan garis (slider visual), tipe garis, shape selector satu pilihan
- TransformPanel  : shear X/Y berfungsi, semua transformasi seragam
- AnimationPanel  : kontrol animasi + demo
"""

import pygame
import math
from algorithms.transform import TransformMatrix
from algorithms.shapes import ShapeTemplates

# ── Palet warna UI ───────────────────────────────────────────
C_PANEL     = (22, 22, 32)
C_HDR       = (28, 28, 42)
C_ACCENT    = (99, 179, 237)
C_ACCENT2   = (154, 117, 234)
C_ACCENT3   = (104, 211, 145)
C_BORDER    = (45, 45, 60)
C_TEXT      = (215, 215, 230)
C_DIM       = (100, 100, 130)
C_BTN       = (38, 38, 55)
C_BTN_HOV   = (52, 52, 72)
C_BTN_ON    = (55, 95, 155)
C_DANGER    = (160, 50, 50)
C_SUCCESS   = (55, 140, 90)

PALETTE = [
    (20,  20,  20 ), (220, 50,  50 ), (50,  200, 80 ), (60,  130, 220),
    (220, 160, 30 ), (180, 60,  200), (40,  190, 200), (230, 100, 60 ),
    (255, 255, 255), (130, 130, 150), (255, 180, 180), (180, 255, 180),
    (180, 210, 255), (255, 240, 170), (220, 180, 255), (160, 240, 255),
]

SHAPES = [
    ('triangle_equilateral', 'Segitiga Sama Sisi'),
    ('triangle_right',       'Segitiga Siku-siku'),
    ('triangle_isoceles',    'Segitiga Sama Kaki'),
    ('square',               'Persegi'),
    ('rectangle',            'Persegi Panjang'),
    ('diamond',              'Belah Ketupat'),
    ('kite',                 'Layang-layang'),
    ('parallelogram',        'Jajar Genjang'),
    ('trapezoid',            'Trapesium'),
    ('pentagon',             'Pentagon'),
    ('hexagon',              'Heksagon'),
    ('star',                 'Bintang'),
]

LINE_TYPES = [
    ('solid',  '─── Solid'),
    ('dashed', '╌╌╌ Dashed'),
    ('dotted', '··· Dotted'),
]

ALGOS = [
    ('bresenham', 'Bresenham'),
    ('dda',       'DDA'),
]

# ── Font cache ───────────────────────────────────────────────
_FC: dict = {}
def _font(size=12, bold=False):
    key = (size, bold)
    if key not in _FC:
        try:
            _FC[key] = pygame.font.SysFont('segoeui', size, bold=bold)
        except:
            _FC[key] = pygame.font.Font(None, size+4)
    return _FC[key]


# ── Widget helpers ───────────────────────────────────────────
def _hdr(surf, title, y, w, color=C_ACCENT):
    pygame.draw.rect(surf, C_HDR, (0, y, w, 26))
    pygame.draw.line(surf, color, (0, y+25), (w, y+25), 1)
    lbl = _font(12, True).render(title, True, color)
    surf.blit(lbl, (8, y+5))
    return y + 28

def _lbl(surf, text, x, y, color=C_DIM):
    s = _font(11).render(text, True, color)
    surf.blit(s, (x, y))

def _btn(surf, text, rect, hov, active=False, color=None):
    bg = (color or C_BTN_ON) if active else (C_BTN_HOV if hov else C_BTN)
    pygame.draw.rect(surf, bg, rect, border_radius=5)
    pygame.draw.rect(surf, C_BORDER, rect, 1, border_radius=5)
    lbl = _font(11).render(text, True, C_TEXT)
    surf.blit(lbl, (rect.centerx - lbl.get_width()//2,
                    rect.centery - lbl.get_height()//2))

def _in_rect(rect, mx, my):
    return rect.collidepoint(mx, my)


# ════════════════════════════════════════════════════════════
# PROPERTIES PANEL
# ════════════════════════════════════════════════════════════
class PropertiesPanel:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self._surf = pygame.Surface((w, h))
        self._mx = self._my = 0
        # Rects interaktif (surface-local)
        self._stroke_rects: list[pygame.Rect] = []
        self._fill_rects:   list[pygame.Rect] = []
        self._lt_rects:     list[pygame.Rect] = []
        self._algo_rects:   list[pygame.Rect] = []
        self._shape_rects:  list[pygame.Rect] = []
        self._thick_rects:  list[pygame.Rect] = []
        self._fill_btn:     pygame.Rect | None = None
        self._clear_btn:    pygame.Rect | None = None

    def handle_event(self, event, canvas, toolbar):
        if event.type == pygame.MOUSEMOTION:
            self._mx, self._my = event.pos

        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        mx, my = event.pos
        lx = mx - self.rect.x
        ly = my - self.rect.y

        for i, r in enumerate(self._stroke_rects):
            if r.collidepoint(lx, ly):
                canvas.color = PALETTE[i]

        for i, r in enumerate(self._fill_rects):
            if r.collidepoint(lx, ly):
                canvas.fill_color = PALETTE[i]

        for i, r in enumerate(self._lt_rects):
            if r.collidepoint(lx, ly):
                lt = LINE_TYPES[i][0]
                canvas.line_type = lt

        for i, r in enumerate(self._algo_rects):
            if r.collidepoint(lx, ly):
                canvas.line_algo = ALGOS[i][0]

        for i, r in enumerate(self._shape_rects):
            if r.collidepoint(lx, ly):
                canvas.shape_mode = SHAPES[i][0]
                # Pastikan tool shape aktif
                toolbar.active_tool = 'shape'
                canvas.tool = 'shape'

        for i, r in enumerate(self._thick_rects):
            if r.collidepoint(lx, ly):
                canvas.thickness = i + 1

        if self._fill_btn and self._fill_btn.collidepoint(lx, ly):
            canvas.fill_selected()

        if self._clear_btn and self._clear_btn.collidepoint(lx, ly):
            canvas.clear()

    def draw(self, screen, canvas, toolbar):
        surf = self._surf
        surf.fill(C_PANEL)
        w  = self.rect.width
        mx = self._mx - self.rect.x
        my = self._my - self.rect.y
        y  = 0

        y = _hdr(surf, "  PROPERTI", y, w)
        y += 4

        # ── Warna Garis ─────────────────────────────────────
        _lbl(surf, "Warna Garis:", 8, y)
        y += 15
        self._stroke_rects = []
        cols = 8
        sw = (w - 16) // cols
        for i, col in enumerate(PALETTE):
            r = pygame.Rect(8+(i%cols)*sw, y+(i//cols)*(sw+2), sw-2, sw-2)
            self._stroke_rects.append(r)
            pygame.draw.rect(surf, col, r, border_radius=3)
            if col == canvas.color:
                pygame.draw.rect(surf, (255,255,255), r, 2, border_radius=3)
        rows = (len(PALETTE) + cols - 1) // cols
        y += rows*(sw+2) + 3
        # Pratinjau
        pygame.draw.rect(surf, canvas.color, (8, y, 28, 14), border_radius=3)
        _lbl(surf, f"RGB{canvas.color}", 42, y+1)
        y += 18

        # ── Warna Isi ────────────────────────────────────────
        _lbl(surf, "Warna Isi:", 8, y)
        y += 15
        self._fill_rects = []
        for i, col in enumerate(PALETTE):
            r = pygame.Rect(8+(i%cols)*sw, y+(i//cols)*(sw+2), sw-2, sw-2)
            self._fill_rects.append(r)
            pygame.draw.rect(surf, col, r, border_radius=3)
            if col == canvas.fill_color:
                pygame.draw.rect(surf, (255,220,50), r, 2, border_radius=3)
        y += rows*(sw+2) + 3
        pygame.draw.rect(surf, canvas.fill_color, (8, y, 28, 14), border_radius=3)
        _lbl(surf, f"RGB{canvas.fill_color}", 42, y+1)
        y += 18

        # ── Ketebalan Garis ──────────────────────────────────
        _lbl(surf, "Ketebalan:", 8, y)
        y += 15
        self._thick_rects = []
        thicknesses = [1, 2, 3, 4, 5]
        tw = (w - 16) // len(thicknesses)
        for i, t in enumerate(thicknesses):
            r = pygame.Rect(8 + i*tw, y, tw-3, 24)
            self._thick_rects.append(r)
            active = canvas.thickness == t
            bg = C_BTN_ON if active else (C_BTN_HOV if r.collidepoint(mx,my) else C_BTN)
            pygame.draw.rect(surf, bg, r, border_radius=4)
            pygame.draw.rect(surf, C_BORDER, r, 1, border_radius=4)
            # Gambar garis contoh di dalam tombol
            line_y = r.centery
            pygame.draw.line(surf, canvas.color,
                             (r.x+4, line_y), (r.right-4, line_y),
                             max(1, t))
            # Label angka kecil di pojok kanan bawah
            s = _font(9).render(str(t), True, C_TEXT)
            surf.blit(s, (r.right - s.get_width() - 2, r.bottom - s.get_height() - 1))
        y += 28

        # ── Tipe Garis ───────────────────────────────────────
        _lbl(surf, "Tipe Garis:", 8, y)
        y += 15
        self._lt_rects = []
        ltw = (w - 16) // len(LINE_TYPES)
        for i, (lt, label) in enumerate(LINE_TYPES):
            r = pygame.Rect(8+i*ltw, y, ltw-3, 22)
            self._lt_rects.append(r)
            active = canvas.line_type == lt
            _btn(surf, label, r, r.collidepoint(mx,my), active)
        y += 26

        # ── Algoritma Garis ──────────────────────────────────
        _lbl(surf, "Algoritma:", 8, y)
        y += 15
        self._algo_rects = []
        aw = (w - 16) // len(ALGOS)
        for i, (algo, label) in enumerate(ALGOS):
            r = pygame.Rect(8+i*aw, y, aw-3, 22)
            self._algo_rects.append(r)
            active = canvas.line_algo == algo
            _btn(surf, label, r, r.collidepoint(mx,my), active)
        y += 26

        # ── Bangun Datar ─────────────────────────────────────
        _lbl(surf, "Bangun Datar (pilih satu):", 8, y)
        y += 15
        self._shape_rects = []
        sh = 20
        for i, (sid, sname) in enumerate(SHAPES):
            r = pygame.Rect(8, y+i*(sh+2), w-16, sh)
            self._shape_rects.append(r)
            active = (canvas.shape_mode == sid)
            bg = C_BTN_ON if active else (C_BTN_HOV if r.collidepoint(mx,my) else C_BTN)
            pygame.draw.rect(surf, bg, r, border_radius=4)
            if active:
                pygame.draw.rect(surf, C_ACCENT, r, 1, border_radius=4)
            lbl = _font(11).render(sname, True, C_TEXT)
            surf.blit(lbl, (r.x+8, r.centery-lbl.get_height()//2))
        y += len(SHAPES)*(sh+2) + 4

        # ── Tombol Aksi ──────────────────────────────────────
        bw2 = (w - 20) // 2
        self._fill_btn  = pygame.Rect(8, y, bw2, 26)
        self._clear_btn = pygame.Rect(12+bw2, y, bw2, 26)
        _btn(surf, "Isi Objek", self._fill_btn,
             self._fill_btn.collidepoint(mx,my), color=C_SUCCESS)
        _btn(surf, "Hapus Semua", self._clear_btn,
             self._clear_btn.collidepoint(mx,my), color=C_DANGER)

        screen.blit(surf, self.rect.topleft)


# ════════════════════════════════════════════════════════════
# TRANSFORM PANEL
# ════════════════════════════════════════════════════════════
class TransformPanel:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self._surf = pygame.Surface((w, h))
        self._mx = self._my = 0
        self._btns: dict[str, pygame.Rect] = {}

        # Parameter transformasi
        self.tx    = 20
        self.ty    = 20
        self.angle = 30.0
        self.sx    = 1.3
        self.sy    = 1.3
        self.shx   = 0.3
        self.shy   = 0.3

    def handle_event(self, event, canvas):
        if event.type == pygame.MOUSEMOTION:
            self._mx, self._my = event.pos
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        mx, my = event.pos
        lx = mx - self.rect.x
        ly = my - self.rect.y
        for name, r in self._btns.items():
            if r.collidepoint(lx, ly):
                self._apply(name, canvas)

    def _apply(self, name, canvas):
        obj = canvas.selected_obj
        if obj is None:
            return
        cx, cy = obj.center

        def about_center(m):
            """T(-c) · M · T(c) — transformasi terhadap pusat objek"""
            t1 = TransformMatrix.translation(-cx, -cy)
            t2 = TransformMatrix.translation(cx, cy)
            return t1.then(m).then(t2)

        actions = {
            'tran+': lambda: TransformMatrix.translation(self.tx, self.ty),
            'tran-': lambda: TransformMatrix.translation(-self.tx, -self.ty),
            'rot+':  lambda: TransformMatrix.rotation(self.angle, cx, cy),
            'rot-':  lambda: TransformMatrix.rotation(-self.angle, cx, cy),
            'sc+':   lambda: TransformMatrix.scaling(self.sx, self.sy, cx, cy),
            'sc-':   lambda: TransformMatrix.scaling(1/self.sx, 1/self.sy, cx, cy),
            # Refleksi — selalu terhadap pusat objek
            'rfx':   lambda: about_center(TransformMatrix.reflection_x()),
            'rfy':   lambda: about_center(TransformMatrix.reflection_y()),
            'rfo':   lambda: about_center(TransformMatrix.reflection_origin()),
            'rfyx':  lambda: about_center(TransformMatrix.reflection_yx()),
            # Shear — terhadap pusat objek
            'shx':   lambda: about_center(TransformMatrix.shear_x(self.shx)),
            'shy':   lambda: about_center(TransformMatrix.shear_y(self.shy)),
            # Shear balik
            'shx-':  lambda: about_center(TransformMatrix.shear_x(-self.shx)),
            'shy-':  lambda: about_center(TransformMatrix.shear_y(-self.shy)),
        }
        fn = actions.get(name)
        if fn:
            canvas.apply_transform_to_selected(fn())

    def draw(self, screen, canvas):
        surf = self._surf
        surf.fill(C_PANEL)
        w  = self.rect.width
        mx = self._mx - self.rect.x
        my = self._my - self.rect.y
        y  = 0
        self._btns = {}

        has_sel = canvas.selected_obj is not None

        y = _hdr(surf, "  TRANSFORMASI", y, w, C_ACCENT2)
        y += 4

        BH = 22
        BW = (w - 20) // 2 - 1

        def mkbtn(name, label, bx, by, bw=BW, col=None):
            r = pygame.Rect(bx, by, bw, BH)
            self._btns[name] = r
            active_col = col or C_BTN_ON
            bg = active_col if has_sel else C_BTN
            if r.collidepoint(mx, my) and has_sel:
                bg = _lighten(active_col, 30)
            pygame.draw.rect(surf, bg, r, border_radius=4)
            pygame.draw.rect(surf, C_BORDER, r, 1, border_radius=4)
            lbl = _font(10).render(label, True, C_TEXT)
            surf.blit(lbl, (r.centerx-lbl.get_width()//2,
                            r.centery-lbl.get_height()//2))

        # ── Translasi ──────────────────────────────────────
        _lbl(surf, f"Translasi Δ=({self.tx},{self.ty})px", 8, y)
        y += 14
        mkbtn('tran+', f'→ +({self.tx},{self.ty})', 8, y)
        mkbtn('tran-', f'← -({self.tx},{self.ty})', w//2+2, y)
        y += BH + 5

        # ── Rotasi ─────────────────────────────────────────
        _lbl(surf, f"Rotasi θ={self.angle}°", 8, y)
        y += 14
        mkbtn('rot+', f'↻ +{self.angle}°', 8, y)
        mkbtn('rot-', f'↺ -{self.angle}°', w//2+2, y)
        y += BH + 5

        # ── Skala ──────────────────────────────────────────
        _lbl(surf, f"Skala sx={self.sx} sy={self.sy}", 8, y)
        y += 14
        mkbtn('sc+', f'⊕ ×{self.sx}', 8, y, col=(70, 130, 80))
        mkbtn('sc-', f'⊖ ÷{self.sx}', w//2+2, y, col=(130, 70, 70))
        y += BH + 8

        pygame.draw.line(surf, C_BORDER, (8, y), (w-8, y))
        y += 8

        # ── Refleksi ───────────────────────────────────────
        _lbl(surf, "Refleksi (terhadap pusat objek):", 8, y, C_TEXT)
        y += 15
        BW4 = (w - 20) // 2
        ref_items = [
            ('rfx',  'Sumbu X',    8,          y),
            ('rfy',  'Sumbu Y',    10+BW4,     y),
            ('rfo',  'Titik (0,0)',8,           y+BH+3),
            ('rfyx', 'y = x',      10+BW4,     y+BH+3),
        ]
        for name, label, bx, by in ref_items:
            r = pygame.Rect(bx, by, BW4, BH)
            self._btns[name] = r
            bg = (100, 70, 180) if has_sel else C_BTN
            if r.collidepoint(mx, my) and has_sel: bg = (120, 90, 200)
            pygame.draw.rect(surf, bg, r, border_radius=4)
            pygame.draw.rect(surf, C_BORDER, r, 1, border_radius=4)
            lbl = _font(10).render(label, True, C_TEXT)
            surf.blit(lbl, (r.centerx-lbl.get_width()//2,
                            r.centery-lbl.get_height()//2))
        y += (BH+3)*2 + 8

        # ── Shear ──────────────────────────────────────────
        pygame.draw.line(surf, C_BORDER, (8, y), (w-8, y))
        y += 8
        _lbl(surf, f"Shear  shx={self.shx}  shy={self.shy}", 8, y, C_TEXT)
        y += 15
        BW4s = (w - 24) // 4
        shear_items = [
            ('shx',  f'+shx\n{self.shx}',  8,            y, (50,130,110)),
            ('shx-', f'-shx\n{self.shx}',  10+BW4s,      y, (50,100,90)),
            ('shy',  f'+shy\n{self.shy}',  12+BW4s*2,    y, (100,80,150)),
            ('shy-', f'-shy\n{self.shy}',  14+BW4s*3,    y, (80,60,130)),
        ]
        for name, label, bx, by, col in shear_items:
            r = pygame.Rect(bx, by, BW4s, BH+4)
            self._btns[name] = r
            bg = col if has_sel else C_BTN
            if r.collidepoint(mx, my) and has_sel: bg = _lighten(col, 25)
            pygame.draw.rect(surf, bg, r, border_radius=4)
            pygame.draw.rect(surf, C_BORDER, r, 1, border_radius=4)
            first_line = label.split('\n')[0]
            lbl = _font(10).render(first_line, True, C_TEXT)
            surf.blit(lbl, (r.centerx-lbl.get_width()//2,
                            r.centery-lbl.get_height()//2))
        y += BH + 10

        # ── Status ─────────────────────────────────────────
        if not has_sel:
            msg = _font(11).render("[ Pilih objek dengan tool Select ]",
                                   True, C_DIM)
            surf.blit(msg, (w//2-msg.get_width()//2, y))
        else:
            obj = canvas.selected_obj
            cx, cy = [int(v) for v in obj.center]
            info = f"#{obj.id} {obj.kind}  pusat=({cx},{cy})"
            lbl = _font(11).render(info, True, C_ACCENT3)
            surf.blit(lbl, (8, y))

        screen.blit(surf, self.rect.topleft)


# ════════════════════════════════════════════════════════════
# ANIMATION PANEL
# ════════════════════════════════════════════════════════════
class AnimationPanel:
    def __init__(self, x, y, w, h):
        self.rect  = pygame.Rect(x, y, w, h)
        self._surf = pygame.Surface((w, h))
        self._mx = self._my = 0
        self._btns: dict[str, pygame.Rect] = {}

    def handle_event(self, event, canvas):
        if event.type == pygame.MOUSEMOTION:
            self._mx, self._my = event.pos
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return
        mx, my = event.pos
        lx = mx - self.rect.x
        ly = my - self.rect.y
        for name, r in self._btns.items():
            if r.collidepoint(lx, ly):
                self._on_btn(name, canvas)

    def _on_btn(self, name, canvas):
        if name == 'stop':
            canvas.anim_running = False
            canvas.anim_type    = None
        elif name in ('rotate', 'scale', 'translate'):
            if canvas.selected_obj is None and canvas.objects:
                canvas.selected_obj = canvas.objects[-1]
            if canvas.selected_obj:
                canvas.anim_running = True
                canvas.anim_type    = name
                canvas.anim_dir     = 1
                canvas.anim_tx      = 0.0
                canvas._anim_s      = 1.0
        elif name == 'demo':
            self._demo(canvas)

    def _demo(self, canvas):
        from ui.canvas import DrawObject
        canvas.clear()
        w, h = canvas.rect.width, canvas.rect.height
        cx, cy = w//2, h//2

        # Segitiga
        verts1 = [(float(x), float(y)) for x,y in
                  ShapeTemplates.triangle_equilateral(cx-160, cy, 90)]
        o1 = DrawObject('poly', verts1, color=(220,80,80), thickness=2)
        canvas.objects.append(o1)

        # Persegi
        verts2 = [(float(x), float(y)) for x,y in
                  ShapeTemplates.square(cx, cy, 90)]
        o2 = DrawObject('poly', verts2, color=(80,160,220), thickness=2)
        canvas.objects.append(o2)

        # Lingkaran
        o3 = DrawObject('circle', [(float(cx+160), float(cy)),
                                    (float(cx+200), float(cy))],
                        color=(80,200,120), thickness=2)
        canvas.objects.append(o3)

        # Elips
        o4 = DrawObject('ellipse', [(float(cx), float(cy+130)),
                                     (float(cx+70), float(cy+130)),
                                     (float(cx), float(cy+155))],
                        color=(200,140,30), thickness=2)
        canvas.objects.append(o4)

        canvas.selected_obj = o2
        canvas._dirty = True

    def update(self, dt, canvas):
        pass  # update dilakukan di canvas.update()

    def draw(self, screen, canvas):
        surf = self._surf
        surf.fill(C_PANEL)
        w  = self.rect.width
        mx = self._mx - self.rect.x
        my = self._my - self.rect.y
        y  = 0
        self._btns = {}

        y = _hdr(surf, "  ANIMASI", y, w, C_ACCENT3)
        y += 6

        BW3 = (w - 20) // 3
        BH  = 28

        def abtn(name, label, bx, by, bw=BW3, col=None):
            r = pygame.Rect(bx, by, bw-2, BH)
            self._btns[name] = r
            active = canvas.anim_running and canvas.anim_type == name
            bg = (col or C_BTN_ON) if active else (C_BTN_HOV if r.collidepoint(mx,my) else C_BTN)
            pygame.draw.rect(surf, bg, r, border_radius=5)
            pygame.draw.rect(surf, C_BORDER, r, 1, border_radius=5)
            lbl = _font(11, bold=True).render(label, True, C_TEXT)
            surf.blit(lbl, (r.centerx-lbl.get_width()//2,
                            r.centery-lbl.get_height()//2))

        abtn('rotate',    '↻ Rotasi',    8,          y, col=(154,117,234))
        abtn('scale',     '⊕ Skala',     8+BW3,      y, col=(99,179,237))
        abtn('translate', '→ Gerak',     8+BW3*2,    y, col=C_ACCENT3)
        y += BH + 5

        bw2 = (w - 20) // 2
        abtn('stop', '■ Stop',  8,        y, bw=bw2+2, col=C_DANGER)
        abtn('demo', '★ Demo',  12+bw2,   y, bw=bw2,   col=(180,130,30))
        y += BH + 8

        # Status
        st_txt  = "▶ Berjalan" if canvas.anim_running else "■ Berhenti"
        st_col  = C_ACCENT3 if canvas.anim_running else C_DIM
        at_txt  = canvas.anim_type or "-"
        surf.blit(_font(11).render(f"Status: {st_txt}", True, st_col), (8, y))
        surf.blit(_font(11).render(f"Mode: {at_txt}", True, C_DIM), (8, y+15))
        y += 34

        # Info objek terpilih
        if canvas.selected_obj:
            obj = canvas.selected_obj
            cx, cy = [int(v) for v in obj.center]
            lines = [f"Objek #{obj.id}  [{obj.kind}]",
                     f"Pusat: ({cx}, {cy})"]
            if obj.kind == 'circle':
                _, _, r = obj.circle_params()
                lines.append(f"R = {int(r)}")
            elif obj.kind == 'ellipse':
                _, _, rx, ry, ang = obj.ellipse_params()
                lines.append(f"Rx={int(rx)}  Ry={int(ry)}")
            elif obj.kind in ('poly','line'):
                lines.append(f"Vertices: {len(obj.vertices)}")
            pygame.draw.rect(surf, (30,30,48),
                             (8, y, w-16, len(lines)*16+8), border_radius=5)
            for i, ln in enumerate(lines):
                surf.blit(_font(11).render(ln, True, C_TEXT), (14, y+4+i*16))
            y += len(lines)*16 + 12
        else:
            surf.blit(_font(11).render("[ Tidak ada objek terpilih ]",
                                       True, C_DIM), (8, y))
            y += 20

        # Shortcut
        pygame.draw.line(surf, C_BORDER, (8, self.rect.height-40),
                         (w-8, self.rect.height-40))
        shorts = ["G:Grid  Ctrl+Z:Undo  Del:Hapus",
                  "S/L/C/E/H/F/P : ganti tool"]
        for i, s in enumerate(shorts):
            surf.blit(_font(10).render(s, True, C_DIM),
                      (8, self.rect.height-36+i*16))

        screen.blit(surf, self.rect.topleft)


# ── Util ─────────────────────────────────────────────────────
def _lighten(color, amount):
    return tuple(min(255, c + amount) for c in color)