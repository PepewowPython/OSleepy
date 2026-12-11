"""Interfaz gráfica minimalista (Tkinter) de OSleepy, con su mascota."""

from __future__ import annotations

import tkinter as tk
from datetime import datetime
from tkinter import font as tkfont
from tkinter import messagebox
from typing import Callable

from . import __version__, actions, core, images

WARNING_SECONDS = 60
TICK_MS = 250

# Paleta minimalista: fondo cálido, texto grafito y verde de los ojos de la mascota.
BG = "#F4F3EF"
FG = "#2E3033"
MUTED = "#8B8E93"
LINE = "#DEDCD5"
ACCENT = "#5E9C76"
ACCENT_DARK = "#4C8463"
WARN = "#D9644A"

FONT_CANDIDATES = ("Inter", "Cantarell", "Ubuntu", "Segoe UI", "Noto Sans", "DejaVu Sans", "Helvetica")


def _pick_family(root: tk.Misc) -> str:
    available = set(tkfont.families(root))
    for family in FONT_CANDIDATES:
        if family in available:
            return family
    return "TkDefaultFont"


class FlatButton(tk.Label):
    """Botón plano: relleno de color (principal) o solo contorno (secundario)."""

    def __init__(self, master: tk.Misc, text: str, command: Callable[[], None], *,
                 primary: bool, font: tuple) -> None:
        if primary:
            self._colors = {"bg": ACCENT, "fg": "white", "hover_bg": ACCENT_DARK, "hover_fg": "white"}
        else:
            self._colors = {"bg": BG, "fg": MUTED, "hover_bg": BG, "hover_fg": FG}
        super().__init__(
            master, text=text, font=font, cursor="hand2", bd=0, padx=20, pady=10,
            bg=self._colors["bg"], fg=self._colors["fg"],
            highlightthickness=0 if primary else 1, highlightbackground=LINE,
        )
        self._command = command
        self.bind("<Enter>", lambda _e: self.configure(bg=self._colors["hover_bg"], fg=self._colors["hover_fg"]))
        self.bind("<Leave>", lambda _e: self.configure(bg=self._colors["bg"], fg=self._colors["fg"]))
        self.bind("<Button-1>", lambda _e: self._command())


class Segmented(tk.Frame):
    """Selector de dos opciones con una línea bajo la opción activa."""

    def __init__(self, master: tk.Misc, options: list[tuple[str, str]],
                 on_change: Callable[[str], None], *, font: tuple) -> None:
        super().__init__(master, bg=BG)
        self._on_change = on_change
        self._items: dict[str, tuple[tk.Label, tk.Frame]] = {}
        for column, (value, text) in enumerate(options):
            cell = tk.Frame(self, bg=BG)
            cell.grid(row=0, column=column, padx=10)
            label = tk.Label(cell, text=text, font=font, bg=BG, fg=MUTED, cursor="hand2", pady=4)
            label.pack()
            bar = tk.Frame(cell, height=2, bg=BG)
            bar.pack(fill="x")
            label.bind("<Button-1>", lambda _e, v=value: self.select(v))
            self._items[value] = (label, bar)
        self.value = options[0][0]
        self._paint()

    def select(self, value: str) -> None:
        if value != self.value:
            self.value = value
            self._paint()
            self._on_change(value)

    def _paint(self) -> None:
        for value, (label, bar) in self._items.items():
            active = value == self.value
            label.configure(fg=FG if active else MUTED)
            bar.configure(bg=ACCENT if active else BG)


