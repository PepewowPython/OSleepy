"""Interfaz gráfica minimalista (Tkinter) de OSleepy, con su mascota."""

from __future__ import annotations

import threading
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import font as tkfont
from tkinter import messagebox
from typing import Callable

from . import __version__, actions, core, i18n, images, updates

WARNING_SECONDS = 60
TICK_MS = 250
SNOOZE = timedelta(minutes=5)
PRESETS = ("15m", "30m", "1h", "2h")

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
    """Botón plano: relleno de color (principal), contorno (secundario) o pequeño (chip)."""

    STYLES = {
        "primary": {"bg": ACCENT, "fg": "white", "hover_bg": ACCENT_DARK, "hover_fg": "white", "border": 0},
        "secondary": {"bg": BG, "fg": MUTED, "hover_bg": BG, "hover_fg": FG, "border": 1},
        "chip": {"bg": BG, "fg": MUTED, "hover_bg": BG, "hover_fg": ACCENT, "border": 1},
    }

    def __init__(self, master: tk.Misc, text: str, command: Callable[[], None], *,
                 style: str, font: tuple, padx: int = 20, pady: int = 10) -> None:
        self._colors = self.STYLES[style]
        super().__init__(
            master, text=text, font=font, cursor="hand2", bd=0, padx=padx, pady=pady,
            bg=self._colors["bg"], fg=self._colors["fg"],
            highlightthickness=self._colors["border"], highlightbackground=LINE,
        )
        self._command = command
        self.bind("<Enter>", lambda _e: self.configure(bg=self._colors["hover_bg"], fg=self._colors["hover_fg"]))
        self.bind("<Leave>", lambda _e: self.configure(bg=self._colors["bg"], fg=self._colors["fg"]))
        self.bind("<Button-1>", lambda _e: self._command())


