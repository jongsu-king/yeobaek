import ast
import re
import string
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

import flet as ft

from yeobaek.app import Workspace, main, system_language
from yeobaek.i18n import LANGUAGES, MESSAGES, current_language, language_for, set_language, t
from yeobaek.notes import TEMPLATES, template_note
from yeobaek.previews import SheetPage
from yeobaek.store import Store

PROJECT = Path(__file__).resolve().parent.parent
HANGUL = re.compile(r"[\u1100-\u11ff\u3130-\u318f\ua960-\ua97f\uac00-\ud7ff]")
KEY_ARGUMENT = {"t": 0, "_require": 1, "_checked_text": 1, "set_drive_status": 0}


def forms(message):
    return message if isinstance(message, tuple) else (message,)


def placeholders(text):
    return {name for _, name, _, _ in string.Formatter().parse(text) if name is not None}


def app_sources():
    paths = [PROJECT / "main.py", *sorted((PROJECT / "yeobaek").glob("*.py")),
             *sorted((PROJECT / "mobile_auth/src").rglob("*.py"))]
    return {path: ast.parse(path.read_text(encoding="utf-8")) for path in paths if path.name != "i18n.py"}


class LanguageTestCase(unittest.TestCase):
    def setUp(self):
        self.addCleanup(set_language, current_language())


class MessageTableTests(LanguageTestCase):
    def test_every_message_has_a_text_in_every_language(self):
        for key, message in MESSAGES.items():
            with self.subTest(key=key):
                self.assertEqual(set(message), set(LANGUAGES))
                for text in message.values():
                    self.assertTrue(all(form.strip() for form in forms(text)))

    def test_languages_use_the_same_values(self):
        for key, message in MESSAGES.items():
            with self.subTest(key=key):
                expected = placeholders(message["ko"])
                *singular, general = forms(message["en"])
                self.assertEqual(placeholders(general) - {"count"}, expected - {"count"})
                self.assertEqual("count" in placeholders(general), "count" in expected)
                for form in singular:
                    self.assertLessEqual(placeholders(form), expected)

    def test_a_korean_count_has_singular_and_plural_in_english(self):
        for key, message in MESSAGES.items():
            with self.subTest(key=key):
                self.assertIsInstance(message["ko"], str)
                if "count" in placeholders(message["ko"]):
                    self.assertEqual(len(forms(message["en"])), 2)

    def test_english_texts_contain_no_korean(self):
        for key, message in MESSAGES.items():
            with self.subTest(key=key):
                self.assertFalse(any(HANGUL.search(form) for form in forms(message["en"])))

    def test_no_korean_text_is_left_in_the_code(self):
        for path, tree in app_sources().items():
            left = [f"{path.name}:{node.lineno} {node.value!r}" for node in ast.walk(tree)
                    if isinstance(node, ast.Constant) and isinstance(node.value, str) and HANGUL.search(node.value)]
            self.assertEqual(left, [])

    def test_code_and_table_use_the_same_keys(self):
        constants = set()
        for path, tree in app_sources().items():
            for node in ast.walk(tree):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    constants.add(node.value)
                if not isinstance(node, ast.Call):
                    continue
                name = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                position = KEY_ARGUMENT.get(name)
                if position is None or not isinstance(node.args[position], ast.Constant):
                    continue
                key = node.args[position].value
                with self.subTest(place=f"{path.name}:{node.lineno}", key=key):
                    self.assertIn(key, MESSAGES)
                    given = {keyword.arg for keyword in node.keywords}
                    needed = set().union(*(placeholders(form) for text in MESSAGES[key].values() for form in forms(text)))
                    if isinstance(MESSAGES[key]["en"], tuple):
                        needed.add("count")
                    self.assertEqual(given, needed)
        self.assertEqual(set(MESSAGES) - constants, set())


