#!/usr/bin/env bash
# Instala el paquete .deb de OSleepy.
#
# apt lee los paquetes locales con su usuario sin privilegios "_apt". Si el .deb está
# dentro de tu carpeta personal (permisos 750), apt no puede leerlo y muestra:
#   "Notice: Download is performed unsandboxed as root ... couldn't be accessed by user '_apt'"
# Para evitarlo, este script copia el paquete a una carpeta temporal legible y lo
# instala desde allí.
#
# Uso: bash packaging/install_deb.sh [ruta/al/paquete.deb]
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEB="${1:-$(ls -t "$ROOT"/dist/osleepy_*_all.deb 2>/dev/null | head -n 1)}"
if [ -z "$DEB" ] || [ ! -f "$DEB" ]; then
    echo "No se encontró el paquete. Ejecuta antes: bash packaging/build_deb.sh" >&2
    exit 1
fi

TMP="$(mktemp -d /tmp/osleepy-install.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT
cp "$DEB" "$TMP/"
chmod 755 "$TMP"
chmod 644 "$TMP/$(basename "$DEB")"

sudo apt install -y "$TMP/$(basename "$DEB")"
echo "OSleepy instalado. Búscalo en el menú de aplicaciones o ejecuta: osleepy"
