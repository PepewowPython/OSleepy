"""Comprobación de versiones nuevas en GitHub Releases.

Revisión de seguridad (ver docs/SEGURIDAD.md):
- Única conexión de red de OSleepy: una petición GET de solo lectura a una URL fija de la
  API de GitHub de este repositorio. No se envían datos personales ni identificadores.
- Nunca se descarga ni se ejecuta nada: si hay una versión nueva, solo se abre en el
  navegador la página de la release, tras comprobar que pertenece a este repositorio.
- Se puede desactivar la comprobación automática con `--no-update-check`.
"""

from __future__ import annotations

import json
import re
import urllib.request
import webbrowser
from dataclasses import dataclass
from typing import Callable

REPO = "PepewowPython/OSleepy"
API_URL = f"https://api.github.com/repos/{REPO}/releases?per_page=20"
RELEASES_PAGE = f"https://github.com/{REPO}/releases"
TIMEOUT_S = 8
MAX_BYTES = 1_000_000

_VERSION_RE = re.compile(r"^v?(\d+)\.(\d+)(?:\.(\d+))?(?:(a|b|rc)(\d+))?$")
_STAGES = {"a": 0, "b": 1, "rc": 2, None: 3}  # alfa < beta < rc < final


class UpdateError(RuntimeError):
    """No se pudo comprobar. `code` es una clave de traducción (update.error)."""

    def __init__(self, code: str = "error") -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True)
class Update:
    version: str
    url: str


def parse_version(text: str) -> tuple[int, int, int, int, int] | None:
    """'0.1.0b4' -> (0, 1, 0, 1, 4). Devuelve None si no es una versión válida."""
    match = _VERSION_RE.match((text or "").strip())
    if not match:
        return None
    major, minor, patch, stage, number = match.groups()
    return int(major), int(minor), int(patch or 0), _STAGES[stage], int(number or 0)


def safe_release_url(url: object) -> str:
    """Solo se abren páginas de releases de este repositorio."""
    if isinstance(url, str) and url.startswith(RELEASES_PAGE + "/") and " " not in url:
        return url
    return RELEASES_PAGE


def select_update(releases: object, current: str) -> Update | None:
    """Elige la release más reciente (incluidas betas) si es más nueva que `current`."""
    current_key = parse_version(current)
    if current_key is None or not isinstance(releases, list):
        return None
    best: tuple[tuple, Update] | None = None
    for release in releases:
        if not isinstance(release, dict) or release.get("draft"):
            continue
        tag = release.get("tag_name")
        key = parse_version(tag) if isinstance(tag, str) else None
        if key is None:
            continue
        if best is None or key > best[0]:
            best = (key, Update(tag.lstrip("v"), safe_release_url(release.get("html_url"))))
    if best and best[0] > current_key:
        return best[1]
    return None


def fetch_releases(opener: Callable = urllib.request.urlopen) -> list:
    request = urllib.request.Request(
        API_URL,
        headers={"Accept": "application/vnd.github+json", "User-Agent": "OSleepy-update-check"},
    )
    try:
        with opener(request, timeout=TIMEOUT_S) as response:
            body = response.read(MAX_BYTES + 1)
    except OSError as exc:  # incluye URLError, HTTPError y tiempo agotado
        raise UpdateError() from exc
    if len(body) > MAX_BYTES:
        raise UpdateError()
    try:
        data = json.loads(body.decode("utf-8"))
    except ValueError as exc:
        raise UpdateError() from exc
    if not isinstance(data, list):
        raise UpdateError()
    return data


def check_for_update(current: str, fetch: Callable[[], list] = fetch_releases) -> Update | None:
    return select_update(fetch(), current)


def open_release_page(url: str, opener: Callable[[str], object] = webbrowser.open) -> None:
    opener(safe_release_url(url))
