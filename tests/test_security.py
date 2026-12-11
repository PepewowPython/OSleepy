"""Revisión de seguridad automatizada: OSleepy no debe poder ejecutar nada más."""
import pathlib
import unittest

PKG = pathlib.Path(__file__).resolve().parent.parent / "osleepy"
FORBIDDEN = ["shell=True", "os.system", "os.popen", "eval(", "exec(", "pickle", "__import__(",
             "urlopen", "requests.", "socket", "subprocess.Popen"]
ALLOWED_SUBPROCESS = {"actions.py"}


class SecurityReviewTests(unittest.TestCase):
    def test_no_forbidden_constructs(self):
        for path in PKG.glob("*.py"):
            text = path.read_text(encoding="utf-8")
            for token in FORBIDDEN:
                with self.subTest(file=path.name, token=token):
                    self.assertNotIn(token, text)

    def test_only_actions_module_runs_processes(self):
        for path in PKG.glob("*.py"):
            text = path.read_text(encoding="utf-8")
            if path.name not in ALLOWED_SUBPROCESS:
                with self.subTest(file=path.name):
                    self.assertNotIn("subprocess", text)

    def test_only_actions_module_uses_ctypes(self):
        for path in PKG.glob("*.py"):
            if path.name != "actions.py":
                with self.subTest(file=path.name):
                    self.assertNotIn("ctypes", path.read_text(encoding="utf-8"))

    def test_actions_whitelist(self):
        from osleepy import actions
        self.assertEqual(actions.ALLOWED_ACTIONS, ("poweroff", "suspend"))
        self.assertEqual(set(actions.LINUX_ARGS), set(actions.ALLOWED_ACTIONS))

    def test_actions_module_has_single_command(self):
        text = (PKG / "actions.py").read_text(encoding="utf-8")
        self.assertEqual(text.count("runner("), 1)


if __name__ == "__main__":
    unittest.main()
