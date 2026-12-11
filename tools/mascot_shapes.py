"""Mascota de OSleepy: gatito gris de ojos verdes con pecho y patas blancas.

Fuente única del dibujo. Las figuras están en una caja de 200 x 200.
`tools/render_assets.py` las convierte en SVG y PNG. La aplicación NO importa
este archivo: usa las imágenes ya generadas en `osleepy/images.py`.
"""

from __future__ import annotations

from dataclasses import dataclass

FUR = "#9A9EA5"
FUR_DARK = "#7B7F87"
WHITE = "#FBFBF9"
TOES = "#DCDCD8"
EYE = "#5DBB63"
PUPIL = "#263238"
NOSE = "#E9A3AE"
EAR_IN = "#EDBBC2"
MOUTH = "#5B5F66"
WHISKER = "#E4E6E9"
SHADOW = "#E4E2DB"


@dataclass(frozen=True)
class Shape:
    kind: str            # "oval" (x1, y1, x2, y2) | "polygon" | "line" (polilínea)
    coords: tuple[float, ...]
    fill: str
    width: float = 0.0   # grosor del trazo, solo para "line"


def _bezier(p0, p1, p2, steps=24):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        a, b, c = (1 - t) ** 2, 2 * (1 - t) * t, t ** 2
        pts += [a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1]]
    return tuple(pts)


def shapes(asleep: bool = False) -> list[Shape]:
    s = [
        Shape("oval", (42, 180, 158, 196), SHADOW),
        # Cola
        Shape("line", _bezier((132, 176), (196, 176), (180, 116)), FUR, 15),
        # Cuerpo, pecho blanco y patas blancas
        Shape("oval", (52, 92, 148, 190), FUR),
        Shape("oval", (74, 102, 126, 180), WHITE),
        Shape("oval", (66, 168, 98, 192), WHITE),
        Shape("oval", (102, 168, 134, 192), WHITE),
        Shape("line", (78, 182, 78, 190), TOES, 2),
        Shape("line", (86, 182, 86, 190), TOES, 2),
        Shape("line", (114, 182, 114, 190), TOES, 2),
        Shape("line", (122, 182, 122, 190), TOES, 2),
        # Orejas
        Shape("polygon", (54, 60, 60, 8, 100, 38), FUR),
        Shape("polygon", (146, 60, 140, 8, 100, 38), FUR),
        Shape("polygon", (64, 48, 66, 22, 88, 40), EAR_IN),
        Shape("polygon", (136, 48, 134, 22, 112, 40), EAR_IN),
        # Cabeza y rayitas de la frente
        Shape("oval", (46, 26, 154, 118), FUR),
        Shape("line", (91, 33, 93, 46), FUR_DARK, 4),
        Shape("line", (100, 31, 100, 46), FUR_DARK, 4),
        Shape("line", (109, 33, 107, 46), FUR_DARK, 4),
    ]
    if asleep:
        s += [
            Shape("line", _bezier((68, 70), (80, 80), (92, 70)), PUPIL, 3.5),
            Shape("line", _bezier((108, 70), (120, 80), (132, 70)), PUPIL, 3.5),
        ]
    else:
        s += [
            Shape("oval", (67, 57, 93, 83), EYE),
            Shape("oval", (107, 57, 133, 83), EYE),
            Shape("oval", (76, 60, 84, 80), PUPIL),
            Shape("oval", (116, 60, 124, 80), PUPIL),
            Shape("oval", (83, 62, 89, 68), WHITE),
            Shape("oval", (123, 62, 129, 68), WHITE),
        ]
    s += [
        # Nariz, boca y bigotes
        Shape("polygon", (94, 87, 106, 87, 100, 94), NOSE),
        Shape("line", (100, 94, 100, 98), MOUTH, 2),
        Shape("line", _bezier((100, 98), (96, 103), (91, 99), 10), MOUTH, 2),
        Shape("line", _bezier((100, 98), (104, 103), (109, 99), 10), MOUTH, 2),
        Shape("line", (58, 90, 84, 94), WHISKER, 1.5),
        Shape("line", (58, 100, 84, 98), WHISKER, 1.5),
        Shape("line", (142, 90, 116, 94), WHISKER, 1.5),
        Shape("line", (142, 100, 116, 98), WHISKER, 1.5),
    ]
    return s
