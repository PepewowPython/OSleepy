"""Genera las imágenes de la mascota a partir de tools/mascot_shapes.py.

Uso (desde la raíz del repo, requiere Pillow):  python3 tools/render_assets.py

Crea:
- assets/mascota.svg, assets/mascota.png, assets/mascota-durmiendo.png
- assets/logo.svg, assets/logo.png (logo: busto del gatito)
- packaging/icons/hicolor/* (iconos de Linux en 9 tamaños + SVG)
- packaging/osleepy.ico (icono de Windows con 7 tamaños)
- osleepy/images.py (mascota e iconos de ventana en base64; la app no lee archivos)
- android/app/src/main/res: mascota, icono adaptativo, redondo, monocromo y de notificación
"""

from __future__ import annotations

import base64
import io
import pathlib
import sys

from PIL import Image, ImageChops, ImageDraw

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from mascot_shapes import (  # noqa: E402
    LOGO_BG, LOGO_HOLE_FILLS, LOGO_SILHOUETTE_FILLS, Shape, logo_shapes, shapes,
)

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


def _paint(d: ImageDraw.ImageDraw, items: list[Shape], k: float, dx: float, dy: float,
           fill_override: dict | None = None) -> None:
    for sh in items:
        fill = (fill_override or {}).get(sh.fill, sh.fill)
        if fill is None:
            continue
        c = [v * k + (dx if i % 2 == 0 else dy) for i, v in enumerate(sh.coords)]
        if sh.kind == "oval":
            d.ellipse(c, fill=fill)
        elif sh.kind == "polygon":
            d.polygon(c, fill=fill)
        else:
            w = max(sh.width * k, 1)
            pts = list(zip(c[::2], c[1::2]))
            d.line(pts, fill=fill, width=round(w))
            r = w / 2
            for x, y in pts:
                d.ellipse((x - r, y - r, x + r, y + r), fill=fill)


def _mask(big: int, shape: str) -> Image.Image:
    mask = Image.new("L", (big, big), 0)
    md = ImageDraw.Draw(mask)
    if shape == "circle":
        md.ellipse((0, 0, big - 1, big - 1), fill=255)
    else:  # cuadrado redondeado, como los iconos de Linux, Windows y Android
        md.rounded_rectangle((0, 0, big - 1, big - 1), radius=round(big * 0.22), fill=255)
    return mask


def render_logo(size: int, shape: str = "rounded", small: bool | None = None) -> Image.Image:
    """Logo completo: fondo + busto, recortado con la forma del icono."""
    small = size <= 32 if small is None else small
    big = size * SS
    img = Image.new("RGBA", (big, big), LOGO_BG)
    _paint(ImageDraw.Draw(img), logo_shapes(small), big / 200, 0, 0)
    img.putalpha(_mask(big, shape))
    return img.resize((size, size), Image.LANCZOS)


# Icono adaptativo de Android: lienzo de 108 dp con zona segura central de 66 dp.
_ADAPTIVE_SCALE, _ADAPTIVE_DX, _ADAPTIVE_DY = 0.46, 8.0, 17.2  # en unidades de 108


def render_adaptive(size: int, monochrome: bool = False) -> Image.Image:
    big = size * SS
    unit = big / 108
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = _ADAPTIVE_SCALE * unit
    dx, dy = _ADAPTIVE_DX * unit, _ADAPTIVE_DY * unit
    items = logo_shapes(small=False)
    if monochrome:  # silueta blanca con ojos y nariz huecos
        sil = [sh for sh in items if sh.fill in LOGO_SILHOUETTE_FILLS]
        holes = [sh for sh in items if sh.fill in LOGO_HOLE_FILLS]
        _paint(d, sil, k, dx, dy, {f: "white" for f in LOGO_SILHOUETTE_FILLS})
        _paint(d, holes, k, dx, dy, {f: (0, 0, 0, 0) for f in LOGO_HOLE_FILLS})
    else:
        _paint(d, items, k, dx, dy)
    return img.resize((size, size), Image.LANCZOS)


def logo_svg() -> str:
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="256" height="256">',
           '  <defs><clipPath id="icon"><rect width="200" height="200" rx="44"/></clipPath></defs>',
           f'  <g clip-path="url(#icon)">', f'  <rect width="200" height="200" fill="{LOGO_BG}"/>']
    out += _svg_items(logo_shapes())
    out += ["  </g>", "</svg>"]
    return "\n".join(out) + "\n"


def _svg_items(items: list[Shape]) -> list[str]:
    out = []
    for sh in items:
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
    return out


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


