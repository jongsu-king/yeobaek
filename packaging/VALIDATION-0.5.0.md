# Validation record of 0.5.0

Checked on 2026-12-28 and 2026-12-29 KST with synthetic notes and attachments. The record of the previous release is [VALIDATION-0.4.0.md](VALIDATION-0.4.0.md) (in Korean).

## Source and release files

- The Python modules of the app are those of commit `05a920e`. Dependencies and Flutter extensions are the same as in 0.4.0.
- The macOS app was packaged anew. The Windows, Linux and iOS Simulator files reuse the native runtime of 0.4.0 with the current Python code.
- In these five files, the app modules are equal to the source and the version is 0.5.0. In both Debian packages only files under `opt/yeobaek/app/` differ from 0.4.0. In the Windows installer only the app modules and the uninstaller differ. In the iOS Simulator app all 558 native files are identical to 0.4.0.
- The macOS and iOS Simulator bundles have an ad-hoc signature and pass the strict `codesign` check.
- The Windows installer has no code signature.
- There is no Android file of 0.5.0. The APK of 0.4.0 remains the current one; it shows Korean only and uses the same sync format.

## Automatic tests

94 tests pass on Windows, macOS and Linux with Python 3.12 ([run](https://github.com/jongsu-king/yeobaek/actions/runs/52428033241)). They include a check that both languages have the same texts and that no untranslated Korean is left in the code.

## Release files in use

| Target | What was checked |
|---|---|
| macOS ARM64 | The packaged app opened a note and an attachment made with the 0.4.0 code. It started in English on a Mac set to English, and in Korean after Korean had been stored. The attachment, a PDF image, Excel cells and the ZIP export were then checked with the 0.5.0 source |
| iOS 26.4 Simulator, iPad Air | Install and start in English, change to Korean in the settings dialog, write a note, restart: the language and the note were kept |
| Windows x64 | The installer of 0.5.0 RC1: install, native window, normal exit, uninstall, reinstall, notes and attachments outside the program folder kept ([run](https://github.com/jongsu-king/yeobaek/actions/runs/52428152315)) |
| Ubuntu 24.04 AMD64 | The package of 0.5.0 RC1: install, writing and saving a note with the keyboard in the native window, uninstall, reinstall, notes and attachments kept ([run](https://github.com/jongsu-king/yeobaek/actions/runs/52428752751)) |

The first Ubuntu check of RC1 stopped with an error of `xdotool`, the tool that looks for the app window. The same package passed when the check was repeated. The check now repeats the search instead of stopping, and passed again. The package was not changed.

## Not checked

- The buttons of the packaged Mac app were not clicked. The window was looked at in both languages.
- The Linux ARM64 package was not installed; only its contents were checked.
- The app has not been run on a physical phone. Drive sync was not repeated with a real account; the sync code changed only in its messages.
