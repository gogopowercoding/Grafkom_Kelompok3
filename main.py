"""
Aplikasi Grafika Komputer 2D
Implementasi algoritma grafika dasar, transformasi geometri, dan animasi interaktif
Library: Pygame
"""

import pygame
import sys
import math
from algorithms.drawing import dda_line, bresenham_line, midpoint_circle, midpoint_ellipse
from algorithms.fill import boundary_fill
from algorithms.transform import TransformMatrix
from algorithms.shapes import ShapeTemplates
from ui.toolbar import Toolbar
from ui.canvas import Canvas
from ui.panels import PropertiesPanel, TransformPanel, AnimationPanel

# ─── Konstanta ───────────────────────────────────────────────────────────────
WINDOW_W, WINDOW_H = 1280, 800
TOOLBAR_W = 64
PROPS_W = 260
CANVAS_X = TOOLBAR_W
CANVAS_Y = 0
CANVAS_W = WINDOW_W - TOOLBAR_W - PROPS_W
CANVAS_H = WINDOW_H

FPS = 60

# Palet Warna UI
C_BG       = (18, 18, 24)
C_TOOLBAR  = (26, 26, 36)
C_PANEL    = (22, 22, 32)
C_ACCENT   = (99, 179, 237)
C_ACCENT2  = (154, 117, 234)
C_CANVAS   = (245, 245, 250)
C_BORDER   = (45, 45, 60)
C_TEXT     = (220, 220, 235)
C_TEXT_DIM = (110, 110, 135)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_W, WINDOW_H))
    pygame.display.set_caption("Grafika Komputer 2D — Python & Pygame")
    clock = pygame.time.Clock()

    # Inisialisasi komponen utama
    canvas = Canvas(CANVAS_X, CANVAS_Y, CANVAS_W, CANVAS_H)
    toolbar = Toolbar(0, 0, TOOLBAR_W, WINDOW_H)
    props_panel = PropertiesPanel(WINDOW_W - PROPS_W, 0, PROPS_W, WINDOW_H // 3)
    transform_panel = TransformPanel(WINDOW_W - PROPS_W, WINDOW_H // 3, PROPS_W, WINDOW_H // 3)
    anim_panel = AnimationPanel(WINDOW_W - PROPS_W, 2 * WINDOW_H // 3, PROPS_W, WINDOW_H // 3)

    running = True
    while running:
        # clock.tick() membatasi FPS dan yield CPU ke OS — mencegah busy-loop
        dt = clock.tick(FPS) / 1000.0

        # ─── Event handling ───────────────────────────────────────
        # pygame.event.get() WAJIB setiap frame — jika tidak dipanggil,
        # event queue penuh dan OS menganggap app "not responding"
        had_event = False
        for event in pygame.event.get():
            had_event = True
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                canvas.handle_keydown(event)

            toolbar.handle_event(event, canvas)
            canvas.handle_event(event, toolbar)
            props_panel.handle_event(event, canvas, toolbar)
            transform_panel.handle_event(event, canvas)
            anim_panel.handle_event(event, canvas)

        # ─── Update ───────────────────────────────────────────────
        canvas.update(dt)
        anim_panel.update(dt, canvas)

        # ─── Draw (skip jika idle untuk hemat CPU) ────────────────
        if had_event or canvas.anim_running or canvas._dirty:
            screen.fill(C_BG)
            canvas.draw(screen)
            toolbar.draw(screen, canvas)
            props_panel.draw(screen, canvas, toolbar)
            transform_panel.draw(screen, canvas)
            anim_panel.draw(screen, canvas)

            pygame.draw.line(screen, C_BORDER, (TOOLBAR_W, 0), (TOOLBAR_W, WINDOW_H), 1)
            pygame.draw.line(screen, C_BORDER,
                             (WINDOW_W - PROPS_W, 0), (WINDOW_W - PROPS_W, WINDOW_H), 1)
            pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()