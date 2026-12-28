import asyncio
import base64
import binascii
import inspect
import json
import locale
import mimetypes
import os
import re
import sqlite3
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import flet as ft

from .drive import AuthenticationError, DriveSession
from .exports import atomic_write_file, export_note_zip
from .i18n import LANGUAGES, current_language, language_for, set_language, t
from .notes import (
    TEMPLATES, attachment_filename, attachment_link, attachment_links, folded,
    matches_query, parse_query, read_note, task_lines, template_note, without_attachment_links,
)
from .previews import (
    PDFPage, SHEET_COLUMNS, SHEET_ROWS, preview_kind, raster_pdf_page, sheet_page, spreadsheet_column, text_pdf_page,
)
from .store import ATTACHMENT_MAX_BYTES, Store

PINE = "#173C33"
LIME = "#D9ED9D"
PAPER = "#FFFEFA"
PANEL = "#F4F6F0"
LINE = "#E2E8DE"
INK = "#21382C"
MUTED = "#5F7467"
SIDEBAR_TEXT = "#D6E4D8"
MOBILE = (ft.PagePlatform.ANDROID, ft.PagePlatform.IOS)
VIEWS = {
    "all": "view.all", "pinned": "view.pinned", "tasks": "view.tasks",
    "unfiled": "view.unfiled", "trash": "view.trash",
}
SORTS = {"updated": "sort.updated", "created": "sort.created", "title": "sort.title"}


@dataclass(frozen=True)
class InlineAttachment:
    note_id: str
    name: str
    digest: str
    reference: str
    kind: str
    content: bytes


def title_of(note):
    return note["title"].strip() or t("note.untitled")


def day(timestamp):
    return datetime.fromtimestamp(timestamp / 1000).strftime("%Y.%m.%d")


def heading(value, size=20):
    return ft.Text(value, size=size, weight=ft.FontWeight.BOLD, color=INK)


def action(name, callback, icon=None, *, primary=False):
    if primary:
        return ft.Button(name, icon=icon, bgcolor=PINE, color=PAPER, on_click=callback)
    return ft.TextButton(name, icon=icon, on_click=callback)


def icon_button(icon, label, callback, color=MUTED):
    return ft.IconButton(icon, tooltip=label, icon_color=color, on_click=callback)


def note_button(label, icon, handler, *, active=False):
    return ft.Container(
        ft.Row([ft.Icon(icon, color=LIME if active else "#AEC7B6", size=17),
                ft.Text(label, color=SIDEBAR_TEXT, expand=True, max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS, weight=ft.FontWeight.W_500)], spacing=10),
        padding=ft.Padding.symmetric(horizontal=10, vertical=9),
        bgcolor="#2C5345" if active else None,
        border_radius=8, on_click=handler, ink=True,
    )


