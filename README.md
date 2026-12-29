# Yeobaek (여백)

**English** · [한국어](README.ko.md)

[![License: MIT](https://img.shields.io/github/license/jongsu-king/yeobaek)](LICENSE)
[![Latest release](https://img.shields.io/github/v/release/jongsu-king/yeobaek)](https://github.com/jongsu-king/yeobaek/releases/latest)
[![Tests](https://github.com/jongsu-king/yeobaek/actions/workflows/tests.yml/badge.svg)](https://github.com/jongsu-king/yeobaek/actions/workflows/tests.yml)

A personal notes app with notebooks, tags, favourites, search in titles and text, and a trash. Python and SQLite manage the notes, and Flet draws native windows on desktop and mobile. You can write and search without a connection, and if you want, sync several devices through your own Google Drive. The name is the Korean word for the blank margin of a page.

![The app window: views, notebooks and tags on the left, the note list in the middle, and a rendered note with formulas, a table and a checklist on the right](docs/images/latex-preview-en.png)

*Preview of a note with LaTeX formulas, a table and a checklist. All pictures on this page show the English screens of the current source, opened in a browser with notes made for this demonstration.*

**Contents:** [What it does](#what-it-does) · [Installers](#installers) · [Running from source](#running-from-source) · [Using it](#using-it) · [Google Drive setup](#google-drive-setup) · [How it works](#how-it-works) · [Data and file formats](#data-and-file-formats) · [Packaging](#packaging) · [Repository layout](#repository-layout) · [Tests and what was verified](#tests-and-what-was-verified) · [Limits](#limits) · [Troubleshooting](#troubleshooting) · [Changes](#changes) · [License](#license)

## What it does

- **Organising:** notebooks, tags, favourites, trash, a view of open tasks and a view of notes without a notebook. Sorted by last change, creation date or title.
- **Writing:** Markdown editor and preview, checklists, LaTeX formulas, and templates for meeting minutes, experiment records, a daily log and a task list.
- **Attachments:** files of any type, up to 64 MiB each. PDF, Excel, CSV/TSV, images and text open inside the note.
- **Finding:** search across titles, text, tags and notebooks with combined conditions, and find text in the open note.
- **Going back:** every save keeps a revision, and earlier versions can be restored.
- **Sync:** devices are kept in step through the app's own folder in Google Drive. If the same note was changed in two places, both versions are kept and you choose.
- **Export:** Markdown, a ZIP with the attachments, and a full JSON backup. Markdown files, text files and backups can be imported.

The screens are in English and Korean. The app starts in Korean if Korean is the first language of the operating system, and in English otherwise. You can change this under **Settings and backup → Language**; the choice is kept on that device.

## Installers

Download the file for your system from the [latest release](https://github.com/jongsu-king/yeobaek/releases/latest). `SHA256SUMS.txt` in the same place lets you check the SHA-256 of the download.

| Platform | File | Size | What was checked |
|---|---|---|---|
| macOS, Apple Silicon | `Yeobaek-0.5.0-macOS-arm64.zip` | 78.6 MiB | 0.5.0: start in English and in Korean, a note from 0.4.0 opened, included code, version and signature. The buttons were not clicked by hand; not notarised by Apple |
| Android, ARM64 | `Yeobaek-0.4.0-Android-arm64.apk` in the [0.4.0 release](https://github.com/jongsu-king/yeobaek/releases/tag/v0.4.0) | 52.8 MiB | Still 0.4.0, with Korean screens only. Android 7.0 or later. On an Android 14 ARM64 emulator: update from 0.3.1 to 0.4.0, data kept, restart. Test signature; not verified on a real device |
| Windows x64 | `Yeobaek-0.5.0-Windows-x64-Setup.exe` | 51.6 MiB | 0.5.0: install, native window, normal exit, uninstall, reinstall, data outside the program folder kept. Not code-signed |
| Debian, Ubuntu ARM64 | `yeobaek_0.5.0_arm64.deb` | 51.7 MiB | 0.5.0: included code and version. 0.3.0 was installed, run and used to save notes in an Ubuntu 24.04 virtual machine |
| Debian, Ubuntu AMD64 | `yeobaek_0.5.0_amd64.deb` | 57.3 MiB | 0.5.0 on Ubuntu 24.04 AMD64: install, saving a note in the GUI, uninstall, reinstall, data outside the program folder kept |
| iOS Simulator, ARM64 | `Yeobaek-0.5.0-iOS-Simulator-arm64.zip` | 73.4 MiB | 0.5.0 on the iOS 26.4 simulator: install, change of language, saving a note, restart. PDF paging was checked with 0.3.0 |

Notes for installing:

- **Windows:** the installer is not code-signed, so SmartScreen may warn. Check the checksum before running it. After installing, open the **Yeobaek** entry with the version number from the Start menu.
- **macOS:** the app is not notarised, so macOS may block it on first launch. Allow it in **System Settings → Privacy & Security**.
- **Debian-based Linux:** Ubuntu 22.04 or later and Debian 12 or later. Install with `sudo apt install ./yeobaek_0.5.0_amd64.deb`; `apt` adds the system packages it needs.

An installer for a real iPhone needs an Apple signing certificate and a provisioning profile. The iOS file in the release is for the simulator only.

## Running from source

On a Mac, open `dist/Yeobaek.app` if you have built it. To run from source, install Python 3.12 and [uv](https://docs.astral.sh/uv/) and run in this folder:

```sh
uv sync --python 3.12 --extra desktop-preview
uv run python main.py
```

`desktop-preview` adds `pypdfium2`, which draws PDF pages as pictures. Without it, only the text of a PDF is extracted and shown.

The data is stored in `Yeobaek/notes.sqlite3` under the application support directory of the operating system. Set `YEOBAEK_DATA_DIR` to experiment in a separate place:

```sh
YEOBAEK_DATA_DIR=/tmp/yeobaek-try uv run python main.py
```

The regression tests run without opening a window:

```text
$ uv run python -m unittest discover -s tests
Ran 94 tests in 0.580s

OK
```

Installers you build yourself are written to `dist`. See the [Windows and Linux installation and build guide](packaging/README.md) (in Korean).

## Using it

### Writing and preview

![The editor with Markdown source, LaTeX formulas and a table as plain text, and the formatting tools above](docs/images/edit-en.png)

*The editor. The tools are, from the left: preview, attach, formula, bold, italic, heading, list, checklist, quote and code.*

Changes are saved a little over half a second after you stop typing. When you close the desktop window, pending changes are saved first; if saving fails, the window and your text stay. **Preview** renders the Markdown. Clicking a checkbox in the preview changes `[ ]` and `[x]` in the text.

Insert LaTeX with the ∑ button, or type it in the text, as in `$E=mc^2$`. For a formula on its own lines, put `$$` on separate lines before and after it. Leave a space on both sides of inline formulas. If a letter follows the closing `$` directly, or a formula stands alone inside parentheses, it stays as plain text. Formulas inside checklist items are not rendered either.

### Attachments and previews

Attach files with the paper-clip button at the top of the note. Click the name of an attachment to show its contents inside the note. The attachment menu (…) saves the original, opens it in another app, or removes it from the note.

![A PDF attachment opened inside a note, with page and zoom buttons at the top and a first page that contains a graph](docs/images/pdf-preview-en.png)

*A PDF attachment. The two-page document was made for this demonstration, and the points in the graph are synthetic data.*

![An Excel attachment opened inside a note, with a sheet selector, buttons to move through rows and columns, and a table](docs/images/excel-preview-en.png)

*An Excel attachment. Choose a sheet and page through rows and columns. The values are synthetic.*

| Kind | Extensions | How it is shown |
|---|---|---|
| PDF | `.pdf` | One page at a time. Zoom in, zoom out, move, reset zoom |
| Tables | `.xlsx` `.xlsm` `.xltx` `.xltm` `.xls` `.csv` `.tsv` | 24 rows × 8 columns at a time, per sheet. Formulas in the `.xlsx` family are shown as formulas, not calculated. CSV and TSV can be UTF-8, UTF-16 or CP949 |
| Images | `.png` `.jpg` `.jpeg` `.gif` `.webp` `.bmp` | Zoom up to 6× |
| Text | `.txt` `.md` `.markdown` `.log` `.json` `.yaml` `.yml` `.xml` `.py` `.r` `.tex` `.ini` `.toml` | The beginning of the file (64 KiB, at most 8,000 characters) |
| Others | Any extension | No preview. Save it or open it in another app |

### Search

![The search box with is:task -tag:study, which leaves one note in the list](docs/images/search-en.png)

*`is:task -tag:study`: notes with open tasks that do not have the tag `study`.*

| Condition | Meaning |
|---|---|
| `voltage scan` | Searches title, text, tags and notebook name together. All words must be found |
| `title:"meeting notes"` | Title only. Use quotes if there is a space |
| `body:voltage` | Text only |
| `tag:work` | Exact tag |
| `book:project` | Notebook name |
| `is:pinned`, `is:task`, `is:file` | Favourites, notes with open tasks, notes with attachments |
| `-tag:archive` | A `-` in front excludes the condition |

Upper and lower case, and full-width and half-width characters, are treated as equal. **Note menu → Find in note** searches the note that is open.

### Note menu

![The note menu with find in note, revision history, duplicate, export as Markdown, export as ZIP with attachments, and move to trash](docs/images/note-menu-en.png)

*The menu behind the … at the top right of a note.*

| Item | What it does |
|---|---|
| Find in note | Searches the open note. Enter selects the match in the text |
| Revision history | Shows up to the 50 latest versions and restores one. A restore is itself saved as a new revision |
| Duplicate note | Makes a new note with the same contents |
| Export as Markdown | Saves the text as an `.md` file |
| Export as ZIP with attachments | Saves the Markdown together with the original attachments. Tells you before exporting if a file is missing or damaged |
| Move to trash | Moves the note to the trash. In the trash this becomes **Restore from trash** |
| Show conflicting versions | Appears only after simultaneous changes. Choose the version to use or copy one as a separate note |

**Settings and backup** at the bottom left changes the language, imports Markdown and text notes (several files at once), saves a backup of all notes, and imports a backup file.

### Keyboard shortcuts

| Key | Action |
|---|---|
| `Ctrl/Cmd+N` | New note |
| `Ctrl/Cmd+S` | Save now |
| `Ctrl/Cmd+K` | Go to the note search box |
| `Ctrl/Cmd+F` | Find in note |
| `F3` or `Ctrl/Cmd+G` | Next match |
| `Shift+F3` or `Ctrl/Cmd+Shift+G` | Previous match |
| `Escape` | Close find |

### Narrow windows

![The note list and a note, each at a width of 400 pixels](docs/images/narrow-en.png)

*Below a width of 850 pixels the list and the note are shown one at a time. This is a browser window narrowed to 400 pixels, not a phone.*

## Google Drive setup

Sync is optional. Without it, notes are stored only on the device.

Use the same Google account and OAuth clients of the same Google Cloud project on every device. The revision history of the notes is stored in Drive's [app data folder](https://developers.google.com/workspace/drive/api/guides/appdata). If simultaneous changes are found, use **Note menu → Show conflicting versions** to choose a version or copy one as a separate note.

1. Create a project in the [Google Cloud console](https://console.cloud.google.com/) and enable the Google Drive API.
2. In the Google Auth Platform, set the app name, the audience and the test users. The data access scope is `https://www.googleapis.com/auth/drive.appdata`.
3. For Mac, Windows and Linux, create an OAuth client of the type **Desktop app** and download its JSON.
4. In the app, choose **Google Drive → Connect Drive**, select the JSON, and allow access in the system browser. You can also give the path of the file in `YEOBAEK_GOOGLE_CLIENT_JSON`.
5. Android and iOS need an OAuth client and a build configuration for each platform. See the [mobile setup](mobile_auth/README.md) (in Korean).

The mobile builds in the release were made with a Google OAuth configuration for development. While that Google project is in testing, only registered test users can log in. To use the mobile app with your own Google account and project, apply the settings above and build it again.

A connected app requests a sync after saving and checks Drive for changes every 30 seconds. It retries after temporary network errors, and if some records on the server cannot be read, the sync status shows how many. The desktop app remembers the location of the OAuth JSON used last. Tokens are kept in memory while the app runs, so press **Connect Drive** again after a restart.

## How it works

```mermaid
flowchart LR
  UI["Screens<br/>yeobaek/app.py"] -->|"every save adds a revision"| DB[("notes.sqlite3<br/>yeobaek/store.py")]
  DB --> UI
  DB --> PV["Attachment previews<br/>yeobaek/previews.py"] --> UI
  DB --> EX["Export<br/>yeobaek/exports.py"]
  DB <--> DR["Sync<br/>yeobaek/drive.py"]
  DR <--> GD["Google Drive<br/>app data folder"]
```

A change never overwrites an earlier record. Each save adds a new revision that holds the whole note and the ID of the revision it was made from, its parent (`Store.put`). A revision that is not the parent of another one is a latest version. If two devices change the same version separately, there are two latest versions, and the app shows this as a conflict.

```mermaid
flowchart LR
  R1["Revision 1"] --> A["Changed offline on device A"]
  R1 --> B["Changed offline on device B"]
  A --> S["Sync"]
  B --> S
  S --> C["Two latest versions:<br/>show conflicting versions"]
  C --> P["Choose one version"]
  C --> D["Copy one as a separate note"]
```

- **Order of a sync** (`DriveSession.sync`): receive new revisions from Drive, send the ones not sent yet in batches of up to 250, then match the attachments that notes refer to. It runs 3 seconds after a save and otherwise every 30 seconds.
- **One account:** a data folder is bound to the Google account it was first connected to. It does not connect to a different one.
- **Attachments:** they are identified by the SHA-256 of their contents, so a file attached to several notes is stored once. Integrity is checked on reading. A damaged local attachment is kept, and the next sync replaces it if Drive has an intact original.
- **Saving files:** on desktop, backups and exported files are completed as a temporary file and then moved into place. If this fails half-way, the previous file is still there.

## Data and file formats

| Item | Contents |
|---|---|
| `Yeobaek/notes.sqlite3` | SQLite database with all notes, notebooks, revisions and original attachments |
| `yeobaek-backup.json` | Full backup. `format` is `yeobaek-backup-v1`; contains revisions and attachments (base64) |
| Markdown export | An `.md` file with the text of one note |
| ZIP export | `note.md` and `attachments/`. Attachment links in the text become relative paths |
| Import | `.md` `.markdown` `.txt` (UTF-8, or UTF-16 with a BOM). For Markdown, a first line `# Title` becomes the title |

Contents of the ZIP exported from the demonstration note with the PDF:

```text
attachments/d90001809a92…24678e-demo_report.pdf   31262
note.md                                             166
```

| Environment variable | Meaning |
|---|---|
| `YEOBAEK_DATA_DIR` | Data folder. `Yeobaek/notes.sqlite3` is created below it |
| `YEOBAEK_GOOGLE_CLIENT_JSON` | Path of the Google OAuth client JSON for desktop |

## Packaging

The [Flet build tool](https://flet.dev/docs/publish/) makes builds for each operating system. The Windows and Debian installers can also be made with the [packaging tools](packaging/README.md), which bundle a prebuilt runtime for the target.

| Target | Run in the project folder |
|---|---|
| macOS | `uv run flet build macos` |
| Windows | `uv run flet build windows` |
| Linux | `uv run flet build linux` |
| Android | `uv run flet build apk` |
| iOS Simulator | `uv run flet build ios-simulator` |
| iPhone, iPad | `uv run flet build ipa` after setting an Apple developer team and signing |

To package with PyInstaller on a Mac, run `uv pip install pyinstaller` and then `uv run python packaging/build_macos.py --build-number 3`. The tool builds in an isolated folder, corrects the version information of the app bundle, includes PDFium and checks the signature. A release that changes only Python code can be made with the [tool that reuses the existing native runtime](packaging/README.md#python-코드-수정판-만들기).

The native Android build of 0.3.0 hit an error while saving the Gradle cache after the APK had been created. Later Python-only releases reuse the verified native runtime, and the signature and contents of the released APK are checked.

## Repository layout

| Path | Contents |
|---|---|
| `main.py` | Entry point |
| `yeobaek/app.py` | Screens, editing, menus, sync schedule |
| `yeobaek/store.py` | SQLite store, revisions, attachments |
| `yeobaek/drive.py` | Google login (desktop) and Drive sync |
| `yeobaek/notes.py` | Search syntax, import, templates |
| `yeobaek/previews.py` | PDF and table previews |
| `yeobaek/exports.py` | ZIP export and safe file writing |
| `yeobaek/i18n.py` | Every text of the screens in Korean and English |
| `mobile_auth/` | Flet extension for Google login and PDF previews on Android and iOS |
| `packaging/` | Tools that build and check the installers, validation record |
| `tests/` | Regression tests |
| `docs/images/` | Pictures in the two READMEs (`-en`: English screens, `-ko`: Korean screens) |

## Tests and what was verified

The 94 regression tests of 0.5.0 passed on Windows, macOS and Linux with Python 3.12. On Windows and Linux the installed code was also used to check the relative links, original bytes and file writing of the attachment ZIP, PDF images and Excel cells. See the [validation record and its scope](packaging/VALIDATION-0.5.0.md).

- On GitHub Actions, `Tests` runs the regression tests on the three systems at every push. When a release is published, `Installer smoke tests` installs, runs, uninstalls and reinstalls the Windows x64 and Ubuntu AMD64 installers.
- Between a Mac and an Ubuntu virtual machine, PDF and Excel files were sent both ways through the real Google Drive, and the original bytes, PDF images and Excel cells were compared. This was done with 0.3.0. Later versions use the same protocol, and the error recovery is tested with simulated HTTP.
- Drive sync between real Android and iPhone devices is not verified. The app has not been run on a physical phone.
- The windows of the packaged Mac app of 0.5.0 were looked at in both languages. Its buttons were not clicked by hand.
- For Linux ARM64, only the included code and package structure of 0.5.0 were checked.

## Limits

- There is no Android file of 0.5.0. The one of 0.4.0 shows Korean only and uses the same sync format.
- There is no ready-made Google login for everyone. To sync, you need your own Google Cloud project and OAuth client.
- On desktop you have to press **Connect Drive** after every restart.
- The database and the backup files are not encrypted.
- Attachments are limited to 64 MiB each. The Excel preview does not open files that unpack to more than 256 MiB.
- Table previews are read-only. For the `.xlsx` family they show formulas instead of the calculated results.
- The preview does not show images inserted with `![...](...)`. Attach images as files instead.
- There is no code signature, no Apple notarisation and no automatic update.

## Troubleshooting

| Symptom | What to check |
|---|---|
| A formula appears as plain `$...$` text | Put a space before and after it. For a formula on its own lines, `$$` must be on separate lines |
| A PDF appears as text instead of a picture | When running from source, check that you installed with `--extra desktop-preview` |
| "This file is not on this device yet" | The attachment has not been received. Connect to Drive and sync |
| "This device was already connected to a Google account" | Connect with the first account again. To use another account, separate the data folder with `YEOBAEK_DATA_DIR` |
| The sync status says "Reconnect needed" | The authorisation has ended. Press **Connect Drive** again |
| Google login refuses access | While the Google project is in testing, the account must be registered as a test user |

If that does not help, open an [issue](https://github.com/jongsu-king/yeobaek/issues) with your operating system, the app version and what happened. Do not post note contents, the OAuth JSON or the database file.

## Changes

- **0.5.0**: English screens, chosen from the language of the operating system or under **Settings and backup → Language**. Notes, backups and the sync format are unchanged.
- **0.4.0**: **Note menu → Export as ZIP with attachments**; in the unpacked folder, `note.md` refers to the files in `attachments/` by relative paths. Zoom, move and reset for PDF pages and images. Find in note, with shortcuts. On desktop, backups and saved files are completed as a temporary file before they replace the old one, and attachments are checked for integrity on reading. Damaged local attachments are repaired at the next sync.
- **0.3.1**: closing the desktop window saves pending changes first. If the Google authorisation expires while attachments are being sent, the app goes through the existing mobile login renewal and syncs again. Better previews for Excel files with wrong row and column ranges, Korean CP949 CSV/TSV files and long cells.
- **0.3.0**: attachments of any type (up to 64 MiB each) with previews inside the note, and `is:file` in the search. Attachments are included in Drive sync and in the full backup. LaTeX formulas.
- **0.2.0**: templates for meeting minutes, experiment records and a daily log, views for open tasks and notes without a notebook, renaming notebooks, duplicating notes, importing several Markdown and text files, restoring from the revision history, combined search conditions.

## Implementation note

The browser research tool of [REA 6.8.0](https://github.com/morluto/rea) was used to read the [public Korean site of Evernote](https://evernote.com/ko-kr). Yeobaek was built from the flow described in its public feature pages: notebooks, tags, search, offline editing and sync.

## License

[MIT](LICENSE). External components inside the installers, such as Flet, Python and PDFium, are under their own licenses.
