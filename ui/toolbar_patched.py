"""
toolbar_patched.py — Toolbar dengan integrasi ShapePicker

PERUBAHAN dari toolbar.py asli:
  1. Import ShapePicker dari shape_picker.py
  2. Toolbar.__init__() membuat self.shape_picker
  3. Toolbar.handle_event() meneruskan event ke shape_picker
     dan membuka picker saat tombol 'shape' diklik
  4. Toolbar.draw() menggambar picker di atas semua elemen
"""

import pygame
import math

from shape_picker import ShapePicker   # ← tambahan

# ── Warna ────────────────────────────────────────────────────────────────────
C_TOOLBAR  = (26, 26, 36)
C_ACTIVE   = (99, 179, 237)
C_HOVER    = (50, 55, 75)
C_ICON     = (200, 200, 215)
C_ICON_ACT = (255, 255, 255)
C_BORDER   = (45, 45, 60)
C_TOOLTIP_BG = (15, 15, 25)
C_TOOLTIP_FG = (210, 210, 230)

TOOLS = [
    ('select',  'S', 'Select / Move'),
    ('line',    'L', 'Garis (Bresenham/DDA)'),
    ('circle',  'C', 'Lingkaran (Midpoint)'),
    ('ellipse', 'E', 'Elips (Midpoint)'),
    ('shape',   'H', 'Bangun Datar'),
    ('fill',    'F', 'Boundary Fill'),
    ('pen',     'P', 'Pen (Free Draw)'),
]

ALGO_OPTIONS = ['bresenham', 'dda']
LINE_TYPES   = ['solid', 'dashed', 'dotted']


class ToolButton:
    SIZE = 48

    def __init__(self, tool_id, label, tooltip, index):
        self.tool_id = tool_id
        self.label   = label
        self.tooltip = tooltip
        self.index   = index
        self.rect    = pygame.Rect(8, 8 + index * (self.SIZE + 4), self.SIZE, self.SIZE)
        self.hovered = False

    def draw(self, surf, active, font, icon_font):
        bg = C_ACTIVE if active else (C_HOVER if self.hovered else C_TOOLBAR)
        pygame.draw.rect(surf, bg, self.rect, border_radius=8)
        if active:
            pygame.draw.rect(surf, C_ACTIVE, self.rect, 2, border_radius=8)

        cx, cy = self.rect.centerx, self.rect.centery
        col = C_ICON_ACT if active else C_ICON
        _draw_tool_icon(surf, self.tool_id, cx, cy, col)

        lbl = font.render(self.label, True, col if not active else (255, 255, 255))
        surf.blit(lbl, (self.rect.right - lbl.get_width() - 3,
                        self.rect.bottom - lbl.get_height() - 2))

    def draw_tooltip(self, surf, font, offset_x):
        tip = font.render(self.tooltip, True, C_TOOLTIP_FG)
        tw, th = tip.get_size()
        pad = 6
        box = pygame.Rect(offset_x + 4, self.rect.centery - th // 2 - pad,
                          tw + pad * 2, th + pad * 2)
        pygame.draw.rect(surf, C_TOOLTIP_BG, box, border_radius=4)
        pygame.draw.rect(surf, C_ACTIVE,     box, 1, border_radius=4)
        surf.blit(tip, (box.x + pad, box.y + pad))


def _draw_tool_icon(surf, tool_id, cx, cy, color):
    if tool_id == 'select':
        pts = [(cx-6, cy-10), (cx-6, cy+4), (cx-2, cy+1),
               (cx+2, cy+8),  (cx+5, cy+6), (cx+1, cy-1), (cx+6, cy-1)]
        pygame.draw.polygon(surf, color, pts)
    elif tool_id == 'line':
        pygame.draw.line(surf, color, (cx-10, cy+8), (cx+10, cy-8), 2)
        pygame.draw.circle(surf, color, (cx-10, cy+8), 3)
        pygame.draw.circle(surf, color, (cx+10, cy-8), 3)
    elif tool_id == 'circle':
        pygame.draw.circle(surf, color, (cx, cy), 10, 2)
    elif tool_id == 'ellipse':
        pygame.draw.ellipse(surf, color, (cx-12, cy-7, 24, 14), 2)
    elif tool_id == 'shape':
        pts = [(cx, cy-11), (cx+10, cy+6), (cx-10, cy+6)]
        pygame.draw.polygon(surf, color, pts, 2)
    elif tool_id == 'fill':
        pygame.draw.rect(surf, color, (cx-7, cy-2, 14, 10), 2, border_radius=2)
        pygame.draw.line(surf, color, (cx-3, cy-2), (cx, cy-8), 2)
        pygame.draw.circle(surf, color, (cx+9, cy+10), 4, 2)
    elif tool_id == 'pen':
        pts = [(cx+8, cy-10), (cx+12, cy-6), (cx-6, cy+8),
               (cx-10, cy+10), (cx-8, cy+6)]
        pygame.draw.lines(surf, color, False, pts, 2)
        pygame.draw.circle(surf, color, (cx-9, cy+9), 2)


