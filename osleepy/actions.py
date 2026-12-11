"""Las únicas acciones del sistema que realiza OSleepy: apagar o suspender el equipo.

Revisión de seguridad (ver docs/SEGURIDAD.md):
- Lista blanca cerrada: solo "poweroff" y "suspend" (`ALLOWED_ACTIONS`).
- Comandos con argumentos fijos; ningún dato del usuario llega a la línea de comandos.
- Se usa una lista de argumentos con shell=False: no hay intérprete de shell.
- El ejecutable se localiza con shutil.which y se usa su ruta absoluta.
- La suspensión en Windows usa la API SetSuspendState (powrprof.dll), sin procesos externos.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
from typing import Callable, Sequence

ALLOWED_ACTIONS: tuple[str, ...] = ("poweroff", "suspend")

# Argumentos fijos. No se aceptan argumentos externos.
LINUX_ARGS: dict[str, tuple[str, ...]] = {
    "poweroff": ("poweroff",),   # systemctl poweroff
    "suspend": ("suspend",),     # systemctl suspend
}
POWEROFF_ARGS = LINUX_ARGS["poweroff"]
WINDOWS_SHUTDOWN_ARGS: tuple[str, ...] = ("/s", "/t", "0")  # shutdown /s /t 0
COMMAND_TIMEOUT_S = 60


class ActionError(RuntimeError):
    """No se pudo ejecutar la acción. `code` es una clave de traducción (error.<code>)."""

    def __init__(self, code: str, /, **params: object) -> None:
        super().__init__(code)
        self.code = code
        self.params = params


def _check_action(action: str) -> None:
    if action not in ALLOWED_ACTIONS:
        raise ActionError("unknown_action")


def build_command(
    action: str,
    which: Callable[[str], str | None] = shutil.which,
    platform: str = sys.platform,
) -> list[str]:
    """Devuelve la lista exacta de argumentos que se ejecutará para `action`."""
    _check_action(action)
    if platform == "win32":
        if action != "poweroff":
            raise ActionError("unknown_action")  # la suspensión en Windows no usa comandos
        executable = which("shutdown")
        if not executable:
            raise ActionError("missing_shutdown")
        return [executable, *WINDOWS_SHUTDOWN_ARGS]
    executable = which("systemctl")
    if not executable:
        raise ActionError("missing_systemctl")
    return [executable, *LINUX_ARGS[action]]


def _windows_suspend() -> None:  # pragma: no cover - solo en Windows
    import ctypes

    # SetSuspendState(hibernate=False, force=True, wakeup_events_disabled=False)
    if not ctypes.WinDLL("powrprof").SetSuspendState(False, True, False):
        raise ActionError("suspend_failed")


def perform(
    action: str,
    runner: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    which: Callable[[str], str | None] = shutil.which,
    platform: str = sys.platform,
    windows_suspend: Callable[[], None] = _windows_suspend,
) -> None:
    """Ejecuta una acción permitida: "poweroff" (apagar) o "suspend" (suspender)."""
    _check_action(action)
    if platform == "win32" and action == "suspend":
        windows_suspend()
        return
    command: Sequence[str] = build_command(action, which, platform)
    try:
        runner(list(command), check=True, shell=False, timeout=COMMAND_TIMEOUT_S)
    except subprocess.CalledProcessError as exc:
        raise ActionError("command_failed", code=exc.returncode) from exc
    except subprocess.TimeoutExpired as exc:
        raise ActionError("timeout") from exc


def power_off(**kwargs) -> None:
    perform("poweroff", **kwargs)


def suspend(**kwargs) -> None:
    perform("suspend", **kwargs)