class Segmented(tk.Frame):
    """Selector de opciones con una línea bajo la opción activa."""

    def __init__(self, master: tk.Misc, values: list[str],
                 on_change: Callable[[str], None], *, font: tuple, padx: int = 10) -> None:
        super().__init__(master, bg=BG)
        self._on_change = on_change
        self._items: dict[str, tuple[tk.Label, tk.Frame]] = {}
        for column, value in enumerate(values):
            cell = tk.Frame(self, bg=BG)
            cell.grid(row=0, column=column, padx=padx)
            label = tk.Label(cell, text=value, font=font, bg=BG, fg=MUTED, cursor="hand2", pady=3)
            label.pack()
            bar = tk.Frame(cell, height=2, bg=BG)
            bar.pack(fill="x")
            label.bind("<Button-1>", lambda _e, v=value: self.select(v))
            self._items[value] = (label, bar)
        self.value = values[0]
        self._paint()

    def set_labels(self, labels: dict[str, str]) -> None:
        for value, text in labels.items():
            self._items[value][0].configure(text=text)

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
    """Ventana principal. Solo permite programar, ver, posponer y cancelar
    un apagado o una suspensión."""

    def __init__(
        self,
        root: tk.Tk,
        *,
        dry_run: bool = False,
        perform: Callable[[str], None] = actions.perform,
        clock: Callable[[], datetime] = datetime.now,
        language: str | None = None,
        update_check: bool = True,
        check_update: Callable[[], updates.Update | None] | None = None,
        open_url: Callable[[str], None] = updates.open_release_page,
    ) -> None:
        self.root = root
        self.dry_run = dry_run
        self._perform = perform
        self._clock = clock
        self.tr = i18n.Translator(language)
        self.timer = core.ShutdownTimer()
        self._pending_action = "poweroff"
        self._scheduled_at: datetime | None = None
        self._view: str | None = None
        self._warned = False
        self._values = {"duration": tk.StringVar(value="30m"), "clock": tk.StringVar(value="23:00")}
        self._check_update = check_update or (lambda: updates.check_for_update(__version__))
        self._open_url = open_url
        self._update: updates.Update | None = None
        self._update_state = "idle"      # idle | checking | latest | error | available
        self._update_result: tuple | None = None  # lo escribe el hilo de comprobación
        self._update_manual = False

        family = _pick_family(root)
        f = lambda size, weight="normal": (family, size, weight)  # noqa: E731

        root.configure(bg=BG)
        root.geometry("360x600")
        root.resizable(False, False)
        root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._img_awake = tk.PhotoImage(master=root, data=images.CAT_AWAKE, format="png")
        self._img_asleep = tk.PhotoImage(master=root, data=images.CAT_ASLEEP, format="png")
        # Logo en varios tamaños: el sistema elige el adecuado (barra de tareas, Alt+Tab…)
        self._img_icons = [tk.PhotoImage(master=root, data=d, format="png") for d in images.ICONS]
        root.iconphoto(True, *reversed(self._img_icons))

        # Barra superior: selector de idioma.
        top = tk.Frame(root, bg=BG)
        top.pack(fill="x")
        self.lang = Segmented(top, list(i18n.SUPPORTED), self.set_language, font=f(9), padx=3)
        self.lang.set_labels(i18n.LANGUAGE_NAMES)
        self.lang.value = self.tr.lang
        self.lang._paint()
        self.lang.pack(side="right", padx=12, pady=(8, 0))
        self.update_banner = tk.Label(top, font=f(9, "bold"), bg=BG, fg=ACCENT, cursor="hand2")
        self.update_banner.bind("<Button-1>", lambda _e: self._open_update())

        footer = tk.Frame(root, bg=BG)
        footer.pack(side="bottom", pady=10)
        self.footer = tk.Label(footer, font=f(8), bg=BG, fg=MUTED)
        self.footer.pack(side="left")
        self.update_link = tk.Label(footer, font=f(8, "underline"), bg=BG, fg=MUTED, cursor="hand2")
        self.update_link.pack(side="left")
        self.update_link.bind("<Button-1>", lambda _e: self.check_updates(manual=True))

        # Mascota: despierta sin nada programado; dormida mientras espera.
        self.cat = tk.Canvas(root, width=220, height=164, bg=BG, highlightthickness=0)
        self.cat.pack()
        self._cat_item = self.cat.create_image(110, 84, image=self._img_awake)
        self._zzz = [
            self.cat.create_text(172, 36, text="z", font=f(13, "bold"), fill=MUTED, state="hidden"),
            self.cat.create_text(186, 18, text="z", font=f(10, "bold"), fill=MUTED, state="hidden"),
        ]

        tk.Label(root, text="OSleepy", font=f(18, "bold"), bg=BG, fg=FG).pack(pady=(4, 0))
        self.subtitle = tk.Label(root, font=f(10), bg=BG, fg=MUTED)
        self.subtitle.pack()

        # --- Vista de programación -------------------------------------------
        self.setup = tk.Frame(root, bg=BG)
        self.action = Segmented(self.setup, list(actions.ALLOWED_ACTIONS), self._on_action, font=f(11))
        self.action.pack(pady=(16, 4))
        self.mode = Segmented(self.setup, ["duration", "clock"], self._on_mode, font=f(10))
        self.mode.pack(pady=(0, 6))
        self.entry = tk.Entry(
            self.setup, textvariable=self._values["duration"], font=f(28), width=8, justify="center",
            relief="flat", bd=0, bg=BG, fg=FG, insertbackground=FG, highlightthickness=0,
        )
        self.entry.pack()
        self._underline = tk.Frame(self.setup, height=2, width=180, bg=LINE)
        self._underline.pack(pady=(2, 4))
        self.entry.bind("<FocusIn>", lambda _e: self._underline.configure(bg=ACCENT))
        self.entry.bind("<FocusOut>", lambda _e: self._underline.configure(bg=LINE))
        self.hint = tk.Label(self.setup, font=f(9), bg=BG, fg=MUTED)
        self.hint.pack()
        self.presets = tk.Frame(self.setup, bg=BG)
        for preset in PRESETS:
            FlatButton(self.presets, preset, lambda p=preset: self._use_preset(p),
                       style="chip", font=f(9), padx=8, pady=2).pack(side="left", padx=3)
        self.presets.pack(pady=(8, 0))
        self.schedule_btn = FlatButton(self.setup, "", self.schedule, style="primary", font=f(11, "bold"))
        self.schedule_btn.pack(pady=(14, 6))
        self.notice = tk.Label(self.setup, text="", font=f(9), bg=BG, fg=WARN, wraplength=300)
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
        buttons = tk.Frame(self.running, bg=BG)
        buttons.pack()
        self.snooze_btn = FlatButton(buttons, "", self.postpone, style="secondary", font=f(11))
        self.snooze_btn.pack(side="left", padx=5)
        self.cancel_btn = FlatButton(buttons, "", self.cancel, style="secondary", font=f(11))
        self.cancel_btn.pack(side="left", padx=5)
        self.run_notice = tk.Label(self.running, text="", font=f(9), bg=BG, fg=WARN, wraplength=300)
        self.run_notice.pack(pady=(8, 0))

        root.bind("<Return>", lambda _e: None if self.timer.is_active else self.schedule())
        root.bind("<Escape>", lambda _e: self.cancel())

        self._apply_texts()
        self._refresh()
        self._after_id = self.root.after(TICK_MS, self._tick)
        if update_check:
            self.check_updates(manual=False)

    # --- textos e idioma ---------------------------------------------------

    def t(self, key: str, **params: object) -> str:
        return self.tr.t(key, **params)

    def set_language(self, lang: str) -> None:
        self.tr.set(lang)
        self._show_notice("")
        self._apply_texts()
        self._refresh()

    def _apply_texts(self) -> None:
        self.root.title("OSleepy" + (" " + self.t("title.dry_run") if self.dry_run else ""))
        self.subtitle.configure(text=self.t("app.subtitle"))
        self.action.set_labels({a: self.t(f"action.{a}") for a in actions.ALLOWED_ACTIONS})
        self.mode.set_labels({m: self.t(f"mode.{m}") for m in ("duration", "clock")})
        self.hint.configure(text=self.t(f"hint.{self.mode.value}"))
        self.schedule_btn.configure(text=self.t(f"button.schedule.{self.action.value}"))
        self.snooze_btn.configure(text=self.t("button.snooze"))
        self.cancel_btn.configure(text=self.t("button.cancel"))
        footer = f"v{__version__}" + (" · " + self.t("footer.dry_run") if self.dry_run else "") + " · "
        self.footer.configure(text=footer)
        self._paint_update()

    # --- actualizaciones ---------------------------------------------------

    def check_updates(self, manual: bool = True) -> None:
        """Consulta GitHub en un hilo aparte; el resultado se recoge en `_tick`."""
        if self._update_state == "checking":
            return
        self._update_manual = manual
        self._update_state = "checking"
        self._paint_update()

        def worker() -> None:
            try:
                self._update_result = ("ok", self._check_update())
            except updates.UpdateError:
                self._update_result = ("error", None)

        threading.Thread(target=worker, daemon=True).start()

    def _collect_update(self) -> None:
        if self._update_result is None:
            return
        status, update = self._update_result
        self._update_result = None
        if status == "error":
            self._update_state = "error" if self._update_manual else "idle"
        elif update is None:
            self._update_state = "latest" if self._update_manual else "idle"
        else:
            self._update, self._update_state = update, "available"
        self._paint_update()

    def _paint_update(self) -> None:
        key = {"checking": "update.checking", "latest": "update.latest",
               "error": "update.error"}.get(self._update_state, "update.check")
        self.update_link.configure(text=self.t(key))
        if self._update is not None:
            self.update_banner.configure(text=self.t("update.available", version=self._update.version))
            if not self.update_banner.winfo_manager():
                self.update_banner.pack(side="left", padx=12, pady=(8, 0))

    def _open_update(self) -> None:
        if self._update is not None:
            self._open_url(self._update.url)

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
            self._show_notice(self.t(f"error.{exc.code}"), WARN)
            return
        self._pending_action = self.action.value
        self._scheduled_at = now
        self._warned = False
        self._show_notice("")
        self._refresh(now)

    def postpone(self) -> None:
        if not self.timer.is_active:
            return
        try:
            self.timer.postpone(SNOOZE, self._clock())
        except core.ScheduleError as exc:
            self.run_notice.configure(text=self.t(f"error.{exc.code}"))
            return
        self._warned = False
        self.run_notice.configure(text="")
        self._refresh()

    def cancel(self) -> None:
        if self.timer.is_active:
            self.timer.cancel()
            self._show_notice(self.t("notice.cancelled"), MUTED)
        self._refresh()

    # --- bucle interno ----------------------------------------------------

    def _use_preset(self, preset: str) -> None:
        self.mode.select("duration")
        self._values["duration"].set(preset)

    def _on_action(self, action: str) -> None:
        self.schedule_btn.configure(text=self.t(f"button.schedule.{action}"))

    def _on_mode(self, mode: str) -> None:
        self.entry.configure(textvariable=self._values[mode])
        self.hint.configure(text=self.t(f"hint.{mode}"))
        self._show_notice("")

    def _show_notice(self, text: str, color: str = WARN) -> None:
        self.notice.configure(text=text, fg=color)

    def _tick(self) -> None:
        self._collect_update()
        now = self._clock()
        if self.timer.is_due(now):
            self._fire(now)
        self._refresh(now)
        self._after_id = self.root.after(TICK_MS, self._tick)

    def _fire(self, now: datetime) -> None:
        action = self._pending_action
        self.timer.cancel()
        if self.dry_run:
            self._show_notice(self.t(f"notice.dry_run.{action}"), ACCENT)
            return
        try:
            self._perform(action)
        except actions.ActionError as exc:
            self._show_notice(self.t(f"error.{exc.code}", **exc.params), WARN)
            return
        if action == "suspend":  # se verá al volver de la suspensión
            self._show_notice(self.t("notice.resumed", time=f"{now:%H:%M}"), MUTED)

    def _bring_to_front(self) -> None:
        self.root.deiconify()
        self.root.lift()
        self.root.bell()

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
        action = self._pending_action
        warning = remaining.total_seconds() <= WARNING_SECONDS
        if warning and not self._warned:
            self._warned = True
            self._bring_to_front()
        self.countdown.configure(text=core.format_remaining(remaining), fg=WARN if warning else FG)
        total = (target - self._scheduled_at).total_seconds() if self._scheduled_at else 1
        fraction = max(0.0, min(1.0, remaining.total_seconds() / total)) if total > 0 else 0.0
        self.progress.coords(self._bar, 0, 0, 220 * fraction, 4)
        self.progress.itemconfigure(self._bar, fill=WARN if warning else ACCENT)
        if warning:
            self.info.configure(text=self.t(f"warn.{action}"), fg=WARN)
        else:
            day = self.t("info.tomorrow") if target.date() != now.date() else ""
            self.info.configure(text=self.t(f"info.at.{action}", time=f"{target:%H:%M}", day=day), fg=MUTED)

    def _show_view(self, view: str) -> None:
        if view == self._view:
            return
        (self.running if view == "setup" else self.setup).pack_forget()
        (self.setup if view == "setup" else self.running).pack()
        self.run_notice.configure(text="")
        self._view = view

    def _on_close(self) -> None:
        if self.timer.is_active and not messagebox.askyesno(
            "OSleepy", self.t("close.body"), parent=self.root
        ):
            return
        self.close()

    def close(self) -> None:
        """Detiene el temporizador interno y cierra la ventana."""
        self.root.after_cancel(self._after_id)
        self.root.destroy()


def run(dry_run: bool = False, language: str | None = None, update_check: bool = True) -> None:
    root = tk.Tk(className="osleepy")
    OSleepyApp(root, dry_run=dry_run, language=language, update_check=update_check)
    root.mainloop()
