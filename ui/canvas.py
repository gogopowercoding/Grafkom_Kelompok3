"""
Canvas — Area gambar utama [FULL REWRITE v3]

Fix semua masalah:
1. Garis bisa ditransformasi & direfleksi (simpan sbg 2 vertex)
2. Lingkaran & elips: scale/rotasi/refleksi via vertex kontrol
3. Fill lingkaran, elips, polygon, dan area bebas (boundary fill)
4. Shear bekerja untuk semua objek termasuk garis & kurva
5. Semua objek pakai vertex → transformasi seragam lewat matriks
"""

import pygame
import numpy as np
import math
from algorithms.drawing import (dda_line, bresenham_line,
                                 dashed_line_points, dotted_line_points,
                                 midpoint_circle, midpoint_ellipse)
from algorithms.fill import boundary_fill, scanline_fill
from algorithms.transform import TransformMatrix
from algorithms.shapes import ShapeTemplates

C_CANVAS_BG  = (248, 248, 252)
C_GRID       = (225, 225, 235)
C_GRID_MAJOR = (200, 200, 215)
C_SELECT     = (99, 179, 237)
C_HANDLE     = (255, 140, 0)

_FONT_CACHE = {}
def _get_font(name, size, bold=False):
    key = (name, size, bold)
    if key not in _FONT_CACHE:
        try:
            _FONT_CACHE[key] = pygame.font.SysFont(name, size, bold=bold)
        except:
            _FONT_CACHE[key] = pygame.font.Font(None, size + 4)
    return _FONT_CACHE[key]


class DrawObject:
    """
    Semua objek disimpan secara seragam dengan vertices:
    - 'line'   : vertices = [p0, p1]
    - 'poly'   : vertices = [p0, p1, ..., pN]  (closed)
    - 'circle' : vertices = [center, edge_point]
    - 'ellipse': vertices = [center, rx_point, ry_point]
    - 'pen'    : vertices = banyak titik (open)

    Ini memungkinkan SEMUA transformasi matriks bekerja seragam
    untuk semua jenis objek termasuk garis, lingkaran, elips.
    """
    _id_counter = 0

    def __init__(self, kind, vertices, color=(30,30,30),
                 fill_color=None, thickness=1, line_type='solid', closed=True):
        DrawObject._id_counter += 1
        self.id        = DrawObject._id_counter
        self.kind      = kind
        self.vertices  = [(float(x), float(y)) for x, y in vertices]
        self.color     = color
        self.fill_color = fill_color
        self.thickness = thickness
        self.line_type = line_type
        self.closed    = closed
        self._fill_xs  = np.empty(0, dtype=np.int32)
        self._fill_ys  = np.empty(0, dtype=np.int32)

    @property
    def center(self):
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        return (sum(xs)/len(xs), sum(ys)/len(ys))

    def circle_params(self):
        cx, cy = self.vertices[0]
        ex, ey = self.vertices[1]
        return cx, cy, math.hypot(ex-cx, ey-cy)

    def ellipse_params(self):
        cx, cy   = self.vertices[0]
        rx_x, rx_y = self.vertices[1]
        ry_x, ry_y = self.vertices[2]
        rx    = math.hypot(rx_x-cx, rx_y-cy)
        ry    = math.hypot(ry_x-cx, ry_y-cy)
        angle = math.atan2(rx_y-cy, rx_x-cx)
        return cx, cy, max(rx,1), max(ry,1), angle

    def apply_transform(self, matrix):
        self.vertices = [matrix.apply(x, y) for x, y in self.vertices]
        # Reset fill — harus dihitung ulang setelah transform
        self._fill_xs = np.empty(0, dtype=np.int32)
        self._fill_ys = np.empty(0, dtype=np.int32)
        self.fill_color = None

    def set_fill_pixels(self, pixel_set):
        if pixel_set:
            arr = np.array(list(pixel_set), dtype=np.int32)
            self._fill_xs = arr[:, 0]
            self._fill_ys = arr[:, 1]
        else:
            self._fill_xs = np.empty(0, dtype=np.int32)
            self._fill_ys = np.empty(0, dtype=np.int32)

    def has_fill(self):
        return self.fill_color is not None and len(self._fill_xs) > 0

    def bounding_box(self):
        if self.kind == 'circle':
            cx, cy, r = self.circle_params()
            return (cx-r, cy-r, r*2, r*2)
        if self.kind == 'ellipse':
            cx, cy, rx, ry, _ = self.ellipse_params()
            return (cx-max(rx,ry), cy-max(rx,ry), max(rx,ry)*2, max(rx,ry)*2)
        xs = [v[0] for v in self.vertices]
        ys = [v[1] for v in self.vertices]
        return (min(xs), min(ys), max(xs)-min(xs), max(ys)-min(ys))

    def hit_test(self, x, y, tol=8):
        if self.kind == 'circle':
            cx, cy, r = self.circle_params()
            return abs(math.hypot(x-cx, y-cy) - r) < tol
        if self.kind == 'ellipse':
            cx, cy, rx, ry, ang = self.ellipse_params()
            dx, dy = x-cx, y-cy
            ca, sa = math.cos(-ang), math.sin(-ang)
            lx = dx*ca - dy*sa
            ly = dx*sa + dy*ca
            return abs((lx/rx)**2 + (ly/ry)**2 - 1.0) < 0.35
        verts = self.vertices
        n = len(verts)
        loop = n if self.closed else n-1
        for i in range(loop):
            x0,y0 = verts[i]
            x1,y1 = verts[(i+1)%n]
            if _seg_dist(x, y, x0, y0, x1, y1) < tol:
                return True
        return False


