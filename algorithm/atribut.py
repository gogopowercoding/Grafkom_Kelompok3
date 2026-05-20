from __future__ import annotations

from typing import List, Sequence, Tuple

Point = Tuple[int, int]


def apply_line_style(points: Sequence[Point], style: str = "solid") -> List[Point]:
    """Menerapkan style solid, dashed, dotted, dan dash-dot pada kumpulan titik."""
    if style == "solid":
        return list(points)

    styled: List[Point] = []
    for index, point in enumerate(points):
        if style == "dashed":
            if index % 18 < 11:
                styled.append(point)
        elif style == "dotted":
            if index % 8 < 2:
                styled.append(point)
        elif style == "dashdot":
            pos = index % 24
            if pos < 11 or 15 <= pos < 18:
                styled.append(point)
        else:
            styled.append(point)
    return styled