class Toolbar:
    def __init__(self, x, y, w, h):
        self.rect        = pygame.Rect(x, y, w, h)
        self.active_tool = 'line'
        self._font_sm    = None
        self._font_tip   = None
        self._tooltip_btn = None

        self.buttons = [
            ToolButton(tid, lbl, tip, i)
            for i, (tid, lbl, tip) in enumerate(TOOLS)
        ]

        self.line_algo  = 'bresenham'
        self.line_type  = 'solid'
        self.shape_mode = 'triangle_eq'

        # ── Shape picker ──────────────────────────────────────────────────
        self.shape_picker = ShapePicker(self.rect)   # ← baru

    def _init_fonts(self):
        if self._font_sm is None:
            try:
                self._font_sm  = pygame.font.SysFont('monospace', 10)
                self._font_tip = pygame.font.SysFont('segoeui', 12)
            except Exception:
                self._font_sm  = pygame.font.Font(None, 14)
                self._font_tip = pygame.font.Font(None, 14)

    def handle_event(self, event, canvas):
        self._init_fonts()
        mx, my = pygame.mouse.get_pos()

        # ── Teruskan ke shape picker lebih dulu ──────────────────────────
        if self.shape_picker.handle_event(event, canvas):
            # Shape picker mengonsumsi event; sinkronkan shape_mode
            self.shape_mode = self.shape_picker.active_shape
            return

        self._tooltip_btn = None
        for btn in self.buttons:
            abs_btn = pygame.Rect(btn.rect.x + self.rect.x,
                                  btn.rect.y + self.rect.y,
                                  btn.rect.w, btn.rect.h)
            btn.hovered = abs_btn.collidepoint(mx, my)
            if btn.hovered:
                self._tooltip_btn = btn

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if abs_btn.collidepoint(mx, my):
                    prev_tool       = self.active_tool
                    self.active_tool = btn.tool_id
                    canvas.tool      = btn.tool_id

                    # ── Tombol shape diklik → toggle picker ────────────
                    if btn.tool_id == 'shape':
                        self.shape_picker.show()   # selalu buka saat diklik
                    else:
                        self.shape_picker.hide()   # tutup jika pindah tool

        # Keyboard shortcuts
        if event.type == pygame.KEYDOWN:
            key_map = {
                pygame.K_s: 'select',
                pygame.K_l: 'line',
                pygame.K_c: 'circle',
                pygame.K_e: 'ellipse',
                pygame.K_h: 'shape',
                pygame.K_f: 'fill',
                pygame.K_p: 'pen',
            }
            if event.key in key_map:
                t = key_map[event.key]
                self.active_tool = t
                canvas.tool      = t
                if t == 'shape':
                    self.shape_picker.show()
                else:
                    self.shape_picker.hide()

        # Tutup picker jika Escape ditekan
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.shape_picker.hide()

    def draw(self, screen, canvas):
        self._init_fonts()
        surf = pygame.Surface((self.rect.width, self.rect.height), pygame.SRCALPHA)
        surf.fill(C_TOOLBAR)

        for btn in self.buttons:
            btn.draw(surf, btn.tool_id == self.active_tool,
                     self._font_sm, self._font_sm)

        sep_y = 8 + len(self.buttons) * (ToolButton.SIZE + 4) + 8
        pygame.draw.line(surf, C_BORDER,
                         (8, sep_y), (self.rect.width - 8, sep_y))

        screen.blit(surf, self.rect.topleft)

        # Tooltip tombol (di luar surf)
        if self._tooltip_btn:
            self._tooltip_btn.draw_tooltip(
                screen, self._font_tip, self.rect.right)

        # ── Shape picker (di atas segalanya) ────────────────────────────
        self.shape_picker.draw(screen)   # ← baru