class Workspace:
    def __init__(self, page, data_dir):
        self.page = page
        self.data_dir = data_dir
        self.store = Store(data_dir / "notes.sqlite3")
        chosen_language = self.store.setting("language")
        if chosen_language in LANGUAGES:
            set_language(chosen_language)
        self.drive = DriveSession(self.store)
        self.file_picker = ft.FilePicker()
        self.url_launcher = ft.UrlLauncher()
        self.share = ft.Share() if page.platform != ft.PagePlatform.LINUX else None
        self.mobile_auth = None
        self.mobile_pdf = None
        self.inline_attachment = None
        self.inline_revision = 0
        self.drive_busy = False
        self.drive_state = "drive.not_connected", {}
        self.sync_requested = asyncio.Event()
        self.selected_id = None
        self.editor_parents = []
        self.editor_values = ("", "")
        self.draft = None
        self.save_task = None
        self.closing = False
        self.view = "all"
        self.stage = "list"
        self.previewing = False
        self.sort_key = self.store.setting("note-sort") or "updated"
        self.notes = []
        self.books = {}
        self.screen = ft.SafeArea(ft.Container(), expand=True)
        self.build_screen()

    def build_screen(self):
        """Create every control in the current language and put them on the screen."""
        self.list_title = heading(t("view.all"), 23)
        self.list_count = ft.Text(color=MUTED, size=11)
        self.sort = ft.PopupMenuButton(icon=ft.Icons.SORT, tooltip=t("sort.change"))
        self.search = ft.TextField(
            hint_text=t("search.title"), prefix_icon=ft.Icons.SEARCH, dense=True,
            border_color=LINE, bgcolor=PAPER, border_radius=9,
            on_change=self.refresh_list, text_size=13,
            suffix=icon_button(ft.Icons.HELP_OUTLINE, t("search.help"), self.handler(self.search_help)),
        )
        self.cards = ft.ListView(expand=True, spacing=5, padding=ft.Padding.only(bottom=12))
        self.nav = ft.Column(spacing=3, expand=True, scroll=ft.ScrollMode.AUTO)
        self.drive_text = ft.Text(self.drive_status, size=11, color="#BED2C2", max_lines=2)
        self.title = ft.TextField(
            hint_text=t("note.untitled"), border=ft.InputBorder.NONE, text_size=34,
            color=INK, text_style=ft.TextStyle(weight=ft.FontWeight.BOLD),
            content_padding=0, on_change=self.changed, on_blur=self.save,
        )
        self.body = ft.TextField(
            hint_text=t("editor.body_hint"), border=ft.InputBorder.NONE,
            multiline=True, min_lines=12, text_size=16, color=INK,
            content_padding=0, on_change=self.changed, on_blur=self.save,
            smart_dashes_type=False, smart_quotes_type=False,
        )
        self.preview = ft.Column(spacing=10, visible=False)
        self.editor_header = ft.Row(spacing=4)
        self.toolbar = ft.Row(spacing=1, scroll=ft.ScrollMode.AUTO)
        self.tags = ft.Row(wrap=True, spacing=7, run_spacing=5)
        self.attachments = ft.Row(wrap=True, spacing=7, run_spacing=6, visible=False)
        self.inline_preview = ft.Container(
            visible=False, padding=12, bgcolor=PANEL, border_radius=9,
            border=ft.Border.all(1, LINE),
        )
        self.note_date = ft.Text(color=MUTED, size=11)
        self.editor_state = ft.Text(color=MUTED, size=11, expand=True)
        self.characters = ft.Text(color=MUTED, size=11)
        self.find_status = ft.Text(color=MUTED, size=11)
        self.find_query = ft.TextField(
            hint_text=t("find.title"), dense=True, expand=True, border_color=LINE,
            on_change=self.update_find_count, on_submit=self.handler(self.find_text),
        )
        self.find_bar = ft.Container(
            ft.Row([
                self.find_query, self.find_status,
                icon_button(ft.Icons.KEYBOARD_ARROW_UP, t("find.previous"), self.handler(self.find_text, True)),
                icon_button(ft.Icons.KEYBOARD_ARROW_DOWN, t("find.next"), self.handler(self.find_text)),
                icon_button(ft.Icons.CLOSE, t("find.close"), self.handler(self.close_find)),
            ], spacing=2),
            padding=ft.Padding.symmetric(horizontal=12, vertical=6), visible=False,
        )
        self.empty = self.empty_editor()
        self.editor = self.editor_panel()
        self.editor_host = ft.Container(expand=True, bgcolor=PAPER)
        self.sidebar = self.sidebar_panel()
        self.list_panel = self.notes_panel()
        self.screen.content = ft.Row([self.sidebar, self.list_panel, self.editor_host],
                                     expand=True, spacing=0, vertical_alignment=ft.CrossAxisAlignment.STRETCH)

    @property
    def narrow(self):
        return (self.page.width or 1100) < 850 or self.page.platform in MOBILE

    @property
    def note(self):
        return next((note for note in self.notes if note["id"] == self.selected_id), None)

    def handler(self, callback, *args):
        async def call(_):
            try:
                result = callback(*args)
                if inspect.isawaitable(result):
                    await result
            except Exception as exc:
                self.message(str(exc) or t("app.action_failed"))
        return call

    def message(self, message):
        self.page.show_dialog(ft.SnackBar(ft.Text(message, color=PAPER), bgcolor=PINE))

    def sidebar_panel(self):
        emblem = ft.Container(
            ft.Icon(ft.Icons.AUTO_STORIES_OUTLINED, size=23, color=PINE),
            bgcolor=LIME, border_radius=11, padding=9,
        )
        brand = ft.Row([emblem, ft.Text(t("app.name"), color=PAPER, size=25, weight=ft.FontWeight.BOLD)], spacing=11)
        new = ft.Button(t("nav.new_note"), icon=ft.Icons.ADD, bgcolor=LIME, color=PINE, height=44,
                        on_click=self.handler(self.new_note))
        templates = note_button(t("nav.templates"), ft.Icons.DASHBOARD_OUTLINED, self.handler(self.templates_dialog))
        cloud = ft.Container(
            ft.Row([ft.Icon(ft.Icons.CLOUD_OUTLINED, color=LIME, size=19),
                    ft.Column([ft.Text("Google Drive", color=PAPER, weight=ft.FontWeight.W_600, size=13),
                               self.drive_text], spacing=1, expand=True),
                    ft.Icon(ft.Icons.CHEVRON_RIGHT, color=SIDEBAR_TEXT, size=16)], spacing=8),
            bgcolor="#24493E", border_radius=9, padding=10, ink=True,
            on_click=self.handler(self.drive_dialog),
        )
        settings = note_button(t("nav.settings"), ft.Icons.SETTINGS_OUTLINED, self.handler(self.settings_dialog))
        return ft.Container(
            ft.Column([brand, ft.Container(height=6), new, templates, self.nav, cloud, settings],
                      spacing=11, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            width=224, bgcolor=PINE, padding=ft.Padding(15, 24, 15, 14),
        )

    def notes_panel(self):
        self.list_menu = icon_button(ft.Icons.MENU, t("nav.menu"), self.handler(self.show_navigation))
        self.list_new = icon_button(ft.Icons.ADD, t("nav.new_note"), self.handler(self.new_note))
        self.book_manage = icon_button(ft.Icons.EDIT_OUTLINED, t("notebook.rename"), self.handler(self.rename_notebook))
        title_row = ft.Row([self.list_menu, ft.Container(self.list_title, expand=True), self.book_manage, self.list_new], spacing=4)
        options = ft.Row([self.list_count, self.sort], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
        return ft.Container(
            ft.Column([title_row, self.search, options, self.cards],
                      expand=True, spacing=9, horizontal_alignment=ft.CrossAxisAlignment.STRETCH),
            width=303, bgcolor=PANEL, border=ft.Border.only(right=ft.BorderSide(1, LINE)),
            padding=ft.Padding(14, 19, 14, 0),
        )

    def editor_panel(self):
        paper = ft.Column([self.note_date, self.title, self.tags, self.attachments, self.inline_preview,
                           ft.Container(height=8), self.body, self.preview],
                          spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)
        self.paper = ft.Container(paper, padding=ft.Padding(45, 39, 45, 18))
        scroll = ft.Column([self.paper], expand=True, scroll=ft.ScrollMode.AUTO,
                           horizontal_alignment=ft.CrossAxisAlignment.STRETCH, spacing=0)
        footer = ft.Container(ft.Row([self.editor_state, self.characters], spacing=8), padding=ft.Padding.symmetric(horizontal=18, vertical=8))
        return ft.Column([
            ft.Container(self.editor_header, height=54, padding=ft.Padding.symmetric(horizontal=12)),
            ft.Divider(height=1, color=LINE),
            ft.Container(self.toolbar, height=45, padding=ft.Padding.symmetric(horizontal=12)),
            ft.Divider(height=1, color=LINE), self.find_bar, scroll, ft.Divider(height=1, color=LINE), footer,
        ], spacing=0, expand=True, horizontal_alignment=ft.CrossAxisAlignment.STRETCH)

    def empty_editor(self):
        return ft.Container(
            ft.Column([
                ft.Container(ft.Icon(ft.Icons.EDIT_NOTE, color=PINE, size=38),
                             padding=13, bgcolor="#E9F0DF", border_radius=16),
                heading(t("editor.empty_title"), 23),
                ft.Text(t("editor.empty_hint"), size=13, color=MUTED, text_align=ft.TextAlign.CENTER),
                action(t("nav.new_note"), self.handler(self.new_note), ft.Icons.ADD, primary=True),
            ], tight=True, spacing=13, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            alignment=ft.Alignment.CENTER, padding=24, expand=True,
        )

    def refresh_data(self):
        self.notes = self.store.notes()
        self.books = {book["id"]: book for book in self.store.notebooks() if not book["deleted_at"]}

    def write_revision(self, kind, patch, parents=None):
        revision = self.store.put(kind, patch, parents=parents)
        self.sync_requested.set()
        return revision

    def update_layout(self, _=None):
        self.sidebar.visible = not self.narrow
        self.list_panel.visible = not self.narrow or self.stage == "list"
        self.list_panel.expand = self.narrow
        self.list_panel.width = None if self.narrow else 303
        self.editor_host.visible = not self.narrow or self.stage == "editor"
        self.list_menu.visible = self.narrow
        self.list_new.visible = self.narrow
        self.paper.padding = ft.Padding(20, 25, 20, 12) if self.narrow else ft.Padding(45, 39, 45, 18)
        if self.editor_header.controls:
            self.editor_header.controls[0].visible = self.narrow
        self.page.update()

    def nav_rows(self, mobile=False):
        select = self.handler
        active_count = sum(not note["deleted_at"] for note in self.notes)
        icons = {
            "all": ft.Icons.NOTES, "pinned": ft.Icons.STAR_BORDER, "tasks": ft.Icons.CHECKLIST,
            "unfiled": ft.Icons.INBOX_OUTLINED, "trash": ft.Icons.DELETE_OUTLINE,
        }
        rows = [note_button(t(label) + (f"  {active_count}" if name == "all" else ""), icons[name],
                            select(self.set_view, name, mobile), active=self.view == name)
                for name, label in VIEWS.items()]
        rows += [ft.Divider(color="#3F6155"), ft.Row([
            ft.Text(t("nav.notebooks"), color="#BED2C2", size=11, weight=ft.FontWeight.BOLD, expand=True),
            icon_button(ft.Icons.ADD, t("nav.add_notebook"), select(self.add_notebook, mobile), SIDEBAR_TEXT),
        ])]
        for book_id, book in sorted(self.books.items(), key=lambda entry: folded(entry[1]["name"])):
            rows.append(note_button(book["name"], ft.Icons.FOLDER_OUTLINED, select(self.set_view, "book:" + book_id, mobile),
                                    active=self.view == "book:" + book_id))
        tags = sorted({tag for note in self.notes if not note["deleted_at"] for tag in note["tags"]})
        if tags:
            rows += [ft.Divider(color="#3F6155"), ft.Text(t("nav.tags"), color="#BED2C2", size=11, weight=ft.FontWeight.BOLD)]
            rows.extend(note_button(tag, ft.Icons.TAG, select(self.set_view, "tag:" + tag, mobile),
                                    active=self.view == "tag:" + tag) for tag in tags)
        return rows

    def show_navigation(self):
        rows = self.nav_rows(mobile=True)
        rows.extend([
            ft.Divider(color="#3F6155"),
            note_button(t("nav.templates"), ft.Icons.DASHBOARD_OUTLINED, self.handler(self.templates_dialog, True)),
            note_button("Google Drive", ft.Icons.CLOUD_OUTLINED, self.handler(self.drive_dialog, True)),
            note_button(t("nav.settings"), ft.Icons.SETTINGS_OUTLINED, self.handler(self.settings_dialog, True)),
        ])
        self.page.show_dialog(ft.AlertDialog(
            title=ft.Text(t("app.name"), color=PAPER, weight=ft.FontWeight.BOLD), bgcolor=PINE,
            content=ft.Container(ft.Column(rows, scroll=ft.ScrollMode.AUTO, spacing=3), width=265, height=390),
            actions=[ft.TextButton(t("button.close"), style=ft.ButtonStyle(color=LIME), on_click=self.handler(self.page.pop_dialog))],
        ))

    def view_name(self):
        if self.view.startswith("book:"):
            return self.books.get(self.view[5:], {}).get("name", t("notebook.fallback"))
        if self.view.startswith("tag:"):
            return "# " + self.view[4:]
        return t(VIEWS[self.view])

    def book_name(self, book_id):
        return self.books.get(book_id, {}).get("name", t("view.unfiled"))

    def matches(self):
        query = parse_query(self.search.value or "")
        selected = []
        for note in self.notes:
            if bool(note["deleted_at"]) != (self.view == "trash"):
                continue
            if self.view == "pinned" and not note["pinned"]:
                continue
            if self.view == "tasks" and not any(task[2] == " " for _, task in task_lines(note["body"])):
                continue
            if self.view == "unfiled" and note["notebook_id"] in self.books:
                continue
            if self.view.startswith("book:") and note["notebook_id"] != self.view[5:]:
                continue
            if self.view.startswith("tag:") and self.view[4:] not in note["tags"]:
                continue
            if not query or matches_query(note, self.book_name(note["notebook_id"]), query):
                selected.append(note)
        if self.sort_key == "title":
            return sorted(selected, key=lambda note: folded(title_of(note)))
        date_key = "created_at" if self.sort_key == "created" else "updated_at"
        return sorted(selected, key=lambda note: note[date_key], reverse=True)

    def build_list(self):
        self.list_title.value = self.view_name()
        notes = self.matches()
        self.list_count.value = t("list.count", count=len(notes))
        self.book_manage.visible = self.view.startswith("book:") and self.view[5:] in self.books
        self.sort.tooltip = t(SORTS.get(self.sort_key, "sort.updated"))
        self.sort.items = [
            ft.PopupMenuItem(content=t(label), checked=key == self.sort_key,
                             on_click=self.handler(self.change_sort, key))
            for key, label in SORTS.items()
        ]
        cards = []
        for note in notes:
            selected = self.selected_id == note["id"]
            header = [ft.Text(title_of(note), weight=ft.FontWeight.W_700, color=INK,
                              size=14, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, expand=True)]
            if note["pinned"]:
                header.append(ft.Icon(ft.Icons.STAR, size=13, color="#6B8B50"))
            snippet = " ".join(without_attachment_links(note["body"]).split())
            if not snippet:
                count = len(attachment_links(note["body"]))
                snippet = t("list.attachments", count=count) if count else t("list.no_text")
            meta = day(note["updated_at"])[5:] + "  ·  " + self.book_name(note["notebook_id"])
            card = ft.Container(
                ft.Column([ft.Row(header), ft.Text(snippet[:250], size=12, color=MUTED, max_lines=2,
                                                   overflow=ft.TextOverflow.ELLIPSIS),
                           ft.Text(meta, size=10, color=MUTED)], spacing=5),
                padding=12, bgcolor="#E8F0E1" if selected else PAPER,
                border=ft.Border.all(1, "#D2E2C9" if selected else LINE), border_radius=9,
                on_click=self.handler(self.select_note, note["id"]), ink=True,
            )
            cards.append(card)
        if not cards:
            cards.append(ft.Container(ft.Text(t("list.no_results") if self.search.value else t("list.empty"),
                                              size=13, color=MUTED, text_align=ft.TextAlign.CENTER), padding=20))
        self.cards.controls = cards
        self.nav.controls = self.nav_rows()

    async def refresh_list(self, _=None):
        self.build_list()
        self.page.update()

    async def change_sort(self, key):
        self.sort_key = key
        self.store.set_setting("note-sort", key)
        await self.refresh_list()

    def search_help(self):
        tips = [
            t("search.help_scope"),
            t("search.help_fields"),
            t("search.help_filters"),
            t("search.help_exclude"),
        ]
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("search.title")),
            content=ft.Column([ft.Text(tip, selectable=True) for tip in tips], tight=True),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    def change_editor(self, *, load=True):
        note = self.note
        self.editor_host.content = self.editor if note else self.empty
        if note is None:
            self.close_inline_preview()
            self.find_bar.visible = False
            return
        if load:
            heads = self.store.heads(note["id"])
            self.editor_parents = [heads[0]["id"]] if heads else []
            self.editor_values = (note["title"], note["body"])
            self.title.value, self.body.value = self.editor_values
            self.title.selection = None
            self.body.selection = None
        deleted = bool(note["deleted_at"])
        self.title.read_only = deleted
        self.body.read_only = deleted
        self.note_date.value = day(note["created_at"])
        self.editor_header.controls = [
            icon_button(ft.Icons.ARROW_BACK, t("editor.back"), self.handler(self.back_to_list)),
            ft.Icon(ft.Icons.FOLDER_OUTLINED, color=MUTED, size=18),
            ft.Container(action(self.book_name(note["notebook_id"]), self.handler(self.move_dialog)),
                         expand=True, alignment=ft.Alignment.CENTER_LEFT),
            icon_button(ft.Icons.STAR if note["pinned"] else ft.Icons.STAR_BORDER,
                        t("view.pinned"), self.handler(self.patch, {"pinned": not note["pinned"]})),
            icon_button(ft.Icons.MORE_HORIZ, t("menu.title"), self.handler(self.note_menu)),
        ]
        self.editor_header.controls[0].visible = self.narrow
        self.editor_header.controls[2].disabled = deleted
        self.editor_header.controls[3].disabled = deleted
        self.toolbar.controls = [
            action(t("editor.preview") if not self.previewing else t("editor.edit"), self.handler(self.toggle_preview),
                   ft.Icons.VISIBILITY_OUTLINED if not self.previewing else ft.Icons.EDIT_OUTLINED),
            icon_button(ft.Icons.ATTACH_FILE, t("editor.attach"), self.handler(self.attach_files)),
            icon_button(ft.Icons.FUNCTIONS, t("editor.formula"), self.handler(self.formula_dialog)),
            icon_button(ft.Icons.FORMAT_BOLD, t("editor.bold"), self.handler(self.format_body, "**", "**")),
            icon_button(ft.Icons.FORMAT_ITALIC, t("editor.italic"), self.handler(self.format_body, "*", "*")),
            icon_button(ft.Icons.TITLE, t("editor.heading"), self.handler(self.format_body, "## ")),
            icon_button(ft.Icons.FORMAT_LIST_BULLETED, t("editor.list"), self.handler(self.format_body, "- ")),
            icon_button(ft.Icons.CHECK_BOX_OUTLINED, t("editor.checklist"), self.handler(self.format_body, "- [ ] ")),
            icon_button(ft.Icons.FORMAT_QUOTE, t("editor.quote"), self.handler(self.format_body, "> ")),
            icon_button(ft.Icons.CODE, t("editor.code"), self.handler(self.format_body, "`", "`")),
        ]
        self.toolbar.controls[1].disabled = deleted
        for control in self.toolbar.controls[2:]:
            control.disabled = deleted or self.previewing
        self.tags.controls = [
            ft.TextButton("# " + tag, on_click=self.handler(self.tag_dialog, tag), disabled=deleted)
            for tag in note["tags"]
        ]
        if not deleted:
            self.tags.controls.append(action(t("tag.add_title"), self.handler(self.tag_dialog), ft.Icons.ADD))
        self.body.visible = not self.previewing
        self.preview.visible = self.previewing
        self.render_attachments()
        if self.previewing:
            self.render_preview()
        conflicts = self.store.conflicts(note["id"])
        self.editor_state.value = t("editor.conflict") if conflicts else (
            t("view.trash") if deleted else t("editor.saved"))
        self.characters.value = t("editor.characters", count=len(self.body.value))
        if self.find_bar.visible:
            self.find_status.value = t("find.count", count=len(self.find_matches())) if self.find_query.value else ""

    async def select_note(self, note_id):
        if not await self.save():
            return
        self.selected_id = note_id
        self.find_bar.visible = False
        self.previewing = False
        self.stage = "editor"
        self.change_editor()
        self.build_list()
        self.update_layout()

    async def set_view(self, view, close_dialog=False):
        if not await self.save():
            return
        if close_dialog:
            self.page.pop_dialog()
        self.view = view
        self.find_bar.visible = False
        self.search.value = ""
        self.stage = "list"
        matches = self.matches()
        self.selected_id = matches[0]["id"] if matches else None
        self.previewing = False
        self.change_editor()
        self.build_list()
        self.update_layout()

    async def back_to_list(self):
        if await self.save():
            self.stage = "list"
            self.find_bar.visible = False
            self.update_layout()

    async def new_note(self, initial=None):
        if not await self.save():
            return
        patch = dict(initial or {})
        if self.view.startswith("book:"):
            patch["notebook_id"] = self.view[5:]
        if self.view.startswith("tag:"):
            patch["tags"] = [self.view[4:]]
        if self.view == "pinned":
            patch["pinned"] = True
        if self.view in ("trash", "tasks"):
            self.view = "all"
        op = self.write_revision("note", patch)
        self.search.value = ""
        self.refresh_data()
        await self.select_note(op["entity"]["id"])
        await self.title.focus()

    def templates_dialog(self, close_dialog=False):
        if close_dialog:
            self.page.pop_dialog()

        async def choose(key):
            self.page.pop_dialog()
            await self.new_note(template_note(key))

        choices = [
            action(t(title), self.handler(choose, key), ft.Icons.ARTICLE_OUTLINED)
            for key, (title, _) in TEMPLATES.items()
        ]
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("template.title")),
            content=ft.Column(choices, tight=True),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    async def changed(self, _=None):
        if not self.note or self.note["deleted_at"]:
            return
        values = (self.title.value, self.body.value)
        if values == self.editor_values and not self.draft:
            return
        if self.save_task:
            self.save_task.cancel()
        self.draft = (self.selected_id, self.editor_parents[:], values)
        self.editor_state.value = t("editor.saving")
        self.characters.value = t("editor.characters", count=len(values[1]))
        self.page.update(self.editor_state, self.characters)
        if self.find_bar.visible:
            await self.update_find_count()
        self.save_task = asyncio.create_task(self.delayed_save())

    async def delayed_save(self):
        await asyncio.sleep(.55)
        self.save_task = None
        await self.save()

    async def save(self, _=None):
        if self.save_task:
            self.save_task.cancel()
            self.save_task = None
        if not self.draft:
            return True
        note_id, parents, values = self.draft
        try:
            op = self.write_revision("note", {"id": note_id, "title": values[0], "body": values[1]}, parents)
        except (OSError, ValueError, RuntimeError, sqlite3.Error) as exc:
            self.editor_state.value = t("editor.save_failed")
            self.page.update()
            self.message(str(exc))
            return False
        self.draft = None
        self.editor_values = values
        self.editor_parents = [op["id"]]
        self.refresh_data()
        self.build_list()
        self.render_attachments()
        self.editor_state.value = t("editor.conflict") if self.store.conflicts(note_id) else t("editor.saved")
        self.page.update()
        return True

    async def window_event(self, event):
        if event.type != ft.WindowEventType.CLOSE or self.closing:
            return
        self.closing = True
        try:
            if await self.save():
                await self.page.window.destroy()
        finally:
            self.closing = False

    async def patch(self, patch):
        if not self.note or not await self.save():
            return
        op = self.write_revision("note", {"id": self.selected_id, **patch}, self.editor_parents)
        self.editor_parents = [op["id"]]
        self.refresh_data()
        self.change_editor()
        self.build_list()
        self.update_layout()

    def text_dialog(self, title, label, confirm, callback, initial=""):
        field = ft.TextField(label=label, value=initial, autofocus=True, max_length=120)
        async def submit(_):
            value = field.value.strip()
            if value:
                try:
                    result = callback(value)
                    if inspect.isawaitable(result):
                        await result
                except Exception as exc:
                    self.message(str(exc))
        field.on_submit = submit
        self.page.show_dialog(ft.AlertDialog(
            modal=True, title=heading(title), content=field,
            actions=[action(t("button.cancel"), self.handler(self.page.pop_dialog)), action(confirm, submit, primary=True)],
        ))

    def add_notebook(self, close_dialog=False):
        if close_dialog:
            self.page.pop_dialog()
        async def create(name):
            op = self.write_revision("notebook", {"name": name})
            self.page.pop_dialog()
            self.refresh_data()
            await self.set_view("book:" + op["entity"]["id"])
        self.text_dialog(t("notebook.new"), t("notebook.name"), t("notebook.create"), create)

    def rename_notebook(self):
        book_id = self.view.removeprefix("book:")
        book = self.books.get(book_id)
        if book is None:
            return
        parents = [revision["id"] for revision in self.store.heads(book_id)[:1]]

        async def rename(name):
            if name != book["name"]:
                self.write_revision("notebook", {"id": book_id, "name": name}, parents)
                self.refresh_data()
                self.change_editor(load=False)
                self.build_list()
            self.page.pop_dialog()
            self.page.update()

        self.text_dialog(t("notebook.rename"), t("notebook.new_name"), t("button.save"), rename, book["name"])

    def move_dialog(self):
        note = self.note
        if not note:
            return
        choices = [ft.DropdownOption("", t("view.unfiled")),
                   *(ft.DropdownOption(key, book["name"]) for key, book in self.books.items())]
        picker = ft.Dropdown(value=note["notebook_id"] if note["notebook_id"] in self.books else "", options=choices)
        async def move():
            await self.patch({"notebook_id": picker.value or None})
            self.page.pop_dialog()
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("notebook.move_title")), content=picker,
            actions=[action(t("button.cancel"), self.handler(self.page.pop_dialog)), action(t("notebook.move"), self.handler(move), primary=True)],
        ))

    def tag_dialog(self, tag=None):
        note = self.note
        if not note:
            return
        if tag:
            async def remove():
                self.page.pop_dialog()
                await self.patch({"tags": [value for value in note["tags"] if value != tag]})
            self.page.show_dialog(ft.AlertDialog(
                title=heading("# " + tag),
                actions=[action(t("button.close"), self.handler(self.page.pop_dialog)), action(t("tag.remove"), self.handler(remove))],
            ))
            return
        async def add(value):
            name = value.lstrip("# ").strip()
            self.page.pop_dialog()
            if name and name not in note["tags"]:
                await self.patch({"tags": [*note["tags"], name]})
        self.text_dialog(t("tag.add_title"), t("tag.name"), t("tag.add"), add)

    async def toggle_preview(self):
        if not await self.save():
            return
        self.previewing = not self.previewing
        if self.previewing:
            self.find_bar.visible = False
        self.change_editor(load=False)
        self.page.update()

    def find_matches(self):
        query = self.find_query.value or ""
        return [match.span() for match in re.finditer(re.escape(query), self.body.value, re.IGNORECASE)] if query else []

    async def update_find_count(self, _=None):
        self.find_status.value = t("find.count", count=len(self.find_matches())) if self.find_query.value else ""
        self.page.update(self.find_status)

    async def show_find(self, close_dialog=False):
        if self.note is None or not await self.save():
            return
        if close_dialog:
            self.page.pop_dialog()
        self.previewing = False
        self.stage = "editor"
        self.change_editor(load=False)
        self.find_bar.visible = True
        await self.update_find_count()
        self.update_layout()
        await self.find_query.focus()

    async def close_find(self):
        self.find_bar.visible = False
        self.page.update()
        if self.note is not None and self.body.visible:
            await self.body.focus()

    async def find_text(self, backwards=False):
        if self.note is None or not self.find_bar.visible:
            return
        matches = self.find_matches()
        if not matches:
            await self.update_find_count()
            return
        note_id = self.selected_id
        value = self.body.value
        query = self.find_query.value
        visible = self.find_bar.visible
        start, end = self.body_selection()
        if backwards:
            index = next((index for index in range(len(matches) - 1, -1, -1)
                          if matches[index][1] <= start), len(matches) - 1)
        else:
            index = next((index for index, match in enumerate(matches) if match[0] >= end), 0)
        start, end = matches[index]
        await self.body.focus()
        if (self.selected_id != note_id or self.body.value != value
                or self.find_query.value != query or self.find_bar.visible != visible):
            return
        self.body.selection = ft.TextSelection(
            base_offset=len(value[:start].encode("utf-16-le")) // 2,
            extent_offset=len(value[:end].encode("utf-16-le")) // 2,
        )
        self.find_status.value = f"{index + 1} / {len(matches)}"
        self.page.update(self.body, self.find_status)

    def render_attachments(self):
        links = dict.fromkeys(attachment_links(self.body.value))
        active = self.inline_attachment
        if active and (active.note_id != self.selected_id or (active.name, active.digest, active.reference) not in links):
            self.close_inline_preview()
        self.attachments.controls = [
            ft.TextButton(
                ft.Text(name, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                icon=ft.Icons.INSERT_DRIVE_FILE_OUTLINED, tooltip=name, max_width=270,
                on_click=self.handler(self.open_inline_preview, name, digest, reference),
            )
            for name, digest, reference in links
        ]
        self.attachments.visible = bool(links)

    def close_inline_preview(self):
        self.inline_revision += 1
        self.inline_attachment = None
        self.inline_preview.visible = False
        self.inline_preview.content = None

    async def open_inline_preview(self, name, digest, reference):
        note_id = self.selected_id
        was_open = self.inline_attachment and self.inline_attachment.reference == reference
        self.close_inline_preview()
        self.page.update()
        if was_open:
            return
        request = self.inline_revision
        content = await asyncio.to_thread(self.store.attachment, digest)
        if self.selected_id != note_id or self.inline_revision != request:
            return
        kind = preview_kind(name, content) if content is not None else None
        if kind is None:
            await self.attachment_dialog(name, digest, reference)
            return
        attachment = InlineAttachment(note_id, name, digest, reference, kind, content)
        self.inline_attachment = attachment
        await self.load_inline_preview(attachment)

    def inline_header(self, attachment):
        def close():
            self.close_inline_preview()
            self.page.update()

        return ft.Row([
            ft.Icon(ft.Icons.INSERT_DRIVE_FILE_OUTLINED, size=18, color=MUTED),
            ft.Text(attachment.name, expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS, weight=ft.FontWeight.BOLD),
            icon_button(ft.Icons.MORE_HORIZ, t("attachment.menu"), self.handler(
                self.attachment_dialog, attachment.name, attachment.digest, attachment.reference)),
            icon_button(ft.Icons.CLOSE, t("attachment.close_preview"), self.handler(close)),
        ], spacing=4)

    def set_inline_preview(self, attachment, controls):
        self.inline_preview.content = ft.Column(
            [self.inline_header(attachment), *controls],
            spacing=8, horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
        self.inline_preview.visible = True
        self.page.update()

    def zoomable_image(self, content, label, height):
        viewer = ft.InteractiveViewer(
            ft.Image(src=content, height=height, fit=ft.BoxFit.CONTAIN,
                     cache_width=2400, semantics_label=label,
                     error_content=ft.Text(t("preview.image_failed"), color=MUTED)),
            height=height, min_scale=1, max_scale=6, trackpad_scroll_causes_scale=True,
        )
        tools = [
            icon_button(ft.Icons.ZOOM_OUT, t("preview.zoom_out"), self.handler(viewer.zoom, 0.8)),
            icon_button(ft.Icons.ZOOM_IN, t("preview.zoom_in"), self.handler(viewer.zoom, 1.25)),
            icon_button(ft.Icons.FIT_SCREEN, t("preview.zoom_reset"), self.handler(viewer.reset)),
        ]
        return viewer, tools

    async def load_inline_preview(self, attachment, *, page=0, sheet=0, row=0, column=0):
        if self.inline_attachment is not attachment:
            return
        self.inline_revision += 1
        request = self.inline_revision
        self.set_inline_preview(attachment, [ft.ProgressBar()])
        try:
            if attachment.kind == "pdf":
                rendered = await self.render_pdf_attachment(attachment.content, page)
                content = self.pdf_page_controls(attachment, rendered, page)
            elif attachment.kind == "sheet":
                rendered = await asyncio.to_thread(sheet_page, attachment.name, attachment.content, sheet, row, column)
                content = self.sheet_controls(attachment, rendered, sheet, row, column)
            elif attachment.kind == "image":
                viewer, tools = self.zoomable_image(
                    attachment.content, attachment.name, 420 if self.narrow else 580)
                content = [ft.Row(tools, spacing=2), viewer]
            else:
                sample = attachment.content[:64 * 1024]
                encoding = "utf-16" if sample.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
                value = sample.decode(encoding, errors="replace")
                content = [ft.Text(value[:8_000] or t("preview.empty_file"), selectable=True)]
                if len(sample) < len(attachment.content) or len(value) > 8_000:
                    content.append(ft.Text(t("preview.beginning_only"), size=12, color=MUTED))
        except ValueError as exc:
            content = [ft.Text(str(exc), color=MUTED, selectable=True)]
        except Exception:
            content = [ft.Text(t("preview.failed"), color=MUTED)]
        if self.inline_revision == request and self.inline_attachment is attachment:
            self.set_inline_preview(attachment, content)

    async def render_pdf_attachment(self, content, index):
        if self.page.platform in MOBILE:
            try:
                from yeobaek_mobile_auth import MobilePdfPreview

                if self.mobile_pdf is None:
                    self.mobile_pdf = MobilePdfPreview()
                png, count = await self.mobile_pdf.render_page(content, index, width=850)
                return PDFPage(count, png=png)
            except Exception:
                pass
        try:
            raster = await asyncio.to_thread(raster_pdf_page, content, index)
        except Exception:
            raster = None
        return raster or await asyncio.to_thread(text_pdf_page, content, index)

    def pdf_page_controls(self, attachment, result, page):
        if not result.page_count:
            return [ft.Text(t("pdf.no_pages"), color=MUTED)]
        page = min(page, result.page_count - 1)
        previous = icon_button(ft.Icons.CHEVRON_LEFT, t("pdf.previous"), self.handler(
            lambda: self.load_inline_preview(attachment, page=page - 1)))
        next_page = icon_button(ft.Icons.CHEVRON_RIGHT, t("pdf.next"), self.handler(
            lambda: self.load_inline_preview(attachment, page=page + 1)))
        previous.disabled = page == 0
        next_page.disabled = page + 1 >= result.page_count
        navigation = ft.Row([previous, ft.Text(t("pdf.position", page=page + 1, total=result.page_count)), next_page], spacing=4)
        if result.png:
            body, tools = self.zoomable_image(result.png, t("pdf.image_label", page=page + 1), 450 if self.narrow else 650)
            if self.narrow:
                return [navigation, ft.Row(tools, spacing=2), body]
            navigation.controls.extend([ft.Container(expand=True), *tools])
        else:
            body = ft.Text(result.text or t("pdf.no_text"), selectable=True)
            return [navigation, ft.Text(t("pdf.text_preview"), color=MUTED, size=12), body]
        return [navigation, body]

    def sheet_controls(self, attachment, result, sheet, row, column):
        def go(row_offset, column_offset):
            return self.load_inline_preview(attachment, sheet=sheet, row=row_offset, column=column_offset)

        controls = []
        if result.names:
            async def choose(event):
                await self.load_inline_preview(attachment, sheet=int(event.control.value))

            controls.append(ft.Dropdown(
                label=t("sheet.name"), value=str(sheet),
                options=[ft.DropdownOption(str(index), name) for index, name in enumerate(result.names)],
                on_select=choose,
            ))
        previous_rows = icon_button(ft.Icons.KEYBOARD_ARROW_UP, t("sheet.previous_rows"), self.handler(go, row - SHEET_ROWS, column))
        next_rows = icon_button(ft.Icons.KEYBOARD_ARROW_DOWN, t("sheet.next_rows"), self.handler(go, row + SHEET_ROWS, column))
        previous_cols = icon_button(ft.Icons.CHEVRON_LEFT, t("sheet.previous_columns"), self.handler(go, row, column - SHEET_COLUMNS))
        next_cols = icon_button(ft.Icons.CHEVRON_RIGHT, t("sheet.next_columns"), self.handler(go, row, column + SHEET_COLUMNS))
        previous_rows.disabled = row == 0
        next_rows.disabled = not result.more_rows
        previous_cols.disabled = column == 0
        next_cols.disabled = not result.more_columns
        height = max(1, len(result.rows))
        row_range = t("sheet.rows", count=height, first=row + 1, last=row + height)
        column_range = t("sheet.columns", count=result.width, first=spreadsheet_column(column + 1),
                         last=spreadsheet_column(column + result.width))
        controls.append(ft.Row([
            previous_rows, ft.Text(row_range, size=12), next_rows,
            previous_cols, ft.Text(column_range, size=12), next_cols,
        ], wrap=True, spacing=3, run_spacing=2))
        if not result.rows:
            return [*controls, ft.Text(t("sheet.no_values"), color=MUTED)]
        table = ft.DataTable(
            column_spacing=14, horizontal_margin=8,
            columns=[ft.DataColumn(ft.Text("#")), *[
                ft.DataColumn(ft.Text(spreadsheet_column(column + index + 1))) for index in range(result.width)
            ]],
            rows=[
                ft.DataRow(cells=[ft.DataCell(ft.Text(str(row + offset + 1), color=MUTED)), *[
                    ft.DataCell(ft.Text(value, width=105, max_lines=2, overflow=ft.TextOverflow.ELLIPSIS, selectable=True))
                    for value in (values + ("",) * result.width)[:result.width]
                ]])
                for offset, values in enumerate(result.rows)
            ],
        )
        return [*controls, ft.Row([table], scroll=ft.ScrollMode.AUTO)]

    async def attach_files(self):
        note = self.note
        if note is None or note["deleted_at"] or not await self.save():
            return
        files = await self.file_picker.pick_files(
            file_type=ft.FilePickerFileType.ANY,
            allow_multiple=True,
            with_data=self.page.platform in MOBILE,
        )
        if not files:
            return
        links = []
        errors = []
        for file in files:
            try:
                raw = await self.file_content(file, limit=ATTACHMENT_MAX_BYTES)
                digest = await asyncio.to_thread(self.store.save_attachment, raw)
                links.append(attachment_link(file.name, digest))
            except (OSError, ValueError, sqlite3.Error) as exc:
                errors.append(f"{file.name} · {exc}")
        if self.selected_id != note["id"] or not self.note or self.note["deleted_at"]:
            self.message(t("attachment.note_changed"))
            return
        existing = {reference for _, _, reference in attachment_links(self.body.value)}
        added = list(dict.fromkeys(link for link in links if link not in existing))
        if added:
            self.body.value = "\n\n".join(filter(None, (self.body.value.rstrip(), "\n".join(added))))
            await self.changed()
            if not await self.save():
                return
            if self.previewing:
                self.render_preview()
            self.page.update()
        if errors:
            self.message(t("attachment.some_failed", added=len(added), failed=len(errors), error=errors[0]))
        elif added:
            self.message(t("attachment.added", count=len(added)))
        else:
            self.message(t("attachment.already_added"))
        for name, digest, reference in attachment_links("\n".join(added)):
            if preview_kind(name, b""):
                await self.open_inline_preview(name, digest, reference)
                break

    async def attachment_dialog(self, name, digest, reference):
        note_id = self.selected_id
        content = await asyncio.to_thread(self.store.attachment, digest)
        if self.selected_id != note_id or self.note is None:
            return
        filename = attachment_filename(name)
        buttons = []

        async def save_file():
            self.page.pop_dialog()
            await self.export_file(filename, content)

        async def share_file():
            self.page.pop_dialog()
            mime_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
            await self.share.share_files([ft.ShareFile.from_bytes(content, name=filename, mime_type=mime_type)])

        async def remove():
            self.page.pop_dialog()
            if self.selected_id != note_id or self.note is None or self.note["deleted_at"]:
                return
            self.body.value = self.body.value.replace(reference, "")
            await self.changed()
            await self.save()
            if self.previewing:
                self.render_preview()
            self.page.update()

        if content is None:
            details = t("attachment.not_here")
            if self.drive.connected:
                buttons.append(action(t("drive.sync_now"), self.handler(self.start_drive, False), ft.Icons.SYNC))
        else:
            details = t("attachment.size", count=len(content))
            if self.share:
                buttons.append(action(t("attachment.open_elsewhere"), self.handler(share_file), ft.Icons.OPEN_IN_NEW))
            if content or self.page.platform not in MOBILE:
                buttons.append(action(t("attachment.save"), self.handler(save_file), ft.Icons.DOWNLOAD_OUTLINED))
        if not self.note["deleted_at"]:
            buttons.append(action(t("attachment.remove"), self.handler(remove), ft.Icons.LINK_OFF))
        self.page.show_dialog(ft.AlertDialog(
            title=heading(name), content=ft.Column([ft.Text(details), *buttons], tight=True),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    def formula_dialog(self):
        note_id = self.selected_id
        original = self.body.value
        start, end = self.body_selection()
        selected = original[start:end]
        formula = ft.TextField(
            label=t("formula.title"), hint_text=r"\frac{1}{2}mv^2", value=selected,
            multiline=True, min_lines=2, max_lines=7, autofocus=True,
            smart_dashes_type=False, smart_quotes_type=False,
        )

        async def insert(display):
            expression = formula.value.strip()
            if not expression or self.selected_id != note_id or not self.note or self.note["deleted_at"]:
                return
            for left, right in (("$$", "$$"), (r"\[", r"\]"), (r"\(", r"\)"), ("$", "$")):
                if expression.startswith(left) and expression.endswith(right) and len(expression) > len(left) + len(right):
                    expression = expression[len(left):-len(right)].strip()
                    break
            if not expression:
                return
            if display:
                text = "\n\n$$\n" + expression + "\n$$\n\n"
            else:
                text = "$" + " ".join(expression.splitlines()) + "$ "
            body = self.body.value
            a, b = (start, end) if body == original else (len(body), len(body))
            self.body.value = body[:a] + text + body[b:]
            cursor = len(self.body.value[:a + len(text)].encode("utf-16-le")) // 2
            self.body.selection = ft.TextSelection(base_offset=cursor, extent_offset=cursor)
            self.page.pop_dialog()
            await self.changed()
            await self.save()
            await self.body.focus()

        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("formula.title")),
            content=ft.Column([formula, ft.Text(t("formula.hint"), color=MUTED)], tight=True),
            actions=[
                action(t("button.cancel"), self.handler(self.page.pop_dialog)),
                action(t("formula.inline"), self.handler(insert, False)),
                action(t("formula.display"), self.handler(insert, True), primary=True),
            ],
        ))

    def render_preview(self):
        controls = []
        lines = []
        tasks = dict(task_lines(self.body.value))

        def flush_markdown():
            if lines:
                # Keep images inert when displaying imported or synchronized notes.
                text = without_attachment_links("\n".join(lines)).replace("![", "&#33;[")
                if text.strip():
                    controls.append(ft.Markdown(
                        text, extension_set=ft.MarkdownExtensionSet.GITHUB_FLAVORED,
                        selectable=True, on_tap_link=self.open_markdown_link, latex_scale_factor=1.1,
                    ))
                lines.clear()

        for index, line in enumerate(self.body.value.splitlines()):
            task = tasks.get(index)
            if task:
                flush_markdown()
                async def toggle(event, line_index=index):
                    await self.toggle_task(line_index, event.control.value)
                controls.append(ft.Checkbox(label=task[4], value=task[2] != " ", on_change=toggle,
                                            disabled=bool(self.note["deleted_at"])))
            else:
                lines.append(line)
        flush_markdown()
        self.preview.controls = controls or ([] if self.attachments.visible else [ft.Text(t("list.no_text"), color=MUTED)])

    async def toggle_task(self, index, checked):
        task = dict(task_lines(self.body.value)).get(index)
        if task is None:
            return
        lines = self.body.value.splitlines(keepends=True)
        begin, end = task.span(2)
        lines[index] = lines[index][:begin] + ("x" if checked else " ") + lines[index][end:]
        self.body.value = "".join(lines)
        await self.changed()
        await self.save()
        self.render_preview()
        self.page.update()

    async def open_markdown_link(self, event):
        url = event.data
        if isinstance(url, str) and urlsplit(url).scheme in {"https", "http"}:
            await self.url_launcher.launch_url(url)

    def body_selection(self):
        selection = self.body.selection
        value = self.body.value
        if selection and selection.base_offset >= 0:
            # Flutter's offsets use UTF-16 code units.
            encoded = value.encode("utf-16-le")
            a, b = sorted((selection.base_offset, selection.extent_offset))
            start = len(encoded[:a * 2].decode("utf-16-le", errors="ignore"))
            end = len(encoded[:b * 2].decode("utf-16-le", errors="ignore"))
        else:
            start = end = len(value)
        return start, end

    async def format_body(self, prefix, suffix=""):
        value = self.body.value
        start, end = self.body_selection()
        if not suffix:
            start = value.rfind("\n", 0, start) + 1
            end = start
        self.body.value = value[:start] + prefix + value[start:end] + suffix + value[end:]
        cursor = len(self.body.value[:end + len(prefix)].encode("utf-16-le")) // 2
        self.body.selection = ft.TextSelection(base_offset=cursor, extent_offset=cursor)
        await self.changed()
        self.page.update()
        await self.body.focus()

    def note_menu(self):
        note = self.note
        if not note:
            return
        async def trash_or_restore():
            self.page.pop_dialog()
            await self.patch({"deleted_at": None if note["deleted_at"] else time.time_ns() // 1_000_000})
            await self.set_view(self.view)
        async def export_note():
            if not await self.save():
                return
            current = self.note
            if current is None:
                return
            name = re.sub(r'[\\/:*?"<>|]', "_", title_of(current))
            contents = ("# " + title_of(current) + "\n\n" + current["body"]).encode()
            self.page.pop_dialog()
            await self.export_file(name + ".md", contents)

        async def export_bundle():
            if not await self.save():
                return
            if self.note is None:
                return
            current = dict(self.note)
            name = attachment_filename(title_of(current))
            self.page.pop_dialog()
            contents = await asyncio.to_thread(export_note_zip, current, self.store.attachment)
            await self.export_file(name + ".zip", contents)

        async def duplicate():
            if not await self.save():
                return
            current = self.note
            copy = {key: current[key] for key in ("body", "notebook_id", "tags")}
            copy["title"] = t("menu.copy_title", title=title_of(current))
            op = self.write_revision("note", copy)
            self.page.pop_dialog()
            self.refresh_data()
            await self.set_view("all")
            await self.select_note(op["entity"]["id"])

        choices = [
            action(t("find.title"), self.handler(self.show_find, True), ft.Icons.SEARCH),
            action(t("menu.history"), self.handler(self.history_dialog, note["id"]), ft.Icons.HISTORY),
            action(t("menu.duplicate"), self.handler(duplicate), ft.Icons.CONTENT_COPY),
            action(t("menu.export_markdown"), self.handler(export_note), ft.Icons.DOWNLOAD_OUTLINED),
            action(t("menu.export_zip"), self.handler(export_bundle), ft.Icons.FOLDER_ZIP_OUTLINED),
            action(t("menu.restore") if note["deleted_at"] else t("menu.trash"),
                   self.handler(trash_or_restore), ft.Icons.RESTORE if note["deleted_at"] else ft.Icons.DELETE_OUTLINE),
        ]
        if self.store.conflicts(note["id"]):
            choices.insert(0, action(t("menu.conflicts"), self.handler(self.conflict_dialog, note["id"]), ft.Icons.COMPARE_ARROWS))
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("menu.title")), content=ft.Column(choices, tight=True),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    async def history_dialog(self, note_id):
        if not await self.save():
            return
        self.page.pop_dialog()
        revisions = self.store.history(note_id)
        heads = self.store.heads(note_id)
        current_id = heads[0]["id"] if heads else None
        rows = []

        async def restore(version):
            patch = {key: version[key] for key in ("title", "body", "tags", "pinned", "notebook_id")}
            if self.selected_id != note_id:
                return
            self.page.pop_dialog()
            await self.patch(patch)
            self.message(t("history.restored"))

        for revision in revisions:
            version = revision["entity"]
            current = revision["id"] == current_id
            stamp = datetime.fromtimestamp(version["updated_at"] / 1000).strftime("%Y.%m.%d %H:%M:%S")
            rows.extend([
                heading(title_of(version), 15),
                ft.Text(t("history.current", date=stamp) if current else stamp, size=11, color=MUTED),
                ft.Text(version["body"][:600] or t("list.no_text"), selectable=True, max_lines=5,
                        overflow=ft.TextOverflow.ELLIPSIS),
            ])
            if not current:
                rows.append(action(t("history.restore"), self.handler(restore, version), ft.Icons.RESTORE))
            rows.append(ft.Divider(color=LINE))
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("history.title")), scrollable=True,
            content=ft.Container(ft.Column(rows, tight=True), width=430),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    async def conflict_dialog(self, note_id):
        if not await self.save():
            return
        self.page.pop_dialog()
        heads = self.store.conflicts(note_id)
        if not heads:
            return
        observed = [op["id"] for op in heads]
        async def choose(note, duplicate=False):
            if duplicate:
                copy = {key: value for key, value in note.items()
                        if key in {"title", "body", "notebook_id", "tags", "pinned"}}
                op = self.write_revision("note", copy)
            else:
                op = self.write_revision("note", note, observed)
            self.page.pop_dialog()
            self.refresh_data()
            await self.set_view("trash" if op["entity"]["deleted_at"] else "all")
            await self.select_note(op["entity"]["id"])
        rows = []
        for version in heads:
            note = version["entity"]
            rows.extend([
                heading(title_of(note), 15),
                ft.Text(t("conflict.trashed") if note["deleted_at"] else note["body"][:1800] or t("list.no_text"),
                        selectable=True, color=MUTED),
                ft.Row([action(t("conflict.use"), self.handler(choose, note), primary=True),
                        action(t("conflict.copy"), self.handler(choose, note, True))], wrap=True),
                ft.Divider(color=LINE),
            ])
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("conflict.title")), scrollable=True, content=ft.Container(ft.Column(rows, tight=True), width=430),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    async def export_file(self, name, content):
        if self.page.platform in MOBILE:
            await self.file_picker.save_file(file_name=name, src_bytes=content)
        else:
            path = await self.file_picker.save_file(file_name=name)
            if path:
                await asyncio.to_thread(atomic_write_file, path, content)

    async def file_content(self, file, *, limit=None):
        def too_large():
            return ValueError(t("attachment.too_large", size=limit // (1024 * 1024)))

        if limit is not None and file.size is not None and file.size > limit:
            raise too_large()
        if file.bytes is not None:
            content = file.bytes
        elif file.path:
            def read_local():
                with Path(file.path).open("rb") as stream:
                    return stream.read() if limit is None else stream.read(limit + 1)
            content = await asyncio.to_thread(read_local)
        else:
            raise ValueError(t("file.unreadable", name=file.name))
        if limit is not None and len(content) > limit:
            raise too_large()
        return content

    async def import_text_notes(self):
        if not await self.save():
            return
        self.page.pop_dialog()
        files = await self.file_picker.pick_files(
            file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["md", "markdown", "txt"],
            allow_multiple=True, with_data=self.page.platform in MOBILE,
        )
        if not files:
            return
        patches = []
        for file in files:
            patch = read_note(file.name, await self.file_content(file))
            if self.view.startswith("book:"):
                patch["notebook_id"] = self.view[5:]
            if self.view.startswith("tag:"):
                patch["tags"] = [self.view[4:]]
            patches.append(patch)
        revisions = await asyncio.to_thread(self.store.create_notes, patches)
        self.sync_requested.set()
        self.refresh_data()
        if self.view in ("pinned", "trash", "tasks"):
            await self.set_view("all")
        self.search.value = ""
        await self.select_note(revisions[0]["entity"]["id"])
        self.message(t("import.done", count=len(revisions)))

    async def change_language(self, code):
        self.page.pop_dialog()
        if code == current_language() or not await self.save():
            return
        self.store.set_setting("language", code)
        set_language(code)
        query = self.search.value
        self.close_inline_preview()
        self.build_screen()
        self.search.value = query
        self.page.title = t("app.window_title")
        self.change_editor()
        self.build_list()
        self.update_layout()

    def settings_dialog(self, close_dialog=False):
        if close_dialog:
            self.page.pop_dialog()
        language = ft.Dropdown(
            label=t("settings.language"), value=current_language(), leading_icon=ft.Icons.LANGUAGE,
            options=[ft.DropdownOption(code, name) for code, name in LANGUAGES.items()],
        )
        language.on_select = self.handler(lambda: self.change_language(language.value))
        async def export_backup():
            if not await self.save():
                return
            operations = self.store.operations()
            if not operations:
                self.message(t("backup.nothing"))
                return
            self.page.pop_dialog()
            def export_bytes():
                files = {}
                missing = 0
                for digest in self.store.referenced_attachments():
                    content = self.store.attachment(digest)
                    if content is None:
                        missing += 1
                    else:
                        files[digest] = base64.b64encode(content).decode("ascii")
                backup = {"format": "yeobaek-backup-v1", "operations": operations, "attachments": files}
                return json.dumps(backup, ensure_ascii=False, separators=(",", ":")).encode(), missing
            payload, missing = await asyncio.to_thread(export_bytes)
            await self.export_file("yeobaek-backup.json", payload)
            if missing:
                self.message(t("backup.missing", count=missing))
        async def import_backup():
            if not await self.save():
                return
            self.page.pop_dialog()
            files = await self.file_picker.pick_files(
                file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["json"],
                with_data=True,
            )
            if not files:
                return
            raw = await self.file_content(files[0])
            backup = json.loads(raw)
            if not isinstance(backup, dict) or backup.get("format") != "yeobaek-backup-v1":
                raise ValueError(t("backup.wrong_file"))
            files = backup.get("attachments", {})
            if not isinstance(files, dict):
                raise ValueError(t("backup.bad_attachment_list"))
            try:
                attachments = {digest: base64.b64decode(data, validate=True) for digest, data in files.items()}
            except (ValueError, TypeError, binascii.Error) as exc:
                raise ValueError(t("backup.bad_attachment")) from exc
            await asyncio.to_thread(self.store.ingest, backup["operations"], attachments=attachments)
            self.sync_requested.set()
            self.refresh_data()
            await self.set_view("all")
            self.message(t("backup.imported"))
        choices = [
            language,
            action(t("settings.import_notes"), self.handler(self.import_text_notes), ft.Icons.NOTE_ADD_OUTLINED),
            action(t("settings.export_backup"), self.handler(export_backup), ft.Icons.DOWNLOAD_OUTLINED),
            action(t("settings.import_backup"), self.handler(import_backup), ft.Icons.UPLOAD_FILE),
        ]
        self.page.show_dialog(ft.AlertDialog(
            title=heading(t("nav.settings")), content=ft.Column(choices, tight=True),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog))],
        ))

    def drive_dialog(self, close_dialog=False):
        if close_dialog:
            self.page.pop_dialog()
        account = self.drive.account
        status = ft.Text(self.drive_status, color=MUTED, selectable=True)
        details = [
            status,
            ft.Text(t("drive.about"),
                    color=MUTED, size=13),
        ]
        if account:
            details.append(ft.Text(account.email or account.name or t("drive.account"), color=INK, selectable=True))
        if self.page.platform in MOBILE:
            details.append(ft.Text(t("drive.same_account"), color=MUTED, size=13))
        else:
            details.append(ft.Text(t("drive.needs_client"), color=MUTED, size=13))
        if self.drive_busy:
            choices = []
        elif self.drive.connected:
            choices = [
                action(t("drive.disconnect"), self.handler(self.disconnect_drive)),
                action(t("drive.sync_now"), self.handler(self.start_drive, False), primary=True),
            ]
        else:
            choices = [action(t("drive.connect"), self.handler(self.start_drive, True), primary=True)]
            if self.page.platform not in MOBILE and self.store.setting("drive-client-path"):
                choices.insert(0, action(t("drive.other_client"), self.handler(self.start_drive, True, True)))
        self.page.show_dialog(ft.AlertDialog(
            title=heading("Google Drive"), content=ft.Container(ft.Column(details, tight=True), width=365),
            actions=[action(t("button.close"), self.handler(self.page.pop_dialog)), *choices],
        ))

    @property
    def drive_status(self):
        key, values = self.drive_state
        return t(key, **values)

    def set_drive_status(self, key, **values):
        self.drive_state = key, values
        self.drive_text.value = self.drive_status
        self.page.update()

    async def connect_mobile(self):
        from yeobaek_mobile_auth import GoogleDriveAuth

        if self.mobile_auth is None:
            config_path = Path(__file__).resolve().parent.parent / "assets" / "mobile_oauth.json"
            config = json.loads(config_path.read_text()) if config_path.is_file() else {}
            client_id = config.get("ios_client_id") if self.page.platform == ft.PagePlatform.IOS else None
            server_client_id = config.get("server_client_id") if self.page.platform == ft.PagePlatform.ANDROID else None
            required_id = client_id if self.page.platform == ft.PagePlatform.IOS else server_client_id
            if not isinstance(required_id, str) or not required_id.endswith(".apps.googleusercontent.com"):
                raise AuthenticationError(t("drive.mobile_client_missing"))
            self.mobile_auth = GoogleDriveAuth(client_id=client_id, server_client_id=server_client_id)
        token = await self.mobile_auth.token(interactive=True)
        if not token:
            raise AuthenticationError(t("drive.allow"))
        return await asyncio.to_thread(self.drive.connect_token, token)

    async def start_drive(self, connect, choose_file=False):
        self.page.pop_dialog()
        if self.drive_busy or not await self.save():
            return
        self.drive_busy = True
        try:
            if connect:
                self.set_drive_status("drive.connecting")
                if self.page.platform in MOBILE:
                    await self.connect_mobile()
                else:
                    path = None if choose_file else os.getenv("YEOBAEK_GOOGLE_CLIENT_JSON")
                    if not path and not choose_file:
                        saved_path = self.store.setting("drive-client-path")
                        if saved_path and Path(saved_path).is_file():
                            path = saved_path
                    if not path:
                        files = await self.file_picker.pick_files(
                            file_type=ft.FilePickerFileType.CUSTOM, allowed_extensions=["json"],
                        )
                        if not files:
                            self.set_drive_status("drive.not_connected")
                            return
                        path = files[0].path
                    await asyncio.to_thread(self.drive.connect, path)
                    self.store.set_setting("drive-client-path", str(Path(path).expanduser().resolve()))
            await self.sync_now()
        except ImportError:
            self.set_drive_status("drive.module_missing")
            self.message(t("drive.module_missing_message"))
        except Exception as exc:
            self.set_drive_status("drive.check")
            self.message(str(exc) or t("drive.check_message"))
        finally:
            self.drive_busy = False

    async def disconnect_drive(self):
        self.page.pop_dialog()
        if self.drive_busy:
            return
        self.drive_busy = True
        try:
            await asyncio.to_thread(self.drive.disconnect)
            self.set_drive_status("drive.not_connected")
            if self.mobile_auth:
                await self.mobile_auth.sign_out()
        finally:
            self.drive_busy = False

    async def sync_now(self):
        self.set_drive_status("drive.syncing")
        try:
            result = await asyncio.to_thread(self.drive.sync)
        except AuthenticationError:
            if self.mobile_auth is None:
                raise
            await self.mobile_auth.clear_token()
            token = await self.mobile_auth.token(interactive=False)
            if not token:
                raise
            await asyncio.to_thread(self.drive.connect_token, token)
            result = await asyncio.to_thread(self.drive.sync)
        await self.save()
        self.refresh_data()
        if self.note is None:
            matches = self.matches()
            self.selected_id = matches[0]["id"] if matches else None
        if not self.draft:
            old_head = self.editor_parents[:]
            heads = self.store.heads(self.selected_id) if self.selected_id else []
            new_head = [heads[0]["id"]] if heads else []
            self.change_editor(load=old_head != new_head)
        self.build_list()
        if result.unreadable:
            self.set_drive_status("drive.partly_synced", count=result.unreadable)
        else:
            self.set_drive_status("drive.synced", time=datetime.now().strftime("%H:%M"))

    async def sync_loop(self):
        retry_at = 0
        while True:
            try:
                await asyncio.wait_for(self.sync_requested.wait(), timeout=30)
                await asyncio.sleep(3)
            except TimeoutError:
                pass
            self.sync_requested.clear()
            can_sync = self.drive.connected or bool(self.mobile_auth and self.drive.account)
            if not can_sync or self.drive_busy or time.monotonic() < retry_at:
                continue
            self.drive_busy = True
            try:
                await self.sync_now()
            except AuthenticationError:
                self.set_drive_status("drive.reconnect")
                retry_at = time.monotonic() + 30
            except Exception:
                self.set_drive_status("drive.waiting")
                retry_at = time.monotonic() + 30
            finally:
                self.drive_busy = False

    async def keyboard(self, event):
        key = event.key.lower()
        if self.find_bar.visible and key == "escape":
            await self.close_find()
            return
        if self.find_bar.visible and key == "f3":
            await self.find_text(event.shift)
            return
        if event.ctrl or event.meta:
            if key == "f":
                await self.show_find()
            if key == "g" and self.find_bar.visible:
                await self.find_text(event.shift)
            if key == "s":
                await self.save()
            if key == "n":
                await self.new_note()
            if key == "k":
                self.stage = "list"
                self.find_bar.visible = False
                self.update_layout()
                await self.search.focus()

    def mount(self):
        self.page.title = t("app.window_title")
        self.page.add(self.screen)
        self.page.on_resize = self.update_layout
        self.page.on_keyboard_event = self.keyboard
        self.page.on_app_lifecycle_state_change = self.save
        if self.page.platform not in MOBILE:
            self.page.window.prevent_close = True
            self.page.window.on_event = self.window_event
        self.refresh_data()
        first = self.matches()
        self.selected_id = first[0]["id"] if first else None
        self.change_editor()
        self.build_list()
        self.update_layout()
        self.page.run_task(self.sync_loop)


async def system_language(page):
    """Return the app language that matches the first language of the operating system."""
    try:
        device = await asyncio.wait_for(page.get_device_info(), timeout=5)
        return language_for(device.locales[0].language_code)
    except Exception:
        # Without an answer from the native window, use what Python knows.
        return language_for(locale.setlocale(locale.LC_CTYPE))


async def main(page):
    set_language(await system_language(page))
    page.title = t("app.window_title")
    page.bgcolor = PAPER
    page.padding = 0
    page.spacing = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=PINE)
    if page.platform not in MOBILE:
        page.window.width = 1120
        page.window.height = 760
        page.window.min_width = 420
        page.window.min_height = 540
    try:
        directory = os.getenv("YEOBAEK_DATA_DIR") or await ft.StoragePaths().get_application_support_directory()
        data_dir = Path(directory).expanduser() / "Yeobaek"
        data_dir.mkdir(parents=True, exist_ok=True)
        Workspace(page, data_dir).mount()
    except Exception as exc:
        page.add(ft.Container(ft.Column([heading(t("app.start_failed")), ft.Text(str(exc), selectable=True)]), padding=26))
        raise
