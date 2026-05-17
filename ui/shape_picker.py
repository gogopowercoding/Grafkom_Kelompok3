"""
ShapePicker — Popup grid pilihan bangun datar
Muncul saat tool 'shape' aktif, mirip shape picker di Microsoft Word
"""

import pygame
import math

# ── Warna (selaras dengan toolbar) ──────────────────────────────────────────
C_BG        = (26, 26, 36)
C_PANEL     = (32, 32, 46)
C_ACTIVE    = (99, 179, 237)
C_HOVER     = (50, 55, 75)
C_BORDER    = (45, 45, 60)
C_ICON      = (200, 200, 215)
C_ICON_ACT  = (255, 255, 255)
C_TOOLTIP   = (15, 15, 25)
C_TIP_FG    = (210, 210, 230)
C_HEADER    = (140, 140, 160)

# ── Definisi semua shape ─────────────────────────────────────────────────────
# Format: (shape_id, label, kategori)
SHAPES = [
    # Garis
    ('line_straight',     'Garis Lurus',        'Garis'),
    ('line_curve',        'Garis Lengkung',      'Garis'),
    # Bangun Dasar
    ('rect',              'Persegi Panjang',     'Dasar'),
    ('rect_rounded',      'Persegi Rounded',     'Dasar'),
    ('square',            'Persegi',             'Dasar'),
    ('parallelogram',     'Jajaran Genjang',     'Dasar'),
    ('trapezoid',         'Trapesium',           'Dasar'),
    ('diamond',           'Belah Ketupat',       'Dasar'),
    # Segitiga
    ('triangle_eq',       'Segitiga Sama Sisi',  'Segitiga'),
    ('triangle_right',    'Segitiga Siku-siku',  'Segitiga'),
    ('triangle_iso',      'Segitiga Sama Kaki',  'Segitiga'),
    # Poligon
    ('pentagon',          'Pentagon',            'Poligon'),
    ('hexagon',           'Heksagon',            'Poligon'),
    ('octagon',           'Oktagon',             'Poligon'),
    ('star5',             'Bintang 5',           'Poligon'),
    ('star6',             'Bintang 6',           'Poligon'),
    # Panah
    ('arrow_right',       'Panah Kanan',         'Panah'),
    ('arrow_left',        'Panah Kiri',          'Panah'),
    ('arrow_up',          'Panah Atas',          'Panah'),
    ('arrow_down',        'Panah Bawah',         'Panah'),
    ('arrow_double',      'Panah Ganda',         'Panah'),
    ('chevron_right',     'Chevron',             'Panah'),
]

CELL  = 36   # ukuran setiap sel grid
PAD   = 6    # padding dalam sel
COLS  = 6    # jumlah kolom


# ── Helper: gambar ikon setiap shape ────────────────────────────────────────
def _poly(pts):
    return pts

def _regular_polygon(cx, cy, r, n, offset=0):
    pts = []
    for i in range(n):
        a = math.radians(offset + i * 360 / n)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts

def _star(cx, cy, R, r, n):
    pts = []
    for i in range(n * 2):
        angle = math.radians(-90 + i * 180 / n)
        rad   = R if i % 2 == 0 else r
        pts.append((cx + rad * math.cos(angle), cy + rad * math.sin(angle)))
    return pts