class OSleepyApp:
    """Ventana principal. Solo permite programar, ver y cancelar un apagado."""

    HINTS = {"duration": "minutos o formato 45m · 1h30m", "clock": "hora en formato 24 h · HH:MM"}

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
        self._scheduled_at: datetime | None = None
        self._view: str | None = None
        self._values = {"duration": tk.StringVar(value="30m"), "clock": tk.StringVar(value="23:00")}

        family = _pick_family(root)
        f = lambda size, weight="normal": (family, size, weight)  # noqa: E731

        root.title("OSleepy" + (" (simulación)" if dry_run else ""))
        root.configure(bg=BG)
        root.geometry("340x520")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._img_awake = tk.PhotoImage(master=root, data=images.CAT_AWAKE, format="png")
        self._img_asleep = tk.PhotoImage(master=root, data=images.CAT_ASLEEP, format="png")
        self._img_icon = tk.PhotoImage(master=root, data=images.ICON, format="png")
        root.iconphoto(True, self._img_icon)

        footer_text = f"v{__version__}" + (" · modo simulación" if dry_run else "")
        tk.Label(root, text=footer_text, font=f(8), bg=BG, fg=MUTED).pack(side="bottom", pady=10)

        # Mascota: despierta sin apagado programado; dormida mientras espera.
        self.cat = tk.Canvas(root, width=220, height=170, bg=BG, highlightthickness=0)
        self.cat.pack(pady=(26, 0))
        self._cat_item = self.cat.create_image(110, 88, image=self._img_awake)
        self._zzz = [
            self.cat.create_text(172, 40, text="z", font=f(13, "bold"), fill=MUTED, state="hidden"),
            self.cat.create_text(186, 22, text="z", font=f(10, "bold"), fill=MUTED, state="hidden"),
        ]

        tk.Label(root, text="OSleepy", font=f(18, "bold"), bg=BG, fg=FG).pack(pady=(6, 0))
        tk.Label(root, text="programa el apagado de tu equipo", font=f(10), bg=BG, fg=MUTED).pack()

        # --- Vista de programación -------------------------------------------
        self.setup = tk.Frame(root, bg=BG)
        self.mode = Segmented(self.setup, [("duration", "Dentro de"), ("clock", "A las")],
                              self._on_mode, font=f(11))
        self.mode.pack(pady=(22, 10))
        self.entry = tk.Entry(
            self.setup, textvariable=self._values["duration"], font=f(28), width=8, justify="center",
            relief="flat", bd=0, bg=BG, fg=FG, insertbackground=FG, highlightthickness=0,
        )
        self.entry.pack()
        self._underline = tk.Frame(self.setup, height=2, width=180, bg=LINE)
        self._underline.pack(pady=(2, 6))
        self.entry.bind("<FocusIn>", lambda _e: self._underline.configure(bg=ACCENT))
        self.entry.bind("<FocusOut>", lambda _e: self._underline.configure(bg=LINE))
        self.hint = tk.Label(self.setup, text=self.HINTS["duration"], font=f(9), bg=BG, fg=MUTED)
        self.hint.pack()
        FlatButton(self.setup, "Programar apagado", self.schedule, primary=True, font=f(11, "bold")).pack(
            pady=(20, 8))
        self.notice = tk.Label(self.setup, text="", font=f(9), bg=BG, fg=WARN, wraplength=280)
        self.notice.pack()

        # --- Vista de cuenta atrás -------------------------------------------
        self.running = tk.Frame(root, bg=BG)
        self.countdown = tk.Label(self.running, text="", font=f(40), bg=BG, fg=FG)
        self.countdown.pack(pady=(26, 6))
        self.progress = tk.Canvas(self.running, width=220, height=4, bg=LINE, highlightthickness=0)
        self.progress.pack()
        self._bar = self.progress.create_rectangle(0, 0, 220, 4, fill=ACCENT, width=0)
        self.info = tk.Label(self.running, text="", font=f(10), bg=BG, fg=MUTED)
        self.info.pack(pady=(10, 18))
        FlatButton(self.running, "Cancelar", self.cancel, primary=False, font=f(11)).pack()

        root.bind("<Return>", lambda _e: None if self.timer.is_active else self.schedule())
        root.bind("<Escape>", lambda _e: self.cancel())

        self._refresh()
        self._after_id = self.root.after(TICK_MS, self._tick)

    # --- acciones de usuario ---------------------------------------------

    def schedule(self) -> None:
        now = self._clock()
        try:
            if self.mode.value == "duration":
                target = now + core.parse_duration(self._values["duration"].get())
            else:
                target = core.parse_clock(self._values["clock"].get(), now)
            self.timer.schedule(target, now)
        except core.ScheduleError as exc:
            self._show_notice(str(exc), WARN)
            return
        self._scheduled_at = now
        self._show_notice("")
        self._refresh(now)

    def cancel(self) -> None:
        if self.timer.is_active:
            self.timer.cancel()
            self._show_notice("Apagado cancelado.", MUTED)
        self._refresh()

    # --- bucle interno ----------------------------------------------------

    def _on_mode(self, mode: str) -> None:
        self.entry.configure(textvariable=self._values[mode])
        self.hint.configure(text=self.HINTS[mode])
        self._show_notice("")

    def _show_notice(self, text: str, color: str = WARN) -> None:
        self.notice.configure(text=text, fg=color)

    def _tick(self) -> None:
        now = self._clock()
        if self.timer.is_due(now):
            self._fire()
        self._refresh(now)
        self._after_id = self.root.after(TICK_MS, self._tick)

    def _fire(self) -> None:
        self.timer.cancel()
        if self.dry_run:
            self._show_notice("Simulación: aquí se habría apagado el equipo.", ACCENT)
            return
        try:
            self._power_off()
        except actions.ActionError as exc:
            self._show_notice(str(exc), WARN)

    def _refresh(self, now: datetime | None = None) -> None:
        if now is None:
            now = self._clock()
        remaining = self.timer.remaining(now)
        active = remaining is not None

        self.cat.itemconfigure(self._cat_item, image=self._img_asleep if active else self._img_awake)
        for item in self._zzz:
            self.cat.itemconfigure(item, state="normal" if active else "hidden")

        self._show_view("running" if active else "setup")
        if not active:
            return

        target = self.timer.target
        warning = remaining.total_seconds() <= WARNING_SECONDS
        self.countdown.configure(text=core.format_remaining(remaining), fg=WARN if warning else FG)
        total = (target - self._scheduled_at).total_seconds() if self._scheduled_at else 1
        fraction = max(0.0, min(1.0, remaining.total_seconds() / total)) if total > 0 else 0.0
        self.progress.coords(self._bar, 0, 0, 220 * fraction, 4)
        self.progress.itemconfigure(self._bar, fill=WARN if warning else ACCENT)
        if warning:
            self.info.configure(text="Se apagará en breve · Esc para cancelar", fg=WARN)
        else:
            day = " (mañana)" if target.date() != now.date() else ""
            self.info.configure(text=f"se apagará a las {target:%H:%M}{day}", fg=MUTED)

    def _show_view(self, view: str) -> None:
        if view == self._view:
            return
        (self.running if view == "setup" else self.setup).pack_forget()
        (self.setup if view == "setup" else self.running).pack()
        self._view = view

    def _on_close(self) -> None:
        if self.timer.is_active and not messagebox.askyesno(
            "OSleepy",
            "Hay un apagado programado. Si cierras OSleepy, el apagado se cancelará.\n\n"
            "¿Cerrar de todos modos?",
            parent=self.root,
        ):
            return
        self.close()

    def close(self) -> None:
        """Detiene el temporizador interno y cierra la ventana."""
        self.root.after_cancel(self._after_id)
        self.root.destroy()


def run(dry_run: bool = False) -> None:
    root = tk.Tk(className="osleepy")
    OSleepyApp(root, dry_run=dry_run)
    root.mainloop()
