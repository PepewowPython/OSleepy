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
        self.app = gui.OSleepyApp(self.root, clock=self.clock, power_off=lambda: self.calls.append(1))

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
        self.assertEqual(self.calls, [1])
        self.app._tick()
        self.assertEqual(self.calls, [1])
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
        app = self.app = gui.OSleepyApp(self.root, dry_run=True, clock=self.clock,
                             power_off=lambda: self.calls.append(1))
        app._values["duration"].set("1")
        app.schedule()
        self.clock.now += timedelta(minutes=2)
        app._tick()
        self.assertEqual(self.calls, [])
        self.assertIn("Simulación", app.notice.cget("text"))


if __name__ == "__main__":
    unittest.main()