def draw_shape_icon(surf, shape_id, cx, cy, color, size=12):
    """Gambar ikon shape di posisi (cx, cy) dengan ukuran ~size."""
    s = size
    t = 2      # ketebalan garis

    if shape_id == 'line_straight':
        pygame.draw.line(surf, color, (cx - s, cy + s//2), (cx + s, cy - s//2), t)
        pygame.draw.circle(surf, color, (cx - s, cy + s//2), 2)
        pygame.draw.circle(surf, color, (cx + s, cy - s//2), 2)

    elif shape_id == 'line_curve':
        pts = [(cx - s, cy + s//2), (cx - s//3, cy - s//2),
               (cx + s//3, cy + s//2), (cx + s, cy - s//2)]
        pygame.draw.lines(surf, color, False, pts, t)

    elif shape_id == 'rect':
        pygame.draw.rect(surf, color, (cx - s, cy - s*2//3, s*2, s*4//3), t)

    elif shape_id == 'rect_rounded':
        pygame.draw.rect(surf, color, (cx - s, cy - s*2//3, s*2, s*4//3), t, border_radius=4)

    elif shape_id == 'square':
        pygame.draw.rect(surf, color, (cx - s, cy - s, s*2, s*2), t)

    elif shape_id == 'parallelogram':
        sh = s // 3
        pts = [(cx - s + sh, cy - s*2//3), (cx + s + sh, cy - s*2//3),
               (cx + s - sh, cy + s*2//3), (cx - s - sh, cy + s*2//3)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'trapezoid':
        pts = [(cx - s*2//3, cy - s*2//3), (cx + s*2//3, cy - s*2//3),
               (cx + s, cy + s*2//3),       (cx - s, cy + s*2//3)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'diamond':
        pts = [(cx, cy - s), (cx + s, cy), (cx, cy + s), (cx - s, cy)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'triangle_eq':
        pts = _regular_polygon(cx, cy, s, 3, -90)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'triangle_right':
        pts = [(cx - s, cy + s), (cx + s, cy + s), (cx - s, cy - s)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'triangle_iso':
        pts = [(cx, cy - s), (cx + s, cy + s), (cx - s, cy + s)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'pentagon':
        pts = _regular_polygon(cx, cy, s, 5, -90)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'hexagon':
        pts = _regular_polygon(cx, cy, s, 6, 0)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'octagon':
        pts = _regular_polygon(cx, cy, s, 8, 22.5)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'star5':
        pts = _star(cx, cy, s, s * 0.45, 5)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'star6':
        pts = _star(cx, cy, s, s * 0.5, 6)
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'arrow_right':
        sw = s * 0.4
        pts = [(cx - s, cy - sw), (cx, cy - sw), (cx, cy - s),
               (cx + s, cy),      (cx, cy + s),  (cx, cy + sw), (cx - s, cy + sw)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'arrow_left':
        sw = s * 0.4
        pts = [(cx + s, cy - sw), (cx, cy - sw), (cx, cy - s),
               (cx - s, cy),      (cx, cy + s),  (cx, cy + sw), (cx + s, cy + sw)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'arrow_up':
        sw = s * 0.4
        pts = [(cx - sw, cy + s), (cx - sw, cy), (cx - s, cy),
               (cx, cy - s),      (cx + s, cy),  (cx + sw, cy), (cx + sw, cy + s)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'arrow_down':
        sw = s * 0.4
        pts = [(cx - sw, cy - s), (cx - sw, cy), (cx - s, cy),
               (cx, cy + s),      (cx + s, cy),  (cx + sw, cy), (cx + sw, cy - s)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'arrow_double':
        sw = s * 0.35
        pts = [(cx - s, cy),       (cx - s//2, cy - s),
               (cx - s//2, cy - sw),(cx + s//2, cy - sw),
               (cx + s//2, cy - s), (cx + s, cy),
               (cx + s//2, cy + s), (cx + s//2, cy + sw),
               (cx - s//2, cy + sw),(cx - s//2, cy + s)]
        pygame.draw.polygon(surf, color, pts, t)

    elif shape_id == 'chevron_right':
        pts = [(cx - s, cy - s), (cx, cy - s), (cx + s, cy),
               (cx, cy + s),     (cx - s, cy + s), (cx, cy)]
        pygame.draw.polygon(surf, color, pts, t)


# ── Kelas utama ShapePicker ──────────────────────────────────────────────────
class ShapePicker:
    """
    Popup grid shape. Panggil draw() dan handle_event() setiap frame
    saat tool aktif adalah 'shape'.
    """

    def __init__(self, toolbar_rect):
        """
        toolbar_rect: pygame.Rect toolbar induk (untuk posisi popup)
        """
        self.toolbar_rect = toolbar_rect
        self._build_layout()

        self.active_shape  = 'triangle_eq'   # shape terpilih saat ini
        self.hovered_shape = None
        self.visible       = False
        self._font_tip     = None
        self._font_hdr     = None
        self._font_sm      = None

    def _build_layout(self):
        """Hitung posisi setiap sel shape dalam grid."""
        # Kumpulkan kategori unik (urut)
        seen = []
        for _, _, cat in SHAPES:
            if cat not in seen:
                seen.append(cat)
        self.categories = seen

        # Bangun list sel: {'shape_id', 'label', 'cat', 'rect'}
        self.cells = []
        rows_per_cat = {}
        for cat in self.categories:
            items = [s for s in SHAPES if s[2] == cat]
            rows  = math.ceil(len(items) / COLS)
            rows_per_cat[cat] = rows

        # Hitung tinggi total panel
        HDR_H  = 18   # tinggi baris header kategori
        CELL_H = CELL
        total_h = PAD
        for cat in self.categories:
            total_h += HDR_H + PAD
            total_h += rows_per_cat[cat] * CELL_H + PAD

        panel_w = COLS * CELL + PAD * 2
        panel_h = total_h + PAD

        self.panel_w = panel_w
        self.panel_h = panel_h
        self.HDR_H   = HDR_H

        # Buat rects tiap sel
        y = PAD
        for cat in self.categories:
            y += HDR_H + PAD
            items = [s for s in SHAPES if s[2] == cat]
            for idx, (sid, lbl, _) in enumerate(items):
                col = idx % COLS
                row = idx // COLS
                rx  = PAD + col * CELL
                ry  = y   + row * CELL
                self.cells.append({
                    'shape_id': sid,
                    'label':    lbl,
                    'cat':      cat,
                    'rect':     pygame.Rect(rx, ry, CELL, CELL),
                })
            rows = math.ceil(len(items) / COLS)
            y += rows * CELL + PAD

    def _panel_rect(self):
        """Posisi panel di layar (di sebelah kanan toolbar)."""
        tx = self.toolbar_rect.right + 4
        # Sejajarkan secara vertikal dengan tombol shape di toolbar
        # Anggap shape adalah tool ke-4 (index 4), ukuran tombol 48+4
        btn_cy = self.toolbar_rect.y + 8 + 4 * 52 + 24  # perkiraan pusat tombol
        ty = max(4, btn_cy - self.panel_h // 2)
        return pygame.Rect(tx, ty, self.panel_w, self.panel_h)

    def _init_fonts(self):
        if self._font_tip is None:
            try:
                self._font_tip = pygame.font.SysFont('segoeui', 11)
                self._font_hdr = pygame.font.SysFont('segoeui', 11)
                self._font_sm  = pygame.font.SysFont('monospace', 9)
            except Exception:
                self._font_tip = pygame.font.Font(None, 14)
                self._font_hdr = pygame.font.Font(None, 13)
                self._font_sm  = pygame.font.Font(None, 12)

    # ── Public API ───────────────────────────────────────────────────────────

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    def toggle(self):
        self.visible = not self.visible

    def handle_event(self, event, canvas=None):
        """
        Panggil ini dari Toolbar.handle_event() saat tool == 'shape'.
        Kembalikan True jika event dikonsumsi.
        """
        if not self.visible:
            return False

        self._init_fonts()
        pr = self._panel_rect()
        mx, my = pygame.mouse.get_pos()

        # Update hover
        self.hovered_shape = None
        for cell in self.cells:
            abs_r = cell['rect'].move(pr.x, pr.y)
            if abs_r.collidepoint(mx, my):
                self.hovered_shape = cell['shape_id']
                break

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Klik di luar panel → tutup
            if not pr.collidepoint(mx, my):
                self.visible = False
                return False

            # Klik pada sel
            for cell in self.cells:
                abs_r = cell['rect'].move(pr.x, pr.y)
                if abs_r.collidepoint(mx, my):
                    self.active_shape = cell['shape_id']
                    if canvas is not None:
                        canvas.shape_mode = cell['shape_id']
                    self.visible = False
                    return True

        return False

    def draw(self, screen):
        """Render panel di atas semua elemen lain."""
        if not self.visible:
            return

        self._init_fonts()
        pr = self._panel_rect()

        # Background panel
        surf = pygame.Surface((pr.width, pr.height), pygame.SRCALPHA)
        surf.fill(C_PANEL)
        pygame.draw.rect(surf, C_BORDER, (0, 0, pr.width, pr.height), 1, border_radius=6)

        mx, my = pygame.mouse.get_pos()

        # Hitung posisi header per kategori (ulang singkat)
        y = PAD
        for cat in self.categories:
            # Header kategori
            hdr = self._font_hdr.render(cat.upper(), True, C_HEADER)
            surf.blit(hdr, (PAD, y + 2))
            y += self.HDR_H + PAD

            items = [c for c in self.cells if c['cat'] == cat]
            rows  = math.ceil(len(items) / COLS)

            for cell in items:
                r = cell['rect']
                abs_r = r.move(pr.x, pr.y)
                is_active  = cell['shape_id'] == self.active_shape
                is_hovered = abs_r.collidepoint(mx, my)

                # Background sel
                bg = C_ACTIVE if is_active else (C_HOVER if is_hovered else (0, 0, 0, 0))
                if is_active or is_hovered:
                    pygame.draw.rect(surf, bg, r, border_radius=5)

                # Ikon
                icon_color = C_ICON_ACT if (is_active or is_hovered) else C_ICON
                draw_shape_icon(surf, cell['shape_id'],
                                r.centerx, r.centery, icon_color, size=11)

            y += rows * CELL + PAD

        screen.blit(surf, pr.topleft)

        # Tooltip nama shape (di luar surf agar tidak terpotong)
        if self.hovered_shape:
            for cell in self.cells:
                if cell['shape_id'] == self.hovered_shape:
                    tip = self._font_tip.render(cell['label'], True, C_TIP_FG)
                    tw, th = tip.get_size()
                    pad2 = 5
                    abs_r = cell['rect'].move(pr.x, pr.y)
                    box = pygame.Rect(abs_r.right + 4,
                                      abs_r.centery - th // 2 - pad2,
                                      tw + pad2 * 2, th + pad2 * 2)
                    pygame.draw.rect(screen, C_TOOLTIP, box, border_radius=4)
                    pygame.draw.rect(screen, C_ACTIVE,  box, 1, border_radius=4)
                    screen.blit(tip, (box.x + pad2, box.y + pad2))
                    break