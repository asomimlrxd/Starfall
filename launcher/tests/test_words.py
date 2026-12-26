# Orbitals PC Recomp, a work based on SwitchRecomp by MZ Labs. GNU AGPL v3.0 with the additional terms of NOTICE.txt (LICENSE.txt).
"""The launcher's languages: every file has the same texts, and a text is found whole, in capitals, with its values and by its parts."""
import unittest

from launcher import words

CODES = [code for code in words.LANGUAGES if code not in ("auto", "en")]


class Words(unittest.TestCase):
    def tearDown(self):
        words.use("en")

    def test_every_language_has_the_same_texts(self):
        texts = {code: words.read(code) for code in CODES}
        for code in CODES:
            self.assertEqual(texts[code].keys(), texts[CODES[0]].keys(), code)
            for english, own in texts[code].items():
                self.assertTrue(own.strip(), (code, english))
                own.format(*range(english.count("{")))   # a value that English does not have would stop the page that says it

    def test_a_text_is_found_whole_in_capitals_with_values_and_by_parts(self):
        words.use("pt")
        for english, own in (("Settings", "Definições"), ("SETTINGS", "DEFINIÇÕES"), ("Step 3 of 7", "Passo 3 de 7"), ("1 204 failed", "1 204 falharam"),
                             ("Settings saved. Settings saved.", "Definições guardadas. Definições guardadas."),
                             ("Settings\nTools", "Definições\nFerramentas"), ("Settings · Tools", "Definições · Ferramentas"),
                             ("error: ninja failed", "error: ninja failed"), ("", "")):
            self.assertEqual(words.tr(english), own)

    def test_english_and_an_unknown_language(self):
        words.use("en")
        self.assertEqual(words.tr("Settings"), "Settings")
        words.use("xx")   # (the system's language, whatever it is)
        self.assertIn(words.system(), words.LANGUAGES)


if __name__ == "__main__":
    unittest.main()
