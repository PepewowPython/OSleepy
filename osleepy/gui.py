"""Interfaz gráfica (Tkinter) de OSleepy."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import messagebox, ttk
from typing import Callable

from . import __version__, actions, core

WARNING_SECONDS = 60
TICK_MS = 500


class OSleepyApp:
    """Ventana principal. Solo permite programar, ver y cancelar un apagado."""

    def __init__(
        self,
        root: tk.Tk,
        *,
        dry_run: bool = False,
        power_off: Callable[[], None] = actions.power_off,
        clock: Callable[[], datetime] = datetime.now,
    ) -> None:
        self.root = root
        self.dry_run = dry_run
        self._power_off = power_off
        self._clock = clock
        self.timer = core.ShutdownTimer()

        title = f"OSleepy {__version__}"
        root.title(title + (" (simulación)" if dry_run else ""))
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self._on_close)

        frame = ttk.Frame(root, padding=16)
        frame.grid(sticky="nsew")

        self.mode = tk.StringVar(value="duration")
        ttk.Radiobutton(
            frame, text="Dentro de", variable=self.mode, value="duration"
        ).grid(row=0, column=0, sticky="w")
        self.duration_entry = ttk.Entry(frame, width=12)
        self.duration_entry.insert(0, "30m")
        self.duration_entry.grid(row=0, column=1, padx=8, pady=4)
        ttk.Label(frame, text="(ej.: 90, 45m, 1h30m)").grid(row=0, column=2, sticky="w")

        ttk.Radiobutton(
            frame, text="A las", variable=self.mode, value="clock"
        ).grid(row=1, column=0, sticky="w")
        self.clock_entry = ttk.Entry(frame, width=12)
        self.clock_entry.insert(0, "23:00")
        self.clock_entry.grid(row=1, column=1, padx=8, pady=4)
        ttk.Label(frame, text="(formato HH:MM)").grid(row=1, column=2, sticky="w")

        buttons = ttk.Frame(frame)
        buttons.grid(row=2, column=0, columnspan=3, pady=(12, 8), sticky="ew")
        ttk.Button(buttons, text="Programar apagado", command=self.schedule).pack(side="left")
        ttk.Button(buttons, text="Cancelar", command=self.cancel).pack(side="left", padx=8)

        self.status_var = tk.StringVar()
        self.countdown_var = tk.StringVar()
        ttk.Label(frame, textvariable=self.status_var).grid(row=3, column=0, columnspan=3, sticky="w")
        self.countdown_label = ttk.Label(
            frame, textvariable=self.countdown_var, font=("TkDefaultFont", 18, "bold")
        )
        self.countdown_label.grid(row=4, column=0, columnspan=3, pady=(8, 0))

        self._refresh()
        self.root.after(TICK_MS, self._tick)

    # --- acciones de usuario ---------------------------------------------

    def schedule(self) -> None:
        now = self._clock()
        try:
            if self.mode.get() == "duration":
                target = now + core.parse_duration(self.duration_entry.get())
            else:
                target = core.parse_clock(self.clock_entry.get(), now)
            self.timer.schedule(target, now)
        except core.ScheduleError as exc:
            messagebox.showerror("OSleepy", str(exc), parent=self.root)
            return
        self._refresh(now)

    def cancel(self) -> None:
        self.timer.cancel()
        self._refresh()

    # --- bucle interno ----------------------------------------------------

    def _tick(self) -> None:
        now = self._clock()
        if self.timer.is_due(now):
            self._fire()
        self._refresh(now)
        self.root.after(TICK_MS, self._tick)

    def _fire(self) -> None:
        self.timer.cancel()
        if self.dry_run:
            messagebox.showinfo("OSleepy", "Simulación: aquí se habría apagado el equipo.")
            return
        try:
            self._power_off()
        except actions.ActionError as exc:
            messagebox.showerror("OSleepy", str(exc), parent=self.root)

    def _refresh(self, now: datetime | None = None) -> None:
        if now is None:
            now = self._clock()
        remaining = self.timer.remaining(now)
        if remaining is None:
            self.status_var.set("No hay ningún apagado programado.")
            self.countdown_var.set("")
            self.countdown_label.configure(foreground="")
            return
        target = self.timer.target
        self.status_var.set(f"Apagado previsto: {target:%d/%m/%Y %H:%M:%S}")
        self.countdown_var.set(core.format_remaining(remaining))
        warning = remaining.total_seconds() <= WARNING_SECONDS
        self.countdown_label.configure(foreground="red" if warning else "")
        if warning:
            self.status_var.set("¡El equipo se apagará en breve! Pulsa Cancelar para evitarlo.")

    def _on_close(self) -> None:
        if self.timer.is_active and not messagebox.askyesno(
            "OSleepy",
            "Hay un apagado programado. Si cierras OSleepy, el apagado se cancelará.\n\n"
            "¿Cerrar de todos modos?",
            parent=self.root,
        ):
            return
        self.root.destroy()


def run(dry_run: bool = False) -> None:
    root = tk.Tk()
    OSleepyApp(root, dry_run=dry_run)
    root.mainloop()