class Canvas:
    def __init__(self, x, y, w, h):
        self.rect    = pygame.Rect(x, y, w, h)
        self.surface = pygame.Surface((w, h))
        self.objects: list[DrawObject] = []
        self.selected_obj: DrawObject | None = None
        self.show_grid  = True
        self.drawing    = False
        self.start_pos  = None
        self.cur_pos    = None
        self._pen_pts: list[tuple] = []

        self.tool       = 'line'
        self.line_algo  = 'bresenham'
        self.shape_mode = 'triangle_equilateral'
        self.color      = (30, 30, 30)
        self.fill_color = (70, 130, 220)
        self.thickness  = 1
        self.line_type  = 'solid'

        self.anim_running = False
        self.anim_type    = None
        self.anim_dir     = 1
        self.anim_tx      = 0.0
        self._anim_s      = 1.0

        self.cursor_pos = (0, 0)
        self._dirty     = True
        self._grid_surf: pygame.Surface | None = None

    # ── Grid ─────────────────────────────────────────────────
    def _make_grid(self):
        w, h = self.rect.width, self.rect.height
        s = pygame.Surface((w, h))
        s.fill(C_CANVAS_BG)
        for x in range(0, w, 20):
            c = C_GRID_MAJOR if x % 100 == 0 else C_GRID
            pygame.draw.line(s, c, (x, 0), (x, h))
        for y in range(0, h, 20):
            c = C_GRID_MAJOR if y % 100 == 0 else C_GRID
            pygame.draw.line(s, c, (0, y), (w, y))
        self._grid_surf = s

    # ── Events ───────────────────────────────────────────────
    def handle_keydown(self, event):
        if event.key == pygame.K_g:
            self.show_grid = not self.show_grid
            self._grid_surf = None
            self._dirty = True
        if event.key == pygame.K_DELETE and self.selected_obj:
            if self.selected_obj in self.objects:
                self.objects.remove(self.selected_obj)
            self.selected_obj = None
            self._dirty = True
        if event.key == pygame.K_z and (pygame.key.get_mods() & pygame.KMOD_CTRL):
            if self.objects:
                if self.selected_obj is self.objects[-1]:
                    self.selected_obj = None
                self.objects.pop()
                self._dirty = True

    def handle_event(self, event, toolbar):
        mx, my = pygame.mouse.get_pos()
        in_cv  = self.rect.collidepoint(mx, my)
        lx, ly = mx - self.rect.x, my - self.rect.y
        self.cursor_pos = (lx, ly)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and in_cv:
            self._mouse_down(lx, ly, toolbar)
        if event.type == pygame.MOUSEMOTION and self.drawing:
            self.cur_pos = (lx, ly)
            if toolbar.active_tool == 'pen' and self._pen_pts:
                px0, py0 = self._pen_pts[-1]
                if math.hypot(lx-px0, ly-py0) >= 4:
                    self._pen_pts.append((lx, ly))
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and self.drawing:
            self._mouse_up(lx, ly, toolbar)

    def _mouse_down(self, x, y, toolbar):
        t = toolbar.active_tool
        if t == 'select':
            self._try_select(x, y); return
        if t == 'fill':
            self._do_fill(x, y); return
        self.drawing   = True
        self.start_pos = (x, y)
        self.cur_pos   = (x, y)
        if t == 'pen':
            self._pen_pts = [(x, y)]

    def _mouse_up(self, x, y, toolbar):
        t = toolbar.active_tool
        self.drawing = False
        if not self.start_pos:
            return
        sx, sy = self.start_pos
        obj = None

        if t == 'line':
            obj = DrawObject('line', [(sx,sy),(x,y)],
                             color=self.color, thickness=self.thickness,
                             line_type=self.line_type, closed=False)
        elif t == 'circle':
            r = max(int(math.hypot(x-sx, y-sy)), 2)
            obj = DrawObject('circle', [(sx,sy),(sx+r,sy)],
                             color=self.color, thickness=self.thickness)
        elif t == 'ellipse':
            rx = max(abs(x-sx), 2)
            ry = max(abs(y-sy), 2)
            obj = DrawObject('ellipse', [(sx,sy),(sx+rx,sy),(sx,sy+ry)],
                             color=self.color, thickness=self.thickness)
        elif t == 'shape':
            size = max(abs(x-sx), abs(y-sy), 20)
            verts = self._shape_verts(sx, sy, size, x-sx, y-sy)
            if verts:
                obj = DrawObject('poly', verts,
                                 color=self.color, thickness=self.thickness,
                                 line_type=self.line_type, closed=True)
        elif t == 'pen' and len(self._pen_pts) >= 2:
            obj = DrawObject('pen', self._pen_pts,
                             color=self.color,
                             thickness=max(self.thickness, 1),
                             closed=False)
            self._pen_pts = []

        if obj:
            self.objects.append(obj)
            self.selected_obj = obj
            self._dirty = True
        self.start_pos = None

    def _shape_verts(self, cx, cy, size, dx, dy):
        S   = ShapeTemplates
        size = max(size, 20)
        w   = max(abs(dx)*2, 40)
        h   = max(abs(dy)*2, 40)
        MAP = {
            'triangle_equilateral': lambda: S.triangle_equilateral(cx, cy, size),
            'triangle_right':       lambda: S.triangle_right(cx, cy, w, h),
            'triangle_isoceles':    lambda: S.triangle_isoceles(cx, cy, w, h),
            'square':               lambda: S.square(cx, cy, size),
            'rectangle':            lambda: S.rectangle(cx, cy, w, h),
            'diamond':              lambda: S.diamond(cx, cy, w, h),
            'kite':                 lambda: S.kite(cx, cy, w, h),
            'parallelogram':        lambda: S.parallelogram(cx, cy, w, h, skew=min(w//4,40)),
            'trapezoid':            lambda: S.trapezoid(cx, cy, int(w*0.6), w, h),
            'pentagon':             lambda: S.regular_polygon(cx, cy, size, 5),
            'hexagon':              lambda: S.regular_polygon(cx, cy, size, 6),
            'star':                 lambda: S.star(cx, cy, size, size//2),
        }
        fn = MAP.get(self.shape_mode)
        return [(float(vx), float(vy)) for vx,vy in fn()] if fn else None

    def _try_select(self, x, y):
        self.selected_obj = None
        for obj in reversed(self.objects):
            if obj.hit_test(x, y):
                self.selected_obj = obj
                break

    # ── Fill ─────────────────────────────────────────────────
    def _do_fill(self, x, y):
        w, h = self.rect.width, self.rect.height
        # Cek objek dari atas
        for obj in reversed(self.objects):
            if self._fill_obj(obj, x, y, w, h):
                return
        # Boundary fill area bebas
        self._ensure_rendered()
        bx = max(0, min(x, w-1))
        by = max(0, min(y, h-1))
        bc = tuple(self.surface.get_at((bx, by))[:3])
        fc = tuple(self.fill_color)
        if bc == fc:
            return
        filled = boundary_fill(self.surface, bx, by, fc, bc, w, h)
        if filled:
            # Simpan sebagai objek 'fill_region' (tidak bisa di-transform)
            dummy = DrawObject('fill_region', [(x,y)],
                               fill_color=fc, color=fc)
            dummy.set_fill_pixels(filled)
            self.objects.append(dummy)
            self._dirty = True

    def _fill_obj(self, obj, x, y, w, h) -> bool:
        fc = tuple(self.fill_color)
        if obj.kind == 'circle':
            cx, cy, r = obj.circle_params()
            if math.hypot(x-cx, y-cy) <= r + 2:
                filled = _circle_fill(int(cx), int(cy), int(r), w, h)
                obj.fill_color = fc
                obj.set_fill_pixels(filled)
                self._dirty = True
                return True

        elif obj.kind == 'ellipse':
            cx, cy, rx, ry, ang = obj.ellipse_params()
            dx, dy = x-cx, y-cy
            ca, sa = math.cos(-ang), math.sin(-ang)
            lx = dx*ca - dy*sa
            ly = dx*sa + dy*ca
            if (lx/rx)**2 + (ly/ry)**2 <= 1.1:
                filled = _ellipse_fill(int(cx), int(cy), int(rx), int(ry), w, h)
                obj.fill_color = fc
                obj.set_fill_pixels(filled)
                self._dirty = True
                return True

        elif obj.kind == 'poly' and obj.closed and len(obj.vertices) >= 3:
            iv = [(int(round(vx)), int(round(vy))) for vx,vy in obj.vertices]
            if _in_polygon(x, y, iv):
                filled = scanline_fill(iv, w, h)
                obj.fill_color = fc
                obj.set_fill_pixels(filled)
                self._dirty = True
                return True

        return False

    # ── Animasi ──────────────────────────────────────────────
    def update(self, dt):
        if self.anim_running and self.selected_obj:
            self._step_anim(dt)
            self._dirty = True

    def _step_anim(self, dt):
        obj = self.selected_obj
        cx, cy = obj.center

        if self.anim_type == 'rotate':
            m = TransformMatrix.rotation(50 * dt, cx, cy)
            obj.apply_transform(m)

        elif self.anim_type == 'scale':
            self._anim_s += self.anim_dir * 0.6 * dt
            if self._anim_s > 1.6: self.anim_dir = -1
            elif self._anim_s < 0.4: self.anim_dir = 1
            f = 1 + self.anim_dir * 0.6 * dt
            m = TransformMatrix.scaling(f, f, cx, cy)
            obj.apply_transform(m)

        elif self.anim_type == 'translate':
            dx = 100 * dt * math.cos(self.anim_tx)
            dy = 100 * dt * math.sin(self.anim_tx) * 0.5
            self.anim_tx += dt
            obj.apply_transform(TransformMatrix.translation(dx, dy))
            ncx, ncy = obj.center
            mg = 50
            if ncx < mg or ncx > self.rect.width - mg:
                self.anim_tx = math.pi - self.anim_tx
            if ncy < mg or ncy > self.rect.height - mg:
                self.anim_tx = -self.anim_tx

    # ── Rendering ────────────────────────────────────────────
    def _ensure_rendered(self):
        if self._dirty:
            self._render()

    def _render(self):
        if self._grid_surf is None:
            self._make_grid()
        if self.show_grid:
            self.surface.blit(self._grid_surf, (0, 0))
        else:
            self.surface.fill(C_CANVAS_BG)
        for obj in self.objects:
            self._draw_obj(obj)
        self._dirty = False

    def draw(self, screen):
        self._ensure_rendered()
        screen.blit(self.surface, self.rect.topleft)
        if self.drawing and self.start_pos and self.cur_pos:
            self._draw_preview(screen)
        if self.selected_obj:
            self._draw_selection(screen)
        f   = _get_font('monospace', 11)
        lbl = f.render(f"({self.cursor_pos[0]}, {self.cursor_pos[1]})", True, (120,120,140))
        screen.blit(lbl, (self.rect.x+8, self.rect.y+self.rect.height-20))

    def _draw_obj(self, obj):
        if obj.has_fill():
            self._blit_fill(obj._fill_xs, obj._fill_ys, obj.fill_color)
        k = obj.kind
        if k == 'circle':
            self._draw_circle(obj)
        elif k == 'ellipse':
            self._draw_ellipse(obj)
        elif k in ('line', 'poly', 'pen'):
            self._draw_poly(obj)
        elif k == 'fill_region':
            pass  # sudah di-render via has_fill()

    def _draw_circle(self, obj):
        cx, cy, r = obj.circle_params()
        if r < 1: return
        pts = midpoint_circle(int(cx), int(cy), int(r))
        self._plot(pts, obj.color, obj.thickness)

    def _draw_ellipse(self, obj):
        cx, cy, rx, ry, ang = obj.ellipse_params()
        if rx < 1 or ry < 1: return
        if abs(ang) < 0.01:
            pts = midpoint_ellipse(int(cx), int(cy), int(rx), int(ry))
        else:
            pts = _rotated_ellipse_pts(cx, cy, rx, ry, ang)
        self._plot(pts, obj.color, obj.thickness)

    def _draw_poly(self, obj):
        verts = obj.vertices
        n     = len(verts)
        if n < 2: return
        loop  = n if obj.closed else n-1
        lt    = obj.line_type
        c     = obj.color
        t     = obj.thickness
        for i in range(loop):
            x0,y0 = int(verts[i][0]),     int(verts[i][1])
            x1,y1 = int(verts[(i+1)%n][0]), int(verts[(i+1)%n][1])
            if lt == 'solid':
                self._plot(bresenham_line(x0,y0,x1,y1), c, t)
            elif lt == 'dashed':
                for seg in dashed_line_points(x0,y0,x1,y1):
                    self._plot(seg, c, t)
            elif lt == 'dotted':
                self._plot(dotted_line_points(x0,y0,x1,y1), c, t)

    def _plot(self, points, color, thickness=1):
        if not points: return
        surf = self.surface
        w, h = self.rect.width, self.rect.height
        if thickness <= 1:
            arr  = np.array(points, dtype=np.int32)
            mask = (arr[:,0]>=0)&(arr[:,0]<w)&(arr[:,1]>=0)&(arr[:,1]<h)
            v    = arr[mask]
            if len(v):
                try:
                    px = pygame.surfarray.pixels3d(surf)
                    px[v[:,0], v[:,1]] = color
                    del px
                except:
                    for px,py in v: surf.set_at((int(px),int(py)), color)
        else:
            clip = [(int(px),int(py)) for px,py in points
                    if 0<=px<w and 0<=py<h]
            if len(clip) >= 2:
                pygame.draw.lines(surf, color, False, clip, thickness)
            elif len(clip) == 1:
                pygame.draw.circle(surf, color, clip[0], max(1,thickness//2))

    def _blit_fill(self, xs, ys, color):
        if len(xs) == 0: return
        w, h = self.rect.width, self.rect.height
        mask = (xs>=0)&(xs<w)&(ys>=0)&(ys<h)
        xs2, ys2 = xs[mask], ys[mask]
        if len(xs2) == 0: return
        try:
            px = pygame.surfarray.pixels3d(self.surface)
            px[xs2, ys2] = color
            del px
        except:
            for x,y in zip(xs2,ys2): self.surface.set_at((int(x),int(y)), color)

    # ── Preview ──────────────────────────────────────────────
    def _draw_preview(self, screen):
        sx, sy = self.start_pos
        ex, ey = self.cur_pos
        ox, oy = self.rect.x, self.rect.y
        c = self.color
        t = max(self.thickness, 1)

        if self.tool == 'line':
            pygame.draw.line(screen, c, (ox+sx,oy+sy), (ox+ex,oy+ey), t)
        elif self.tool == 'circle':
            r = int(math.hypot(ex-sx, ey-sy))
            if r > 0:
                pygame.draw.circle(screen, c, (ox+sx,oy+sy), r, t)
        elif self.tool == 'ellipse':
            rx, ry = max(abs(ex-sx),1), max(abs(ey-sy),1)
            pygame.draw.ellipse(screen, c, (ox+sx-rx,oy+sy-ry,rx*2,ry*2), t)
        elif self.tool == 'shape':
            size = max(abs(ex-sx), abs(ey-sy), 20)
            verts = self._shape_verts(sx, sy, size, ex-sx, ey-sy)
            if verts and len(verts) >= 2:
                av = [(ox+int(vx), oy+int(vy)) for vx,vy in verts]
                pygame.draw.polygon(screen, c, av, t)
        elif self.tool == 'pen' and len(self._pen_pts) >= 2:
            pts = [(ox+int(px), oy+int(py)) for px,py in self._pen_pts]
            pygame.draw.lines(screen, c, False, pts, t)

    # ── Selection ────────────────────────────────────────────
    def _draw_selection(self, screen):
        obj = self.selected_obj
        bb  = obj.bounding_box()
        if not bb: return
        rx, ry, rw, rh = [int(v) for v in bb]
        r = pygame.Rect(self.rect.x+rx-6, self.rect.y+ry-6, rw+12, rh+12)
        pygame.draw.rect(screen, C_SELECT, r, 1, border_radius=3)
        for hx,hy in [(r.left,r.top),(r.right,r.top),
                      (r.left,r.bottom),(r.right,r.bottom)]:
            pygame.draw.rect(screen, C_HANDLE, (hx-4,hy-4,8,8), border_radius=2)

    # ── Aksi publik ──────────────────────────────────────────
    def clear(self):
        self.objects.clear()
        self.selected_obj = None
        self._dirty = True

    def apply_transform_to_selected(self, matrix: TransformMatrix):
        if self.selected_obj:
            self.selected_obj.apply_transform(matrix)
            self._dirty = True

    def fill_selected(self):
        obj = self.selected_obj
        if not obj: return
        cx, cy = obj.center
        self._fill_obj(obj, int(cx), int(cy),
                       self.rect.width, self.rect.height)
        self._dirty = True


# ─── Helpers ─────────────────────────────────────────────────

def _seg_dist(px, py, x0, y0, x1, y1):
    dx, dy = x1-x0, y1-y0
    if dx == dy == 0:
        return math.hypot(px-x0, py-y0)
    t = max(0.0, min(1.0, ((px-x0)*dx+(py-y0)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-x0-t*dx, py-y0-t*dy)

def _in_polygon(x, y, vertices):
    n = len(vertices); inside = False; j = n-1
    for i in range(n):
        xi,yi = vertices[i]; xj,yj = vertices[j]
        if ((yi>y)!=(yj>y)) and (x < (xj-xi)*(y-yi)/(yj-yi+1e-10)+xi):
            inside = not inside
        j = i
    return inside

def _circle_fill(cx, cy, r, w, h):
    filled = set()
    r2 = r*r
    for dy in range(-r, r+1):
        dx_max = int(math.sqrt(max(0, r2-dy*dy)))
        y = cy+dy
        if 0 <= y < h:
            for dx in range(-dx_max, dx_max+1):
                x = cx+dx
                if 0 <= x < w:
                    filled.add((x, y))
    return filled

def _ellipse_fill(cx, cy, rx, ry, w, h):
    filled = set()
    for dy in range(-ry, ry+1):
        if ry == 0: break
        frac = 1.0-(dy/ry)**2
        if frac < 0: continue
        dx_max = int(rx*math.sqrt(frac))
        y = cy+dy
        if 0 <= y < h:
            for dx in range(-dx_max, dx_max+1):
                x = cx+dx
                if 0 <= x < w:
                    filled.add((x, y))
    return filled

def _rotated_ellipse_pts(cx, cy, rx, ry, angle, steps=400):
    pts = []
    ca, sa = math.cos(angle), math.sin(angle)
    for i in range(steps):
        t  = 2*math.pi*i/steps
        x  = rx*math.cos(t)
        y  = ry*math.sin(t)
        pts.append((int(cx+x*ca-y*sa), int(cy+x*sa+y*ca)))
    return pts