LINUX_SIZES = (16, 22, 24, 32, 48, 64, 128, 256, 512)
WINDOWS_SIZES = (256, 128, 64, 48, 32, 24, 16)
WINDOW_ICON_SIZES = (16, 32, 48, 64, 128, 256)
ANDROID_DENSITIES = {"mdpi": 1.0, "hdpi": 1.5, "xhdpi": 2.0, "xxhdpi": 3.0, "xxxhdpi": 4.0}


def render_notification(size: int) -> Image.Image:
    """Silueta blanca del logo para la barra de estado de Android."""
    big = size * SS
    img = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    items = logo_shapes(small=True)
    k = big / 200
    sil = [sh for sh in items if sh.fill in LOGO_SILHOUETTE_FILLS]
    holes = [sh for sh in items if sh.fill in LOGO_HOLE_FILLS]
    _paint(d, sil, k, 0, 0, {f: "white" for f in LOGO_SILHOUETTE_FILLS})
    _paint(d, holes, k, 0, 0, {f: (0, 0, 0, 0) for f in LOGO_HOLE_FILLS})
    return img.resize((size, size), Image.LANCZOS)


def main() -> None:
    assets = ROOT / "assets"
    packaging = ROOT / "packaging"
    assets.mkdir(exist_ok=True)

    # Mascota
    (assets / "mascota.svg").write_text(to_svg(), encoding="utf-8")
    render(512).save(assets / "mascota.png")
    render(512, asleep=True).save(assets / "mascota-durmiendo.png")

    # Logo
    (assets / "logo.svg").write_text(logo_svg(), encoding="utf-8")
    render_logo(512).save(assets / "logo.png")

    # Linux: tema de iconos hicolor (PNG en cada tamaño + SVG escalable)
    hicolor = packaging / "icons" / "hicolor"
    for px in LINUX_SIZES:
        folder = hicolor / f"{px}x{px}" / "apps"
        folder.mkdir(parents=True, exist_ok=True)
        render_logo(px).save(folder / "osleepy.png", optimize=True)
    (hicolor / "scalable" / "apps").mkdir(parents=True, exist_ok=True)
    (hicolor / "scalable" / "apps" / "osleepy.svg").write_text(logo_svg(), encoding="utf-8")

    # Windows: .ico con varios tamaños, cada uno dibujado a su escala
    ico = [render_logo(px) for px in WINDOWS_SIZES]
    ico[0].save(packaging / "osleepy.ico", format="ICO",
                sizes=[(px, px) for px in WINDOWS_SIZES], append_images=ico[1:])

    # App de escritorio: mascota e iconos de ventana incrustados
    cat_px = 150
    icons = ", ".join(f'"{b64png(render_logo(px))}"' for px in WINDOW_ICON_SIZES)
    lines = [
        '"""Imágenes de la mascota y del logo en PNG/base64.',
        "",
        "GENERADO por tools/render_assets.py. No editar a mano.",
        '"""',
        "",
        f"CAT_SIZE = {cat_px}",
        f'CAT_AWAKE = "{b64png(render(cat_px))}"',
        f'CAT_ASLEEP = "{b64png(render(cat_px, asleep=True))}"',
        f"ICON_SIZES = {WINDOW_ICON_SIZES}",
        f"ICONS = ({icons})",
        "",
    ]
    (ROOT / "osleepy" / "images.py").write_text("\n".join(lines), encoding="utf-8")

    # Android
    res = ROOT / "android" / "app" / "src" / "main" / "res"
    (res / "drawable-nodpi").mkdir(parents=True, exist_ok=True)
    render(480).save(res / "drawable-nodpi" / "cat_awake.png", optimize=True)
    render(480, asleep=True).save(res / "drawable-nodpi" / "cat_asleep.png", optimize=True)
    for density, factor in ANDROID_DENSITIES.items():
        mipmap = res / f"mipmap-{density}"
        mipmap.mkdir(exist_ok=True)
        render_logo(round(48 * factor)).save(mipmap / "ic_launcher.png", optimize=True)
        render_logo(round(48 * factor), shape="circle").save(mipmap / "ic_launcher_round.png", optimize=True)
        render_adaptive(round(108 * factor)).save(mipmap / "ic_launcher_foreground.png", optimize=True)
        render_adaptive(round(108 * factor), monochrome=True).save(
            mipmap / "ic_launcher_monochrome.png", optimize=True)
        drawable = res / f"drawable-{density}"
        drawable.mkdir(exist_ok=True)
        render_notification(round(24 * factor)).save(drawable / "ic_notification.png", optimize=True)
    print("Imágenes generadas.")


if __name__ == "__main__":
    main()
