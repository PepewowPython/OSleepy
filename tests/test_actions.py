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


class SuspendAndWhitelistTests(unittest.TestCase):
    def _capture(self):
        calls = []

        def fake_runner(cmd, **kwargs):
            calls.append((cmd, kwargs))
            return subprocess.CompletedProcess(cmd, 0)

        return calls, fake_runner

    def test_allowed_actions_are_closed(self):
        self.assertEqual(actions.ALLOWED_ACTIONS, ("poweroff", "suspend"))

    def test_linux_suspend_command(self):
        calls, runner = self._capture()
        actions.perform("suspend", runner=runner, which=lambda n: "/usr/bin/" + n, platform="linux")
        self.assertEqual(calls[0][0], ["/usr/bin/systemctl", "suspend"])
        self.assertIs(calls[0][1]["shell"], False)

    def test_windows_suspend_uses_api_not_process(self):
        calls, runner = self._capture()
        api = []
        actions.perform("suspend", runner=runner, which=lambda n: "C:/x/" + n, platform="win32",
                        windows_suspend=lambda: api.append(1))
        self.assertEqual(api, [1])
        self.assertEqual(calls, [])

    def test_unknown_actions_rejected_and_nothing_runs(self):
        calls, runner = self._capture()
        for bad in ["reboot", "hibernate", "poweroff; rm -rf /", "", "POWEROFF", "suspend "]:
            for platform in ("linux", "win32"):
                with self.subTest(action=bad, platform=platform):
                    with self.assertRaises(actions.ActionError) as ctx:
                        actions.perform(bad, runner=runner, which=lambda n: "/usr/bin/" + n,
                                        platform=platform, windows_suspend=lambda: calls.append("api"))
                    self.assertEqual(ctx.exception.code, "unknown_action")
        self.assertEqual(calls, [])

    def test_error_codes_are_translatable(self):
        def failing(cmd, **kwargs):
            raise subprocess.CalledProcessError(3, cmd)

        with self.assertRaises(actions.ActionError) as ctx:
            actions.perform("suspend", runner=failing, which=lambda n: "/usr/bin/" + n, platform="linux")
        self.assertEqual(ctx.exception.code, "command_failed")
        self.assertEqual(ctx.exception.params, {"code": 3})


if __name__ == "__main__":
    unittest.main()
