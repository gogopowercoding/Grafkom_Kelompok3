from __future__ import annotations

from collections import deque
from typing import List, Tuple

Point = Tuple[int, int]


def _inside(x: int, y: int, width: int, height: int) -> bool:
    return 0 <= x < width and 0 <= y < height


def flood_fill(pixels: List[List[str]], x: int, y: int, fill_color: str) -> int:
    """Flood Fill 4-connected pada frame buffer."""
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    if not _inside(x, y, width, height):
        return 0

    old_color = pixels[y][x]
    if old_color == fill_color:
        return 0

    stack = deque([(x, y)])
    changed = 0
    while stack:
        px, py = stack.pop()
        if not _inside(px, py, width, height):
            continue
        if pixels[py][px] != old_color:
            continue
        pixels[py][px] = fill_color
        changed += 1
        stack.append((px + 1, py))
        stack.append((px - 1, py))
        stack.append((px, py + 1))
        stack.append((px, py - 1))
    return changed


def boundary_fill(pixels: List[List[str]], x: int, y: int, fill_color: str, boundary_color: str) -> int:
    """Boundary Fill 4-connected pada frame buffer."""
    height = len(pixels)
    width = len(pixels[0]) if height else 0
    if not _inside(x, y, width, height):
        return 0
    if pixels[y][x] in {fill_color, boundary_color}:
        return 0

    stack = deque([(x, y)])
    changed = 0
    while stack:
        px, py = stack.pop()
        if not _inside(px, py, width, height):
            continue
        current = pixels[py][px]
        if current == boundary_color or current == fill_color:
            continue
        pixels[py][px] = fill_color
        changed += 1
        stack.append((px + 1, py))
        stack.append((px - 1, py))
        stack.append((px, py + 1))
        stack.append((px, py - 1))
    return changed
