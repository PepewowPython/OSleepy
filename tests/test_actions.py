import subprocess
import unittest

from osleepy import actions


class PowerOffTests(unittest.TestCase):
    def test_only_fixed_poweroff_command_is_run(self):
        calls = []

        def fake_runner(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0)

        actions.power_off(runner=fake_runner, which=lambda name: "/usr/bin/" + name, platform="linux")

        self.assertEqual(len(calls), 1)
        cmd, kwargs = calls[0]
        self.assertEqual(cmd, ["/usr/bin/systemctl", "poweroff"])
        self.assertIs(kwargs["shell"], False)
        self.assertIs(kwargs["check"], True)
        self.assertIn("timeout", kwargs)

    def test_fixed_arguments_only(self):
        self.assertEqual(actions.POWEROFF_ARGS, ("poweroff",))

    def test_windows_uses_fixed_shutdown_command(self):
        calls = []

        def fake_runner(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0)

        actions.power_off(runner=fake_runner, which=lambda n: "C:\\Windows\\System32\\shutdown.exe",
                          platform="win32")
        cmd, kwargs = calls[0]
        self.assertEqual(cmd, ["C:\\Windows\\System32\\shutdown.exe", "/s", "/t", "0"])
        self.assertIs(kwargs["shell"], False)

    def test_missing_systemctl_is_error_and_nothing_runs(self):
        calls = []
        with self.assertRaises(actions.ActionError):
            actions.power_off(runner=lambda *a, **k: calls.append(a), which=lambda name: None, platform="linux")
        self.assertEqual(calls, [])

    def test_failed_command_raises_action_error(self):
        def failing(cmd, **kwargs):
            raise subprocess.CalledProcessError(1, cmd)

        with self.assertRaises(actions.ActionError):
            actions.power_off(runner=failing, which=lambda name: "/usr/bin/systemctl", platform="linux")

    def test_timeout_raises_action_error(self):
        def timing_out(cmd, **kwargs):
            raise subprocess.TimeoutExpired(cmd, kwargs.get("timeout"))

        with self.assertRaises(actions.ActionError):
            actions.power_off(runner=timing_out, which=lambda name: "/usr/bin/systemctl", platform="linux")


if __name__ == "__main__":
    unittest.main()
