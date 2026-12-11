"""La única acción del sistema que realiza OSleepy: apagar el equipo.

Revisión de seguridad (ver docs/SEGURIDAD.md):
- El único comando que se ejecuta es `systemctl poweroff`.
- Ningún dato introducido por el usuario llega a la línea de comandos.
- Se usa una lista de argumentos con shell=False: no hay intérprete de shell.
- El ejecutable se localiza con shutil.which y se usa su ruta absoluta.
"""

from __future__ import annotations

import shutil
import subprocess
from typing import Callable, Sequence

# Argumentos fijos. No se aceptan argumentos externos.
POWEROFF_ARGS: tuple[str, ...] = ("poweroff",)
COMMAND_TIMEOUT_S = 60


class ActionError(RuntimeError):
    """No se pudo ejecutar el apagado."""


def build_poweroff_command(which: Callable[[str], str | None] = shutil.which) -> list[str]:
    """Devuelve la lista exacta de argumentos que se ejecutará."""
    executable = which("systemctl")
    if not executable:
        raise ActionError("No se encontró 'systemctl'. OSleepy necesita systemd.")
    return [executable, *POWEROFF_ARGS]


def power_off(
    runner: Callable[..., subprocess.CompletedProcess] = subprocess.run,
    which: Callable[[str], str | None] = shutil.which,
) -> None:
    """Apaga el equipo mediante systemd (requiere sesión activa de escritorio)."""
    command: Sequence[str] = build_poweroff_command(which)
    try:
        runner(list(command), check=True, shell=False, timeout=COMMAND_TIMEOUT_S)
    except subprocess.CalledProcessError as exc:
        raise ActionError(
            f"systemctl poweroff falló (código {exc.returncode}). "
            "Comprueba que tu sesión esté activa."
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise ActionError("systemctl poweroff no respondió a tiempo.") from exc
