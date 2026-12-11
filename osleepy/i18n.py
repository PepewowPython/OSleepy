"""Traducciones de OSleepy (español e inglés) y detección del idioma del sistema."""

from __future__ import annotations

import locale
import os
from typing import Callable, Mapping

SUPPORTED = ("es", "en")
FALLBACK = "en"  # idioma si el del sistema no está soportado
LANGUAGE_NAMES = {"es": "ES", "en": "EN"}

TRANSLATIONS: dict[str, dict[str, str]] = {
    "es": {
        "app.subtitle": "apaga o suspende tu equipo a su hora",
        "title.dry_run": "(simulación)",
        "footer.dry_run": "modo simulación",
        "action.poweroff": "Apagar",
        "action.suspend": "Suspender",
        "mode.duration": "Dentro de",
        "mode.clock": "A las",
        "hint.duration": "minutos o formato 45m · 1h30m",
        "hint.clock": "hora en formato 24 h · HH:MM",
        "button.schedule.poweroff": "Programar apagado",
        "button.schedule.suspend": "Programar suspensión",
        "button.cancel": "Cancelar",
        "button.snooze": "+5 min",
        "info.at.poweroff": "se apagará a las {time}{day}",
        "info.at.suspend": "se suspenderá a las {time}{day}",
        "info.tomorrow": " (mañana)",
        "warn.poweroff": "Se apagará en breve · Esc para cancelar",
        "warn.suspend": "Se suspenderá en breve · Esc para cancelar",
        "notice.cancelled": "Cancelado.",
        "notice.dry_run.poweroff": "Simulación: aquí se habría apagado el equipo.",
        "notice.dry_run.suspend": "Simulación: aquí se habría suspendido el equipo.",
        "notice.resumed": "El equipo se suspendió a las {time}.",
        "close.body": "Hay una acción programada. Si cierras OSleepy, se cancelará.\n\n¿Cerrar de todos modos?",
        "error.bad_duration": "Duración no válida. Ejemplos: 90, 45m, 1h, 1h30m.",
        "error.bad_clock": "Hora no válida. Usa el formato HH:MM, por ejemplo 23:30.",
        "error.clock_range": "Hora fuera de rango.",
        "error.too_soon": "Programa la acción con al menos 10 segundos de antelación.",
        "error.too_far": "No se puede programar a más de 24 horas.",
        "error.not_active": "No hay ninguna acción programada.",
        "error.unknown_action": "Acción no permitida.",
        "error.missing_systemctl": "No se encontró 'systemctl'. OSleepy necesita systemd.",
        "error.missing_shutdown": "No se encontró 'shutdown.exe' en Windows.",
        "error.command_failed": "El sistema rechazó la acción (código {code}). Comprueba que tu sesión esté activa.",
        "error.timeout": "El sistema no respondió a tiempo.",
        "error.suspend_failed": "Windows no pudo suspender el equipo.",
        "cli.description": "Programa el apagado o la suspensión de tu equipo.",
        "cli.dry_run": "simula la acción: muestra el aviso pero NO apaga ni suspende",
        "cli.lang": "idioma de la interfaz (por defecto, el del sistema)",
        "cli.no_tk": "Falta Tkinter. En Ubuntu/Debian instala: sudo apt install python3-tk",
        "cli.no_update_check": "no buscar versiones nuevas al abrir",
        "update.check": "buscar actualizaciones",
        "update.checking": "buscando…",
        "update.latest": "tienes la última versión",
        "update.error": "no se pudo comprobar",
        "update.available": "Nueva versión {version} · descargar",
    },
    "en": {
        "app.subtitle": "shut down or sleep your computer on time",
        "title.dry_run": "(simulation)",
        "footer.dry_run": "simulation mode",
        "action.poweroff": "Shut down",
        "action.suspend": "Sleep",
        "mode.duration": "In",
        "mode.clock": "At",
        "hint.duration": "minutes or 45m · 1h30m",
        "hint.clock": "24-hour time · HH:MM",
        "button.schedule.poweroff": "Schedule shutdown",
        "button.schedule.suspend": "Schedule sleep",
        "button.cancel": "Cancel",
        "button.snooze": "+5 min",
        "info.at.poweroff": "shutting down at {time}{day}",
        "info.at.suspend": "going to sleep at {time}{day}",
        "info.tomorrow": " (tomorrow)",
        "warn.poweroff": "Shutting down soon · Esc to cancel",
        "warn.suspend": "Going to sleep soon · Esc to cancel",
        "notice.cancelled": "Cancelled.",
        "notice.dry_run.poweroff": "Simulation: the computer would have shut down now.",
        "notice.dry_run.suspend": "Simulation: the computer would have gone to sleep now.",
        "notice.resumed": "The computer went to sleep at {time}.",
        "close.body": "An action is scheduled. If you close OSleepy, it will be cancelled.\n\nClose anyway?",
        "error.bad_duration": "Invalid duration. Examples: 90, 45m, 1h, 1h30m.",
        "error.bad_clock": "Invalid time. Use the HH:MM format, for example 23:30.",
        "error.clock_range": "Time out of range.",
        "error.too_soon": "Schedule the action at least 10 seconds ahead.",
        "error.too_far": "You can't schedule more than 24 hours ahead.",
        "error.not_active": "Nothing is scheduled.",
        "error.unknown_action": "Action not allowed.",
        "error.missing_systemctl": "'systemctl' was not found. OSleepy needs systemd.",
        "error.missing_shutdown": "'shutdown.exe' was not found on Windows.",
        "error.command_failed": "The system refused the action (code {code}). Check that your session is active.",
        "error.timeout": "The system did not respond in time.",
        "error.suspend_failed": "Windows could not put the computer to sleep.",
        "cli.description": "Schedule your computer to shut down or sleep.",
        "cli.dry_run": "simulate the action: show the warning but do NOT shut down or sleep",
        "cli.lang": "interface language (defaults to the system language)",
        "cli.no_tk": "Tkinter is missing. On Ubuntu/Debian install: sudo apt install python3-tk",
        "cli.no_update_check": "don't check for new versions on startup",
        "update.check": "check for updates",
        "update.checking": "checking…",
        "update.latest": "you're up to date",
        "update.error": "couldn't check",
        "update.available": "New version {version} · download",
    },
}

_WINDOWS_NAMES = {"spanish": "es", "english": "en"}


def _code_from(value: str | None) -> str | None:
    if not value:
        return None
    first = value.split(":")[0].strip().lower()
    for name, code in _WINDOWS_NAMES.items():  # p. ej. "Spanish_Spain" en Windows
        if first.startswith(name):
            return code
    code = first[:2]
    return code if code in SUPPORTED else None


def detect_language(
    environ: Mapping[str, str] = os.environ,
    getlocale: Callable[[], tuple[str | None, str | None]] = locale.getlocale,
) -> str:
    """Idioma del sistema si está soportado; si no, inglés."""
    for var in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG"):
        value = environ.get(var)
        if value and value not in ("C", "POSIX", "C.UTF-8"):
            return _code_from(value) or FALLBACK
    try:
        return _code_from(getlocale()[0]) or FALLBACK
    except (ValueError, TypeError):
        return FALLBACK


class Translator:
    def __init__(self, lang: str | None = None) -> None:
        self.lang = lang if lang in SUPPORTED else detect_language()

    def set(self, lang: str) -> None:
        if lang not in SUPPORTED:
            raise ValueError(lang)
        self.lang = lang

    def t(self, key: str, **params: object) -> str:
        text = TRANSLATIONS[self.lang].get(key) or TRANSLATIONS[FALLBACK].get(key) or key
        return text.format(**params) if params else text
