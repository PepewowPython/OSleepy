"""Pruebas de la interfaz. Se omiten si no hay Tk o pantalla disponible."""
import unittest
from datetime import datetime, timedelta

try:
    import tkinter as tk
    from osleepy import gui
except ImportError:  # pragma: no cover - sin Tkinter instalado
    tk = None


class FakeClock:
    def __init__(self, now):
        self.now = now

    def __call__(self):
        return self.now


@unittest.skipIf(tk is None, "Tkinter no está instalado")
class GuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:  # sin pantalla
            self.skipTest(f"sin pantalla: {exc}")
        self.root.withdraw()
        self.clock = FakeClock(datetime(2026, 1, 10, 20, 0, 0))
        self.calls = []
        self.app = gui.OSleepyApp(self.root, clock=self.clock, language="es", update_check=False,
                                  perform=lambda action: self.calls.append(action))

    def tearDown(self):
        self.app.close()

    def test_schedule_and_fire_calls_power_off_once(self):
        self.app._values["duration"].set("1")
        self.app.schedule()
        self.assertTrue(self.app.timer.is_active)
        self.assertEqual(self.app._view, "running")
        self.clock.now += timedelta(seconds=59)
        self.app._tick()
        self.assertEqual(self.calls, [])
        self.clock.now += timedelta(seconds=1)
        self.app._tick()
        self.assertEqual(self.calls, ["poweroff"])
        self.app._tick()
        self.assertEqual(self.calls, ["poweroff"])
        self.assertEqual(self.app._view, "setup")

    def test_cancel_prevents_power_off(self):
        self.app._values["duration"].set("1")
        self.app.schedule()
        self.app.cancel()
        self.clock.now += timedelta(minutes=5)
        self.app._tick()
        self.assertEqual(self.calls, [])

    def test_invalid_input_shows_notice(self):
        self.app._values["duration"].set("abc")
        self.app.schedule()
        self.assertFalse(self.app.timer.is_active)
        self.assertIn("no válida", self.app.notice.cget("text"))

    def test_clock_mode(self):
        self.app.mode.select("clock")
        self.app._values["clock"].set("21:00")
        self.app.schedule()
        self.assertEqual(self.app.timer.target, datetime(2026, 1, 10, 21, 0))

    def test_dry_run_never_powers_off(self):
        self.app.close()
        self.root = tk.Tk()
        self.root.withdraw()
        app = self.app = gui.OSleepyApp(self.root, dry_run=True, clock=self.clock, language="es",
                                        update_check=False, perform=lambda action: self.calls.append(action))
        app._values["duration"].set("1")
        app.schedule()
        self.clock.now += timedelta(minutes=2)
        app._tick()
        self.assertEqual(self.calls, [])
        self.assertIn("Simulación", app.notice.cget("text"))

    def test_suspend_action(self):
        self.app.action.select("suspend")
        self.assertEqual(self.app.schedule_btn.cget("text"), "Programar suspensión")
        self.app._values["duration"].set("10")
        self.app.schedule()
        self.assertIn("se suspenderá a las 20:10", self.app.info.cget("text"))
        self.clock.now += timedelta(minutes=10)
        self.app._tick()
        self.assertEqual(self.calls, ["suspend"])
        self.assertIn("se suspendió", self.app.notice.cget("text"))

    def test_snooze_adds_five_minutes(self):
        self.app._values["duration"].set("1")
        self.app.schedule()
        self.app.postpone()
        self.assertEqual(self.app.timer.remaining(self.clock.now), timedelta(minutes=6))

    def test_preset_sets_duration(self):
        self.app.mode.select("clock")
        self.app._use_preset("2h")
        self.assertEqual(self.app.mode.value, "duration")
        self.app.schedule()
        self.assertEqual(self.app.timer.remaining(self.clock.now), timedelta(hours=2))

    def test_switch_language(self):
        self.app.set_language("en")
        self.assertEqual(self.app.schedule_btn.cget("text"), "Schedule shutdown")
        self.app._values["duration"].set("abc")
        self.app.schedule()
        self.assertIn("Invalid duration", self.app.notice.cget("text"))
        self.app.set_language("es")
        self.assertEqual(self.app.cancel_btn.cget("text"), "Cancelar")

    def test_action_error_is_shown_translated(self):
        from osleepy import actions

        def failing(action):
            raise actions.ActionError("command_failed", code=1)

        self.app._perform = failing
        self.app._values["duration"].set("1")
        self.app.schedule()
        self.clock.now += timedelta(minutes=1)
        self.app._tick()
        self.assertIn("código 1", self.app.notice.cget("text"))

    def _wait_update(self, app):
        import time
        for _ in range(100):
            app._tick()
            if app._update_state not in ("checking",):
                return
            time.sleep(0.01)
        self.fail("la comprobación no terminó")

    def _new_app(self, **kwargs):
        self.app.close()
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = gui.OSleepyApp(self.root, clock=self.clock, language="es",
                                  perform=lambda action: self.calls.append(action), **kwargs)
        return self.app

    def test_update_available_shows_banner_and_opens_page(self):
        from osleepy import updates
        opened = []
        url = "https://github.com/PepewowPython/OSleepy/releases/tag/v9.0.0"
        app = self._new_app(check_update=lambda: updates.Update("9.0.0", url), open_url=opened.append)
        self._wait_update(app)
        self.assertEqual(app._update_state, "available")
        self.assertIn("Nueva versión 9.0.0", app.update_banner.cget("text"))
        app._open_update()
        self.assertEqual(opened, [url])

    def test_silent_check_hides_errors_but_manual_shows_them(self):
        from osleepy import updates

        def failing():
            raise updates.UpdateError()

        app = self._new_app(check_update=failing)
        self._wait_update(app)
        self.assertEqual(app.update_link.cget("text"), "buscar actualizaciones")
        app.check_updates(manual=True)
        self._wait_update(app)
        self.assertEqual(app.update_link.cget("text"), "no se pudo comprobar")

    def test_manual_check_up_to_date(self):
        app = self._new_app(update_check=False, check_update=lambda: None)
        app.check_updates(manual=True)
        self._wait_update(app)
        self.assertEqual(app.update_link.cget("text"), "tienes la última versión")


if __name__ == "__main__":
    unittest.main()
