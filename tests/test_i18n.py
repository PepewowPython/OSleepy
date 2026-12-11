import re
import unittest

from osleepy import actions, i18n

ERROR_CODES = ["bad_duration", "bad_clock", "clock_range", "too_soon", "too_far", "not_active",
               "unknown_action", "missing_systemctl", "missing_shutdown", "command_failed",
               "timeout", "suspend_failed"]


class TranslationTests(unittest.TestCase):
    def test_same_keys_in_every_language(self):
        keys = {lang: set(texts) for lang, texts in i18n.TRANSLATIONS.items()}
        self.assertEqual(keys["es"], keys["en"])

    def test_same_placeholders(self):
        for key, es_text in i18n.TRANSLATIONS["es"].items():
            with self.subTest(key=key):
                self.assertEqual(set(re.findall(r"{(\w+)}", es_text)),
                                 set(re.findall(r"{(\w+)}", i18n.TRANSLATIONS["en"][key])))

    def test_every_error_and_action_has_text(self):
        for lang in i18n.SUPPORTED:
            texts = i18n.TRANSLATIONS[lang]
            for code in ERROR_CODES:
                self.assertIn(f"error.{code}", texts)
            for action in actions.ALLOWED_ACTIONS:
                for prefix in ("action", "button.schedule", "info.at", "warn", "notice.dry_run"):
                    self.assertIn(f"{prefix}.{action}", texts)

    def test_translator(self):
        tr = i18n.Translator("en")
        self.assertEqual(tr.t("button.cancel"), "Cancel")
        tr.set("es")
        self.assertEqual(tr.t("button.cancel"), "Cancelar")
        self.assertEqual(tr.t("error.command_failed", code=2)[:28], "El sistema rechazó la acción")
        self.assertEqual(tr.t("no.such.key"), "no.such.key")
        with self.assertRaises(ValueError):
            tr.set("fr")


class DetectLanguageTests(unittest.TestCase):
    def detect(self, env, loc=(None, None)):
        return i18n.detect_language(environ=env, getlocale=lambda: loc)

    def test_from_environment(self):
        self.assertEqual(self.detect({"LANG": "es_ES.UTF-8"}), "es")
        self.assertEqual(self.detect({"LANG": "es_MX.UTF-8"}), "es")
        self.assertEqual(self.detect({"LANG": "en_US.UTF-8"}), "en")
        self.assertEqual(self.detect({"LANGUAGE": "es:en", "LANG": "en_US.UTF-8"}), "es")

    def test_unsupported_falls_back_to_english(self):
        self.assertEqual(self.detect({"LANG": "fr_FR.UTF-8"}), "en")
        self.assertEqual(self.detect({}), "en")

    def test_windows_locale_names(self):
        self.assertEqual(self.detect({}, ("Spanish_Spain", "1252")), "es")
        self.assertEqual(self.detect({}, ("English_United States", "1252")), "en")
        self.assertEqual(self.detect({"LANG": "C"}, ("es_ES", "UTF-8")), "es")


if __name__ == "__main__":
    unittest.main()
