"""Lógica pura del temporizador de apagado.

Este módulo NO ejecuta comandos ni toca el sistema: solo interpreta la hora
introducida por el usuario y guarda el estado del temporizador. Así es fácil
de probar y de auditar.
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta

# Límites de seguridad: evitan apagados inmediatos por error (< 10 s)
# y programaciones absurdamente lejanas (> 24 h).
MIN_DELAY = timedelta(seconds=10)
MAX_DELAY = timedelta(hours=24)

# Acepta: "90" (minutos), "45m", "1h", "1h30m", "1h 30m".
_DURATION_RE = re.compile(
    r"^\s*(?:(\d{1,2})\s*h\s*)?(?:(\d{1,4})\s*m?)?\s*$", re.IGNORECASE
)
# Acepta: "HH:MM" en formato de 24 horas.
_CLOCK_RE = re.compile(r"^\s*(\d{1,2}):(\d{2})\s*$")


class ScheduleError(ValueError):
    """La entrada no es válida o está fuera de los límites.

    `code` es una clave de traducción (ver osleepy/i18n.py: error.<code>).
    """

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _check_delay(delay: timedelta) -> None:
    if delay < MIN_DELAY:
        raise ScheduleError("too_soon")
    if delay > MAX_DELAY:
        raise ScheduleError("too_far")


def parse_duration(text: str) -> timedelta:
    """Convierte un texto como '90', '45m', '1h' o '1h30m' en un intervalo."""
    match = _DURATION_RE.match(text or "")
    if not match or (match.group(1) is None and match.group(2) is None):
        raise ScheduleError("bad_duration")
    delay = timedelta(hours=int(match.group(1) or 0), minutes=int(match.group(2) or 0))
    _check_delay(delay)
    return delay


def parse_clock(text: str, now: datetime) -> datetime:
    """Convierte 'HH:MM' en la próxima fecha/hora con esa marca.

    Si la hora ya pasó hoy, se usa mañana a esa misma hora.
    """
    match = _CLOCK_RE.match(text or "")
    if not match:
        raise ScheduleError("bad_clock")
    hour, minute = int(match.group(1)), int(match.group(2))
    if hour > 23 or minute > 59:
        raise ScheduleError("clock_range")
    target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return target


def format_remaining(delta: timedelta) -> str:
    """Formatea un intervalo como HH:MM:SS."""
    total = max(int(delta.total_seconds()), 0)
    hours, rest = divmod(total, 3600)
    minutes, seconds = divmod(rest, 60)
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


class ShutdownTimer:
    """Estado de una única acción programada (como mucho una a la vez)."""

    def __init__(self) -> None:
        self._target: datetime | None = None

    @property
    def target(self) -> datetime | None:
        return self._target

    @property
    def is_active(self) -> bool:
        return self._target is not None

    def schedule(self, target: datetime, now: datetime) -> None:
        """Programa el apagado en `target`. Sustituye cualquier programación previa."""
        _check_delay(target - now)
        self._target = target

    def postpone(self, delta: timedelta, now: datetime) -> None:
        """Retrasa la acción programada `delta` (p. ej. el botón «+5 min»)."""
        if self._target is None:
            raise ScheduleError("not_active")
        new_target = max(self._target, now) + delta
        if new_target - now > MAX_DELAY:
            raise ScheduleError("too_far")
        self._target = new_target

    def cancel(self) -> None:
        self._target = None

    def remaining(self, now: datetime) -> timedelta | None:
        if self._target is None:
            return None
        return max(self._target - now, timedelta(0))

    def is_due(self, now: datetime) -> bool:
        return self._target is not None and now >= self._target
