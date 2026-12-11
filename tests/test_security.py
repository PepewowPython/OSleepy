"""Revisión de seguridad automatizada: OSleepy no debe poder ejecutar nada más."""
import pathlib
import unittest

PKG = pathlib.Path(__file__).resolve().parent.parent / "osleepy"
FORBIDDEN = ["shell=True", "os.system", "os.popen", "eval(", "exec(", "pickle", "__import__(",
             "requests.", "socket", "subprocess.Popen", "http.client", "urlretrieve", "ftplib"]
NETWORK_TOKENS = ["urllib", "urlopen", "webbrowser"]
ALLOWED_NETWORK = {"updates.py"}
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

    def test_only_updates_module_uses_network(self):
        for path in PKG.glob("*.py"):
            if path.name in ALLOWED_NETWORK:
                continue
            text = path.read_text(encoding="utf-8")
            for token in NETWORK_TOKENS:
                with self.subTest(file=path.name, token=token):
                    self.assertNotIn(token, text)

    def test_updates_only_talks_to_this_repository(self):
        import re
        text = (PKG / "updates.py").read_text(encoding="utf-8")
        urls = re.findall(r"https?://[^\s\"']+", text)
        self.assertTrue(urls)
        for url in urls:
            with self.subTest(url=url):
                self.assertTrue(url.startswith(("https://api.github.com/repos/{REPO}",
                                                "https://github.com/{REPO}")), url)
        self.assertIn('REPO = "PepewowPython/OSleepy"', text)
        self.assertNotIn(".data", text)       # nunca se envían datos
        self.assertNotIn("open(", text.replace("urlopen(", "").replace("webbrowser.open", "")
                         .replace("def open_release_page(", ""))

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
