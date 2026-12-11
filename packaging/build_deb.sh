#!/usr/bin/env bash
# Construye dist/osleepy_<version>_all.deb a partir del código fuente.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
VERSION="$(python3 -c 'import re,pathlib; print(re.search(r"__version__ = \"(.+)\"", pathlib.Path("'"$ROOT"'/osleepy/__init__.py").read_text()).group(1))')"
# Versión Debian: 0.1.0b1 -> 0.1.0~b1 (las betas van antes que la versión final).
DEB_VERSION="$(echo "$VERSION" | sed -E 's/b([0-9]+)$/~b\1/')"
PKG="$(mktemp -d)/osleepy_${DEB_VERSION}_all"

install -d "$PKG/DEBIAN" "$PKG/usr/bin" "$PKG/usr/lib/osleepy" \
           "$PKG/usr/share/applications" "$PKG/usr/share/doc/osleepy" \
           "$PKG/usr/share/icons"

cp -r "$ROOT/osleepy" "$PKG/usr/lib/osleepy/"
find "$PKG/usr/lib/osleepy" -name '__pycache__' -type d -exec rm -rf {} +
install -m 755 "$ROOT/packaging/osleepy.sh" "$PKG/usr/bin/osleepy"
install -m 644 "$ROOT/packaging/osleepy.desktop" "$PKG/usr/share/applications/osleepy.desktop"
# Logo en todos los tamaños del tema hicolor (16 px … 512 px y SVG)
cp -r "$ROOT/packaging/icons/hicolor" "$PKG/usr/share/icons/"
find "$PKG/usr/share/icons" -type d -exec chmod 755 {} + && find "$PKG/usr/share/icons" -type f -exec chmod 644 {} +
install -m 644 "$ROOT"/README.md "$ROOT"/README.en.md "$ROOT"/LICENSE "$ROOT"/CHANGELOG.md "$ROOT"/docs/*.md "$PKG/usr/share/doc/osleepy/"
sed "s/@VERSION@/$DEB_VERSION/" "$ROOT/packaging/debian/control" > "$PKG/DEBIAN/control"

install -d "$ROOT/dist"
dpkg-deb --root-owner-group --build "$PKG" "$ROOT/dist/osleepy_${DEB_VERSION}_all.deb"
echo "Creado: $ROOT/dist/osleepy_${DEB_VERSION}_all.deb"
