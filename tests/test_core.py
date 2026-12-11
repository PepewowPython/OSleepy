import unittest
from datetime import datetime, timedelta

from osleepy import core


class ParseDurationTests(unittest.TestCase):
    def test_valid_formats(self):
        cases = {
            "90": timedelta(minutes=90),
            "45m": timedelta(minutes=45),
            "1h": timedelta(hours=1),
            "1h30m": timedelta(hours=1, minutes=30),
            "1h 30m": timedelta(hours=1, minutes=30),
            " 15 ": timedelta(minutes=15),
            "2H": timedelta(hours=2),
        }
        for text, expected in cases.items():
            with self.subTest(text=text):
                self.assertEqual(core.parse_duration(text), expected)

    def test_invalid_formats(self):
        for text in ["", "   ", "h", "abc", "1.5h", "-5", "10s", "99999", "1h2x", None]:
            with self.subTest(text=text):
                with self.assertRaises(core.ScheduleError):
                    core.parse_duration(text)

    def test_too_short_or_too_long(self):
        with self.assertRaises(core.ScheduleError):
            core.parse_duration("0")
        with self.assertRaises(core.ScheduleError):
            core.parse_duration("25h")


class ParseClockTests(unittest.TestCase):
    def test_later_today(self):
        now = datetime(2026, 1, 10, 20, 0, 0)
        self.assertEqual(core.parse_clock("23:30", now), datetime(2026, 1, 10, 23, 30))

    def test_already_passed_uses_tomorrow(self):
        now = datetime(2026, 1, 10, 20, 0, 0)
        self.assertEqual(core.parse_clock("08:00", now), datetime(2026, 1, 11, 8, 0))

    def test_same_minute_uses_tomorrow(self):
        now = datetime(2026, 1, 10, 20, 0, 30)
        self.assertEqual(core.parse_clock("20:00", now), datetime(2026, 1, 11, 20, 0))

    def test_invalid(self):
        now = datetime(2026, 1, 10, 20, 0)
        for text in ["", "24:00", "12:60", "7pm", "12", "aa:bb", None]:
            with self.subTest(text=text):
                with self.assertRaises(core.ScheduleError):
                    core.parse_clock(text, now)


class ShutdownTimerTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 10, 20, 0, 0)
        self.timer = core.ShutdownTimer()

    def test_starts_inactive(self):
        self.assertFalse(self.timer.is_active)
        self.assertIsNone(self.timer.remaining(self.now))
        self.assertFalse(self.timer.is_due(self.now))

    def test_schedule_and_remaining(self):
        target = self.now + timedelta(minutes=5)
        self.timer.schedule(target, self.now)
        self.assertTrue(self.timer.is_active)
        self.assertEqual(self.timer.remaining(self.now), timedelta(minutes=5))

    def test_due_and_remaining_clamped(self):
        target = self.now + timedelta(seconds=30)
        self.timer.schedule(target, self.now)
        self.assertFalse(self.timer.is_due(target - timedelta(seconds=1)))
        self.assertTrue(self.timer.is_due(target))
        self.assertEqual(self.timer.remaining(target + timedelta(seconds=5)), timedelta(0))

    def test_cancel(self):
        self.timer.schedule(self.now + timedelta(minutes=5), self.now)
        self.timer.cancel()
        self.assertFalse(self.timer.is_active)
        self.assertFalse(self.timer.is_due(self.now + timedelta(hours=1)))

    def test_rejects_too_soon_and_too_far(self):
        with self.assertRaises(core.ScheduleError):
            self.timer.schedule(self.now + timedelta(seconds=5), self.now)
        with self.assertRaises(core.ScheduleError):
            self.timer.schedule(self.now + timedelta(hours=25), self.now)
        with self.assertRaises(core.ScheduleError):
            self.timer.schedule(self.now - timedelta(minutes=1), self.now)
        self.assertFalse(self.timer.is_active)

    def test_new_schedule_replaces_old(self):
        self.timer.schedule(self.now + timedelta(minutes=5), self.now)
        self.timer.schedule(self.now + timedelta(minutes=50), self.now)
        self.assertEqual(self.timer.remaining(self.now), timedelta(minutes=50))


class PostponeTests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 1, 10, 20, 0, 0)
        self.timer = core.ShutdownTimer()

    def test_postpone_adds_time(self):
        self.timer.schedule(self.now + timedelta(minutes=10), self.now)
        self.timer.postpone(timedelta(minutes=5), self.now)
        self.assertEqual(self.timer.remaining(self.now), timedelta(minutes=15))

    def test_postpone_when_overdue_counts_from_now(self):
        self.timer.schedule(self.now + timedelta(minutes=1), self.now)
        later = self.now + timedelta(minutes=3)
        self.timer.postpone(timedelta(minutes=5), later)
        self.assertEqual(self.timer.remaining(later), timedelta(minutes=5))

    def test_postpone_respects_max(self):
        self.timer.schedule(self.now + timedelta(hours=23, minutes=58), self.now)
        with self.assertRaises(core.ScheduleError) as ctx:
            self.timer.postpone(timedelta(minutes=5), self.now)
        self.assertEqual(ctx.exception.code, "too_far")

    def test_postpone_without_schedule(self):
        with self.assertRaises(core.ScheduleError) as ctx:
            self.timer.postpone(timedelta(minutes=5), self.now)
        self.assertEqual(ctx.exception.code, "not_active")


class ErrorCodeTests(unittest.TestCase):
    def test_codes(self):
        now = datetime(2026, 1, 10, 20, 0)
        cases = [
            (lambda: core.parse_duration("x"), "bad_duration"),
            (lambda: core.parse_duration("0"), "too_soon"),
            (lambda: core.parse_duration("25h"), "too_far"),
            (lambda: core.parse_clock("x", now), "bad_clock"),
            (lambda: core.parse_clock("25:00", now), "clock_range"),
        ]
        for func, code in cases:
            with self.subTest(code=code):
                with self.assertRaises(core.ScheduleError) as ctx:
                    func()
                self.assertEqual(ctx.exception.code, code)


class FormatTests(unittest.TestCase):
    def test_format_remaining(self):
        self.assertEqual(core.format_remaining(timedelta(hours=1, minutes=2, seconds=3)), "01:02:03")
        self.assertEqual(core.format_remaining(timedelta(seconds=-4)), "00:00:00")


if __name__ == "__main__":
    unittest.main()
