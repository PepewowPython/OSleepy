"""Genera las imágenes de la mascota a partir de tools/mascot_shapes.py.

Uso (desde la raíz del repo, requiere Pillow):  python3 tools/render_assets.py

Crea:
- assets/mascota.svg, assets/mascota.png, assets/mascota-durmiendo.png
- packaging/osleepy.png (icono de 256 px para el menú y para el .exe)
- osleepy/images.py (PNG en base64 que la app carga sin leer archivos)
- android/app/src/main/res: mascota (drawable-nodpi) e icono de lanzador (mipmap-*)
"""

from __future__ import annotations

import base64
import io
import pathlib
import sys

from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from mascot_shapes import Shape, shapes  # noqa: E402

SS = 4  # supermuestreo para bordes suaves
ICON_BG = "#E6EEE8"


def render(size: int, asleep: bool = False, background: str | None = None) -> Image.Image:
    big = size * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if background:
        d.ellipse((0, 0, big - 1, big - 1), fill=background)
        k, off = big / 200 * 0.78, big * 0.11   # el gato ocupa el 78 % del círculo
    else:
        k, off = big / 200, 0.0
    tf = lambda c: [v * k + off for v in c]  # noqa: E731
    for sh in shapes(asleep):
        c = tf(sh.coords)
        if sh.kind == "oval":
            d.ellipse(c, fill=sh.fill)
        elif sh.kind == "polygon":
            d.polygon(c, fill=sh.fill)
        else:
            w = max(sh.width * k, 1)
            pts = list(zip(c[::2], c[1::2]))
            d.line(pts, fill=sh.fill, width=round(w))
            r = w / 2
            for x, y in pts:  # uniones y extremos redondeados
                d.ellipse((x - r, y - r, x + r, y + r), fill=sh.fill)
    return img.resize((size, size), Image.LANCZOS)


def to_svg(asleep: bool = False) -> str:
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="200" height="200">']
    for sh in shapes(asleep):
        c = sh.coords
        if sh.kind == "oval":
            cx, cy, rx, ry = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2, (c[2] - c[0]) / 2, (c[3] - c[1]) / 2
            out.append(f'  <ellipse cx="{cx:g}" cy="{cy:g}" rx="{rx:g}" ry="{ry:g}" fill="{sh.fill}"/>')
        else:
            pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in zip(c[::2], c[1::2]))
            if sh.kind == "polygon":
                out.append(f'  <polygon points="{pts}" fill="{sh.fill}"/>')
            else:
                out.append(
                    f'  <polyline points="{pts}" fill="none" stroke="{sh.fill}" '
                    f'stroke-width="{sh.width:g}" stroke-linecap="round" stroke-linejoin="round"/>'
                )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def b64png(img: Image.Image) -> str:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    (ROOT / "assets").mkdir(exist_ok=True)
    (ROOT / "assets" / "mascota.svg").write_text(to_svg(), encoding="utf-8")
    render(512).save(ROOT / "assets" / "mascota.png")
    render(512, asleep=True).save(ROOT / "assets" / "mascota-durmiendo.png")
    render(256, background=ICON_BG).save(ROOT / "packaging" / "osleepy.png")

    cat_px = 150
    lines = [
        '"""Imágenes de la mascota en PNG/base64.',
        "",
        "GENERADO por tools/render_assets.py. No editar a mano.",
        '"""',
        "",
        f"CAT_SIZE = {cat_px}",
        f'CAT_AWAKE = "{b64png(render(cat_px))}"',
        f'CAT_ASLEEP = "{b64png(render(cat_px, asleep=True))}"',
        f'ICON = "{b64png(render(64, background=ICON_BG))}"',
        "",
    ]
    (ROOT / "osleepy" / "images.py").write_text("\n".join(lines), encoding="utf-8")

    res = ROOT / "android" / "app" / "src" / "main" / "res"
    (res / "drawable-nodpi").mkdir(parents=True, exist_ok=True)
    render(480).save(res / "drawable-nodpi" / "cat_awake.png", optimize=True)
    render(480, asleep=True).save(res / "drawable-nodpi" / "cat_asleep.png", optimize=True)
    for density, px in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
        folder = res / f"mipmap-{density}"
        folder.mkdir(exist_ok=True)
        render(px, background=ICON_BG).save(folder / "ic_launcher.png", optimize=True)
    print("Imágenes generadas.")


if __name__ == "__main__":
    main()
