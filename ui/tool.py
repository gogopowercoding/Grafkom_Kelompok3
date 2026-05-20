from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

Point = Tuple[int, int]


@dataclass
class ShapeObject:
    item_id: int
    name: str
    kind: str
    vertices: List[Point]
    color: str
    thickness: int
    line_style: str
    algorithm: str


@dataclass
class StrokeObject:
    item_id: int
    name: str
    points: List[Point]
    color: str
    thickness: int
    algorithm: str = "bresenham"
    line_style: str = "solid"
    kind: str = "stroke"


@dataclass
class FillAction:
    item_id: int
    name: str
    point: Point
    fill_color: str
    boundary_color: str
    algorithm: str
    kind: str = "fill_action"


SelectableItem = ShapeObject | StrokeObject
DrawableItem = ShapeObject | StrokeObject | FillAction


TOOL_LABELS = {
    "select": "Select Object",
    "brush": "Brush",
    "eraser": "Eraser",
    "line": "Line",
    "circle": "Circle",
    "rect": "Rectangle",
    "ellipse": "Ellipse",
    "triangle_right": "Segitiga Siku-siku",
    "kite": "Layang-layang",
    "trapezoid": "Trapesium",
    "polygon": "Polygon",
    "fill": "Fill",
}


KIND_NAMES = {
    "line": "Line",
    "circle": "Circle",
    "rect": "Rectangle",
    "ellipse": "Ellipse",
    "triangle_right": "Segitiga Siku-siku",
    "kite": "Layang-layang",
    "trapezoid": "Trapesium",
    "polygon": "Polygon",
    "stroke": "Stroke",
    "fill_action": "Fill",
}