class TextTests(LanguageTestCase):
    def test_english_counts(self):
        set_language("en")
        for key, one, many in (
            ("list.count", "1 note", "0 notes"),
            ("list.attachments", "1 attachment", "0 attachments"),
            ("editor.characters", "1 character", "0 characters"),
            ("find.count", "1 match", "0 matches"),
            ("import.done", "1 note imported.", "0 notes imported."),
            ("attachment.added", "1 file attached.", "0 files attached."),
        ):
            with self.subTest(key=key):
                self.assertEqual(t(key, count=1), one)
                self.assertEqual(t(key, count=0), many)
        self.assertEqual(t("attachment.size", count=1), "1 byte")
        self.assertEqual(t("attachment.size", count=31262), "31,262 bytes")
        self.assertEqual(t("sheet.rows", count=1, first=25, last=25), "Row 25")
        self.assertEqual(t("sheet.rows", count=24, first=1, last=24), "Rows 1–24")

    def test_korean_counts_have_one_form(self):
        set_language("ko")
        self.assertEqual([t("list.count", count=count) for count in (0, 1, 5)], ["노트 0개", "노트 1개", "노트 5개"])
        self.assertEqual(t("sheet.columns", count=1, first="A", last="A"), "열 A–A")

    def test_braces_in_a_file_name_are_kept(self):
        set_language("en")
        self.assertEqual(t("export.missing", name="{0}{x}.pdf").split(" is ")[0], "{0}{x}.pdf")

    def test_only_korean_systems_start_in_korean(self):
        for code in ("ko", "ko_KR", "ko-KR", "KO", "ko_KR.UTF-8", "Korean_Korea.949"):
            self.assertEqual(language_for(code), "ko", code)
        for code in ("en", "en-US", "ja_JP", "kok", "C", "C.UTF-8", "", None):
            self.assertEqual(language_for(code), "en", code)

    def test_unknown_language_is_refused(self):
        with self.assertRaises(ValueError):
            set_language("fr")
        self.assertIn(current_language(), LANGUAGES)

    def test_templates_follow_the_language(self):
        for language in LANGUAGES:
            set_language(language)
            for key in TEMPLATES:
                note = template_note(key)
                with self.subTest(language=language, key=key):
                    self.assertIn("- [ ] ", note["body"])
                    self.assertEqual(bool(HANGUL.search(note["title"])), language == "ko")

    def test_stored_records_do_not_depend_on_the_language(self):
        with tempfile.TemporaryDirectory() as directory:
            store = Store(Path(directory) / "notes.sqlite3")
            store.put("note", {"title": "기록", "body": "본문", "tags": ["업무"]})
            before = store.operations()
            for language in LANGUAGES:
                store.set_setting("language", language)
                set_language(language)
                self.assertEqual(store.operations(), before)


class LanguageInterfaceTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.addCleanup(set_language, current_language())
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.page = SimpleNamespace(
            platform=ft.PagePlatform.MACOS, width=1120, title=None,
            update=Mock(), show_dialog=Mock(), pop_dialog=Mock(),
        )

    def workspace(self):
        workspace = Workspace(self.page, Path(self.directory.name))
        workspace.refresh_data()
        return workspace

    def open_note(self, workspace, **note):
        revision = workspace.store.put("note", note)
        workspace.refresh_data()
        workspace.selected_id = revision["entity"]["id"]
        workspace.change_editor()
        workspace.build_list()
        return revision["entity"]["id"]

    async def test_choice_in_settings_changes_the_screen_and_is_kept(self):
        set_language("ko")
        workspace = self.workspace()
        note_id = self.open_note(workspace, title="Fixture", body="a")
        workspace.search.value = "fix"
        self.assertEqual(workspace.list_count.value, "노트 1개")
        workspace.settings_dialog()
        picker = next(control for control in self.page.show_dialog.call_args.args[0].content.controls
                      if isinstance(control, ft.Dropdown))
        self.assertEqual((picker.value, [option.key for option in picker.options]), ("ko", ["ko", "en"]))
        picker.value = "en"
        await picker.on_select(None)
        self.page.pop_dialog.assert_called_once()
        self.assertEqual(self.page.title, "Yeobaek · My notes")
        self.assertEqual(workspace.list_title.value, "All notes")
        self.assertEqual(workspace.list_count.value, "1 note")
        self.assertEqual(workspace.characters.value, "1 character")
        self.assertEqual(workspace.drive_status, "Connect sync")
        self.assertEqual((workspace.selected_id, workspace.search.value), (note_id, "fix"))
        self.assertIs(workspace.screen.content.controls[0], workspace.sidebar)

        set_language("ko")
        self.assertEqual(self.workspace().list_title.value, "All notes")

    async def test_unsaved_text_is_stored_before_the_language_changes(self):
        set_language("ko")
        workspace = self.workspace()
        self.open_note(workspace, title="Fixture", body="before")
        workspace.body.value = "after"
        await workspace.changed()
        await workspace.change_language("en")
        self.assertEqual(workspace.store.notes()[0]["body"], "after")
        self.assertEqual(workspace.body.value, "after")
        self.assertIsNone(workspace.draft)

    async def test_failed_save_keeps_the_text_and_the_language(self):
        set_language("ko")
        workspace = self.workspace()
        self.open_note(workspace, title="Fixture", body="before")
        workspace.body.value = "after"
        await workspace.changed()
        with patch.object(workspace.store, "put", side_effect=OSError("disk full")):
            await workspace.change_language("en")
        self.assertEqual(current_language(), "ko")
        self.assertIsNone(workspace.store.setting("language"))
        self.assertEqual(workspace.body.value, "after")
        self.assertIsNotNone(workspace.draft)

    async def test_sync_status_follows_the_language(self):
        set_language("ko")
        workspace = self.workspace()
        workspace.set_drive_status("drive.partly_synced", count=1)
        self.assertEqual(workspace.drive_text.value, "일부 동기화 · 읽지 못한 기록 1개")
        await workspace.change_language("en")
        self.assertEqual(workspace.drive_text.value, "Partly synced · 1 unreadable record")

    async def test_notebook_heading_and_missing_notebook_name_in_english(self):
        set_language("en")
        workspace = self.workspace()
        headings = [text.value for row in workspace.nav_rows() if isinstance(row, ft.Row)
                    for text in row.controls if isinstance(text, ft.Text)]
        self.assertEqual(headings, ["Notebooks"])
        workspace.view = "book:missing"
        self.assertEqual(workspace.view_name(), "Notebook")

    async def test_table_ranges_in_english(self):
        set_language("en")
        workspace = self.workspace()
        for rows, width, expected in (
            ((("a", "b"), ("c", "d")), 2, ["Rows 1–2", "Columns A–B"]),
            ((("a",),), 1, ["Row 1", "Column A"]),
        ):
            controls = workspace.sheet_controls(None, SheetPage((), rows, width, False, False), 0, 0, 0)
            texts = [control.value for control in controls[0].controls if isinstance(control, ft.Text)]
            self.assertEqual(texts, expected)

    async def test_first_system_language_decides(self):
        for codes, expected in ((["ko", "en"], "ko"), (["en", "ko"], "en"), (["ja", "ko"], "en")):
            info = SimpleNamespace(locales=[ft.Locale(code) for code in codes])
            page = SimpleNamespace(get_device_info=AsyncMock(return_value=info))
            self.assertEqual(await system_language(page), expected)

    async def test_missing_device_information_falls_back_to_the_process_locale(self):
        for answer in ({"return_value": None}, {"side_effect": RuntimeError("no window")}):
            page = SimpleNamespace(get_device_info=AsyncMock(**answer))
            for name, expected in (("ko_KR.UTF-8", "ko"), ("C", "en")):
                with patch("yeobaek.app.locale.setlocale", return_value=name):
                    self.assertEqual(await system_language(page), expected)

    async def test_start_uses_the_stored_choice_before_the_system_language(self):
        async def start():
            page = Mock(platform=ft.PagePlatform.MACOS, width=1120)
            page.get_device_info = AsyncMock(return_value=SimpleNamespace(locales=[ft.Locale("ko", "KR")]))
            with patch.dict("os.environ", {"YEOBAEK_DATA_DIR": self.directory.name}):
                await main(page)
            return page.title

        self.assertEqual(await start(), "여백 · 내 노트")
        Store(Path(self.directory.name) / "Yeobaek/notes.sqlite3").set_setting("language", "en")
        self.assertEqual(await start(), "Yeobaek · My notes")


if __name__ == "__main__":
    unittest.main()
