"""Todas las plataformas deben publicar el mismo número de versión."""
import pathlib
import re
import unittest

from osleepy import __version__

ROOT = pathlib.Path(__file__).resolve().parent.parent


class VersionConsistencyTests(unittest.TestCase):
    def test_pyproject(self):
        text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
        self.assertIn(f'version = "{__version__}"', text)

    def test_android(self):
        text = (ROOT / "android" / "app" / "build.gradle.kts").read_text(encoding="utf-8")
        self.assertEqual(re.search(r'versionName = "([^"]+)"', text).group(1), __version__)
        self.assertGreater(int(re.search(r"versionCode = (\d+)", text).group(1)), 0)

    def test_changelog_mentions_version(self):
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertIn(f"## [{__version__}]", text)


if __name__ == "__main__":
    unittest.main()
