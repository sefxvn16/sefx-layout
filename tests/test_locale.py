"""Tests for language-file parity across formats and display strings in code."""

from __future__ import annotations

import json
import unittest

from helpers import Project

PO_HEAD = 'msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n\n'


class ParityTests(Project):
    def test_json_extra_and_missing(self):
        self.base()
        self.write("app/locale/en.json", json.dumps({"menu": {"start": "Start", "quit": "Quit"}}))
        self.write("app/locale/vi.json", json.dumps({"menu": {"start": "Bắt đầu"}, "x": "y"}))
        self.assertTrue(any("keys not in 'en'" in e for e in self.errors("locale")))
        self.assertTrue(any("missing" in w for w in self.warnings("locale")))

    def test_allow_skips_language_file(self):
        self.base({"allow": ["app/locale/vi.json"]})
        self.write("app/locale/en.json", json.dumps({"a": "A"}))
        self.write("app/locale/vi.json", json.dumps({"b": "B"}))
        self.write("app/locale/fr.json", json.dumps({"a": "A"}))
        self.assertEqual(self.errors("locale"), [])

    def test_godot_csv_empty_cell(self):
        self.base()
        self.write("app/locale/text.csv", "keys,en,vi\nMENU_START,Start,Bắt đầu\nMENU_QUIT,Quit,\n")
        self.assertTrue(any("[vi]" in w and "MENU_QUIT" in w for w in self.warnings("locale")))

    def test_po_with_template(self):
        self.base()
        self.write("app/locale/messages.pot", PO_HEAD + 'msgid "Start"\nmsgstr ""\n\nmsgid "Quit"\nmsgstr ""\n')
        self.write("app/locale/vi.po", PO_HEAD + 'msgid "Start"\nmsgstr "Bắt đầu"\n\nmsgid "Quit"\nmsgstr ""\n\nmsgid "Old"\nmsgstr "Cũ"\n')
        self.assertTrue(any("Old" in e for e in self.errors("locale")))
        self.assertTrue(any("untranslated" in w and "Quit" in w for w in self.warnings("locale")))

    def test_po_multiline_and_context(self):
        self.base()
        body = 'msgctxt "menu"\nmsgid ""\n"Start "\n"game"\nmsgstr "Start game"\n'
        self.write("app/locale/en.po", PO_HEAD + body)
        self.write("app/locale/vi.po", PO_HEAD + body.replace('msgstr "Start game"', 'msgstr "Chơi"'))
        self.assertEqual(self.errors("locale"), [])
        self.assertEqual(self.warnings("locale"), [])

    def test_android_strings(self):
        self.base()
        xml = '<resources><string name="start">{}</string>{}</resources>'
        self.write("app/res/values/strings.xml", xml.format("Start", '<string name="id" translatable="false">x</string>'))
        self.write("app/res/values-vi/strings.xml", xml.format("Bắt đầu", '<string name="extra">x</string>'))
        self.write("app/res/values-night/strings.xml", xml.format("x", ""))
        errs = self.errors("locale")
        self.assertEqual(len(errs), 1)
        self.assertIn("extra", errs[0])

    def test_apple_strings(self):
        self.base()
        self.write("app/App/en.lproj/Localizable.strings", '/* c */\n"start" = "Start";\n"quit" = "Quit";\n')
        self.write("app/App/vi.lproj/Localizable.strings", '"start" = "Bắt đầu";\n')
        self.assertTrue(any("quit" in w for w in self.warnings("locale")))

    def test_flutter_arb(self):
        self.base()
        self.write("app/lib/l10n/app_en.arb", json.dumps({"@@locale": "en", "start": "Start", "@start": {"description": "d"}}))
        self.write("app/lib/l10n/app_vi.arb", json.dumps({"@@locale": "vi", "start": "Bắt đầu", "more": "x"}))
        errs = self.errors("locale")
        self.assertEqual(len(errs), 1)
        self.assertIn("more", errs[0])

    def test_broken_json_is_error(self):
        self.base()
        self.write("app/locale/en.json", '{"a": "A"}')
        self.write("app/locale/vi.json", '{"a": ')
        self.assertTrue(any("cannot read JSON" in e for e in self.errors("locale")))


class CodeStringTests(Project):
    def setUp(self):
        super().setUp()

    def langs(self, profile: str) -> None:
        self.base({"sources": [{"path": "app", "profile": profile}]})
        self.write("app/locale/en.json", json.dumps({"a": "A"}))
        self.write("app/locale/vi.json", json.dumps({"a": "Á"}))

    def test_symbols_not_flagged_letters_flagged(self):
        self.langs("backend-cli")
        self.write("app/src/a.py", 'ARROW = "a → b × c — 5°C"\n')
        self.assertEqual(self.warnings("locale"), [])
        self.write("app/src/a.py", 'LABEL = "Bắt đầu"\n# "Bình luận"\n')
        warns = self.warnings("locale")
        self.assertEqual(len(warns), 1)
        self.assertIn("1 lines", warns[0])

    def test_godot_ui_heuristic(self):
        self.langs("game")
        self.write("app/src/menu.gd", 'button.text = "Play"\nlabel.text = "MENU_START"\nprint("Play")\n')
        self.write("app/src/menu.tscn", '[node name="L" type="Label"]\ntext = "Start game"\n')
        warns = self.warnings("locale-ui")
        self.assertEqual(len(warns), 2)
        self.assertTrue(any("menu.gd:1" in w and "1 lines" in w for w in warns))

    def test_web_ui_heuristic(self):
        self.langs("web-app")
        self.write("app/src/Btn.tsx", 'export const B = () => <button title="Start now">Start game</button>\nif (a > count && b < max) {}\n')
        warns = self.warnings("locale-ui")
        self.assertEqual(len(warns), 1)
        self.assertIn("Btn.tsx:1", warns[0])

    def test_no_language_set_no_code_check(self):
        self.base({"sources": [{"path": "app", "profile": "game"}]})
        self.write("app/src/menu.gd", 'button.text = "Play"\nx = "Bắt đầu"\n')
        self.assertEqual(self.warnings("locale") + self.warnings("locale-ui"), [])


if __name__ == "__main__":
    unittest.main()
