"""Every text the app shows, in Korean and English.

Add a text by giving it a key in ``MESSAGES`` and showing it with ``t(key)``.
A text that counts something takes ``count``; its English entry is a pair of
the form for one and the form for every other number.
"""

LANGUAGES = {"ko": "한국어", "en": "English"}

MESSAGES = {
    # Window and sidebar
    "app.name": {"ko": "여백", "en": "Yeobaek"},
    "app.window_title": {"ko": "여백 · 내 노트", "en": "Yeobaek · My notes"},
    "app.start_failed": {"ko": "여백을 시작할 수 없어요", "en": "Yeobaek could not start"},
    "app.action_failed": {"ko": "작업을 완료하지 못했어요.", "en": "The action could not be completed."},
    "view.all": {"ko": "모든 노트", "en": "All notes"},
    "view.pinned": {"ko": "즐겨찾기", "en": "Favourites"},
    "view.tasks": {"ko": "할 일", "en": "To do"},
    "view.unfiled": {"ko": "미분류", "en": "Unfiled"},
    "view.trash": {"ko": "휴지통", "en": "Trash"},
    "nav.menu": {"ko": "메뉴", "en": "Menu"},
    "nav.new_note": {"ko": "새 노트", "en": "New note"},
    "nav.templates": {"ko": "템플릿으로 시작", "en": "Start from template"},
    "nav.notebooks": {"ko": "노트북", "en": "Notebooks"},
    "nav.add_notebook": {"ko": "노트북 추가", "en": "Add notebook"},
    "nav.tags": {"ko": "태그", "en": "Tags"},
    "nav.settings": {"ko": "설정 및 백업", "en": "Settings and backup"},

    # Buttons shared by several dialogs
    "button.close": {"ko": "닫기", "en": "Close"},
    "button.cancel": {"ko": "취소", "en": "Cancel"},
    "button.save": {"ko": "저장", "en": "Save"},

    # Note list and search
    "list.count": {"ko": "노트 {count}개", "en": ("{count} note", "{count} notes")},
    "list.no_text": {"ko": "본문 없음", "en": "No text"},
    "list.attachments": {"ko": "첨부 파일 {count}개", "en": ("{count} attachment", "{count} attachments")},
    "list.no_results": {"ko": "검색 결과가 없어요.", "en": "No results."},
    "list.empty": {"ko": "이곳에 노트가 없어요.", "en": "There are no notes here."},
    "sort.change": {"ko": "정렬 변경", "en": "Change sorting"},
    "sort.updated": {"ko": "최근 수정순", "en": "Last changed"},
    "sort.created": {"ko": "최근 작성순", "en": "Last created"},
    "sort.title": {"ko": "제목순", "en": "By title"},
    "search.title": {"ko": "노트 검색", "en": "Search notes"},
    "search.help": {"ko": "검색 방법", "en": "How to search"},
    "search.help_scope": {
        "ko": "제목, 본문, 태그, 노트북 이름을 함께 검색합니다.",
        "en": "Searches titles, text, tags and notebook names together.",
    },
    "search.help_fields": {
        "ko": 'title:"회의 기록"  tag:업무  book:프로젝트',
        "en": 'title:"meeting notes"  tag:work  book:project',
    },
    "search.help_filters": {
        "ko": "is:pinned는 즐겨찾기, is:task는 미완료 할 일, is:file은 첨부가 있는 노트입니다.",
        "en": "is:pinned finds favourites, is:task notes with open tasks, is:file notes with attachments.",
    },
    "search.help_exclude": {
        "ko": "앞에 -를 붙이면 제외합니다. 예시  -tag:보관",
        "en": "A - in front excludes the condition. Example:  -tag:archive",
    },

    # Editor
    "note.untitled": {"ko": "제목 없는 노트", "en": "Untitled note"},
    "editor.body_hint": {"ko": "여기에 내용을 적어보세요.", "en": "Write here."},
    "editor.empty_title": {"ko": "첫 노트를 써 보세요", "en": "Write your first note"},
    "editor.empty_hint": {
        "ko": "메모를 노트북과 태그로 정리할 수 있어요.",
        "en": "You can sort notes with notebooks and tags.",
    },
    "editor.back": {"ko": "노트 목록", "en": "Note list"},
    "editor.preview": {"ko": "미리보기", "en": "Preview"},
    "editor.edit": {"ko": "편집", "en": "Edit"},
    "editor.attach": {"ko": "파일 첨부", "en": "Attach files"},
    "editor.formula": {"ko": "LaTeX 수식 삽입", "en": "Insert LaTeX formula"},
    "editor.bold": {"ko": "굵게", "en": "Bold"},
    "editor.italic": {"ko": "기울임", "en": "Italic"},
    "editor.heading": {"ko": "제목", "en": "Heading"},
    "editor.list": {"ko": "목록", "en": "List"},
    "editor.checklist": {"ko": "체크리스트", "en": "Checklist"},
    "editor.quote": {"ko": "인용", "en": "Quote"},
    "editor.code": {"ko": "인라인 코드", "en": "Inline code"},
    "editor.characters": {"ko": "{count}자", "en": ("{count} character", "{count} characters")},
    "editor.saving": {"ko": "저장 중…", "en": "Saving…"},
    "editor.saved": {"ko": "이 기기에 저장됨", "en": "Saved on this device"},
    "editor.save_failed": {
        "ko": "저장 실패 · 다시 편집하거나 저장하세요",
        "en": "Not saved · edit or save again",
    },
    "editor.conflict": {
        "ko": "수정 충돌 · 노트 메뉴에서 버전 보기",
        "en": "Conflicting changes · see the versions in the note menu",
    },
    "find.title": {"ko": "본문에서 찾기", "en": "Find in note"},
    "find.previous": {"ko": "이전 일치 항목", "en": "Previous match"},
    "find.next": {"ko": "다음 일치 항목", "en": "Next match"},
    "find.close": {"ko": "본문 찾기 닫기", "en": "Close find"},
    "find.count": {"ko": "{count}곳", "en": ("{count} match", "{count} matches")},

    # Notebooks and tags
    "notebook.fallback": {"ko": "노트북", "en": "Notebook"},
    "notebook.new": {"ko": "새 노트북", "en": "New notebook"},
    "notebook.name": {"ko": "노트북 이름", "en": "Notebook name"},
    "notebook.create": {"ko": "만들기", "en": "Create"},
    "notebook.rename": {"ko": "노트북 이름 변경", "en": "Rename notebook"},
    "notebook.new_name": {"ko": "새 이름", "en": "New name"},
    "notebook.move_title": {"ko": "노트북으로 이동", "en": "Move to notebook"},
    "notebook.move": {"ko": "이동", "en": "Move"},
    "tag.add_title": {"ko": "태그 추가", "en": "Add tag"},
    "tag.name": {"ko": "태그 이름", "en": "Tag name"},
    "tag.add": {"ko": "추가", "en": "Add"},
    "tag.remove": {"ko": "이 노트에서 삭제", "en": "Remove from this note"},

    # Note menu, revisions and conflicts
    "menu.title": {"ko": "노트 메뉴", "en": "Note menu"},
    "menu.history": {"ko": "수정 기록", "en": "Revision history"},
    "menu.duplicate": {"ko": "노트 복제", "en": "Duplicate note"},
    "menu.export_markdown": {"ko": "Markdown으로 내보내기", "en": "Export as Markdown"},
    "menu.export_zip": {"ko": "첨부와 함께 ZIP 내보내기", "en": "Export as ZIP with attachments"},
    "menu.restore": {"ko": "휴지통에서 복원", "en": "Restore from trash"},
    "menu.trash": {"ko": "휴지통으로 이동", "en": "Move to trash"},
    "menu.conflicts": {"ko": "충돌한 버전 보기", "en": "Show conflicting versions"},
    "menu.copy_title": {"ko": "{title} (복사)", "en": "{title} (copy)"},
    "history.title": {"ko": "최근 수정 기록", "en": "Recent revisions"},
    "history.current": {"ko": "{date} · 현재", "en": "{date} · current"},
    "history.restore": {"ko": "이 버전 복원", "en": "Restore this version"},
    "history.restored": {
        "ko": "이전 내용을 새 수정 기록으로 복원했어요.",
        "en": "The earlier version was restored as a new revision.",
    },
    "conflict.title": {"ko": "충돌한 버전", "en": "Conflicting versions"},
    "conflict.trashed": {"ko": "휴지통으로 이동된 버전", "en": "This version was moved to the trash"},
    "conflict.use": {"ko": "이 버전 사용", "en": "Use this version"},
    "conflict.copy": {"ko": "복사", "en": "Copy"},

    # Attachments and their previews
    "attachment.menu": {"ko": "첨부 파일 메뉴", "en": "Attachment menu"},
    "attachment.close_preview": {"ko": "첨부 미리보기 닫기", "en": "Close attachment preview"},
    "attachment.default_name": {"ko": "첨부 파일", "en": "attachment"},
    "attachment.size": {"ko": "{count:,}바이트", "en": ("{count:,} byte", "{count:,} bytes")},
    "attachment.not_here": {
        "ko": "이 기기에 파일이 아직 없습니다. Google Drive 동기화 후 다시 열어 주세요.",
        "en": "This file is not on this device yet. Sync with Google Drive and open it again.",
    },
    "attachment.open_elsewhere": {"ko": "다른 앱에서 열기", "en": "Open in another app"},
    "attachment.save": {"ko": "파일 저장", "en": "Save file"},
    "attachment.remove": {"ko": "노트에서 첨부 제거", "en": "Remove from note"},
    "attachment.note_changed": {
        "ko": "노트가 바뀌었어요. 첨부할 노트를 다시 열어 주세요.",
        "en": "Another note is open now. Open the note you want to attach the files to again.",
    },
    "attachment.some_failed": {
        "ko": "{added}개 첨부 · {failed}개 실패 · {error}",
        "en": "{added} attached · {failed} failed · {error}",
    },
    "attachment.added": {
        "ko": "파일 {count}개를 첨부했어요.",
        "en": ("{count} file attached.", "{count} files attached."),
    },
    "attachment.already_added": {"ko": "이미 첨부한 파일입니다.", "en": "This file is already attached."},
    "attachment.too_large": {
        "ko": "파일 하나는 {size} MiB까지 첨부할 수 있어요.",
        "en": "Each attached file can be up to {size} MiB.",
    },
    "file.unreadable": {"ko": "{name}의 내용을 읽을 수 없어요.", "en": "The contents of {name} could not be read."},
    "preview.zoom_out": {"ko": "축소", "en": "Zoom out"},
    "preview.zoom_in": {"ko": "확대", "en": "Zoom in"},
    "preview.zoom_reset": {"ko": "확대 초기화", "en": "Reset zoom"},
    "preview.image_failed": {"ko": "이미지 내용을 표시할 수 없어요.", "en": "This image cannot be shown."},
    "preview.empty_file": {"ko": "비어 있는 파일", "en": "Empty file"},
    "preview.beginning_only": {
        "ko": "파일 앞부분을 표시합니다.",
        "en": "Only the beginning of the file is shown.",
    },
    "preview.failed": {
        "ko": "이 파일을 미리 볼 수 없어요. 첨부 파일 메뉴에서 원본을 열거나 저장해 주세요.",
        "en": "This file cannot be previewed. Open or save the original from the attachment menu.",
    },
    "pdf.no_pages": {"ko": "페이지가 없는 PDF입니다.", "en": "This PDF has no pages."},
    "pdf.previous": {"ko": "이전 페이지", "en": "Previous page"},
    "pdf.next": {"ko": "다음 페이지", "en": "Next page"},
    "pdf.position": {"ko": "{page} / {total}쪽", "en": "Page {page} of {total}"},
    "pdf.image_label": {"ko": "PDF {page}쪽", "en": "PDF page {page}"},
    "pdf.no_text": {
        "ko": "이 페이지에 표시할 수 있는 텍스트가 없어요.",
        "en": "This page has no text that can be shown.",
    },
    "pdf.text_preview": {"ko": "PDF 텍스트 미리보기", "en": "PDF text preview"},
    "pdf.bad_size": {"ko": "PDF 페이지의 크기를 읽을 수 없어요.", "en": "The size of the PDF page could not be read."},
    "pdf.bad_colors": {
        "ko": "PDF 페이지의 색상 형식을 읽을 수 없어요.",
        "en": "The colour format of the PDF page could not be read.",
    },
    "pdf.encrypted": {
        "ko": "암호가 설정된 PDF입니다. 원본 파일로 열어 주세요.",
        "en": "This PDF is protected with a password. Open the original file instead.",
    },
    "sheet.name": {"ko": "시트", "en": "Sheet"},
    "sheet.previous_rows": {"ko": "이전 행", "en": "Previous rows"},
    "sheet.next_rows": {"ko": "다음 행", "en": "Next rows"},
    "sheet.previous_columns": {"ko": "이전 열", "en": "Previous columns"},
    "sheet.next_columns": {"ko": "다음 열", "en": "Next columns"},
    "sheet.rows": {"ko": "행 {first}–{last}", "en": ("Row {first}", "Rows {first}–{last}")},
    "sheet.columns": {"ko": "열 {first}–{last}", "en": ("Column {first}", "Columns {first}–{last}")},
    "sheet.no_values": {"ko": "이 범위에 셀 값이 없어요.", "en": "There are no cell values in this range."},
    "sheet.too_large": {
        "ko": "이 Excel 파일은 미리보기에 펼치기에는 너무 큽니다. 원본 파일로 열어 주세요.",
        "en": "This Excel file is too large to preview. Open the original file instead.",
    },
    "sheet.no_tables": {
        "ko": "이 Excel 파일에 표시할 수 있는 표 시트가 없습니다.",
        "en": "This Excel file has no worksheet that can be shown.",
    },
    "sheet.bad_encoding": {
        "ko": "CSV·TSV 파일의 문자 인코딩을 읽을 수 없습니다. UTF-8로 저장해 주세요.",
        "en": "The character encoding of this CSV or TSV file could not be read. Save it as UTF-8.",
    },

    # LaTeX formulas
    "formula.title": {"ko": "LaTeX 수식", "en": "LaTeX formula"},
    "formula.hint": {
        "ko": "미리보기에서 수식을 확인할 수 있어요.",
        "en": "Open the preview to see the rendered formula.",
    },
    "formula.inline": {"ko": "문장 안에 넣기", "en": "Insert in the line"},
    "formula.display": {"ko": "별도 줄에 넣기", "en": "Insert on its own line"},

    # Templates
    "template.title": {"ko": "노트 템플릿", "en": "Note templates"},
    "template.daily": {"ko": "오늘의 기록", "en": "Daily log"},
    "template.daily_body": {
        "ko": "## 오늘 한 일\n\n\n## 떠오른 생각\n\n\n## 다음 할 일\n\n- [ ] ",
        "en": "## Done today\n\n\n## Thoughts\n\n\n## Next steps\n\n- [ ] ",
    },
    "template.meeting": {"ko": "회의록", "en": "Meeting minutes"},
    "template.meeting_body": {
        "ko": "## 안건\n\n\n## 논의 내용\n\n\n## 결정 사항\n\n\n## 할 일\n\n- [ ] ",
        "en": "## Agenda\n\n\n## Discussion\n\n\n## Decisions\n\n\n## To do\n\n- [ ] ",
    },
    "template.research": {"ko": "실험 기록", "en": "Experiment record"},
    "template.research_body": {
        "ko": "## 목적\n\n\n## 시료 및 조건\n\n\n## 관찰 결과\n\n\n## 다음 확인 사항\n\n- [ ] ",
        "en": "## Purpose\n\n\n## Samples and conditions\n\n\n## Observations\n\n\n## To check next\n\n- [ ] ",
    },
    "template.tasks": {"ko": "할 일 목록", "en": "Task list"},
    "template.tasks_body": {"ko": "- [ ] \n- [ ] \n- [ ] ", "en": "- [ ] \n- [ ] \n- [ ] "},

    # Settings, import, export and backup
    "settings.language": {"ko": "언어 (Language)", "en": "Language"},
    "settings.import_notes": {"ko": "Markdown·텍스트 노트 가져오기", "en": "Import Markdown or text notes"},
    "settings.export_backup": {"ko": "전체 노트 백업 저장", "en": "Save a backup of all notes"},
    "settings.import_backup": {"ko": "백업 파일 가져오기", "en": "Import a backup file"},
    "import.done": {"ko": "노트 {count}개를 가져왔어요.", "en": ("{count} note imported.", "{count} notes imported.")},
    "import.bad_encoding": {
        "ko": "{name}의 문자 인코딩을 읽을 수 없어요. UTF-8 파일을 선택해 주세요.",
        "en": "The character encoding of {name} could not be read. Choose a UTF-8 file.",
    },
    "import.not_text": {
        "ko": "{name}은 텍스트 파일로 읽을 수 없어요.",
        "en": "{name} could not be read as a text file.",
    },
    "backup.nothing": {"ko": "백업할 노트가 없어요.", "en": "There are no notes to back up."},
    "backup.missing": {
        "ko": "이 기기에 없는 첨부 파일 {count}개는 동기화 후 백업해 주세요.",
        "en": (
            "{count} attachment is not on this device. Sync, then save the backup again.",
            "{count} attachments are not on this device. Sync, then save the backup again.",
        ),
    },
    "backup.wrong_file": {"ko": "여백 백업 파일을 선택해 주세요.", "en": "Choose a Yeobaek backup file."},
    "backup.bad_attachment_list": {
        "ko": "백업의 첨부 목록이 잘못되었습니다.",
        "en": "The list of attachments in the backup is not valid.",
    },
    "backup.bad_attachment": {
        "ko": "백업에서 첨부 파일을 읽을 수 없어요.",
        "en": "An attachment in the backup could not be read.",
    },
    "backup.imported": {"ko": "백업을 가져왔어요.", "en": "The backup was imported."},
    "export.missing": {
        "ko": "{name} 파일이 이 기기에 없습니다. Google Drive 동기화 후 다시 내보내세요.",
        "en": "{name} is not on this device. Sync with Google Drive and export again.",
    },
    "export.not_possible": {
        "ko": "{name} 첨부 파일을 내보낼 수 없습니다.",
        "en": "The attachment {name} cannot be exported.",
    },
    "export.damaged": {
        "ko": "{name} 첨부 파일의 내용이 저장된 ID와 일치하지 않습니다.",
        "en": "The contents of the attachment {name} do not match its stored ID.",
    },

    # Google Drive dialog and status
    "drive.not_connected": {"ko": "동기화 연결", "en": "Connect sync"},
    "drive.about": {
        "ko": "연결하면 이 기기의 노트가 선택한 Google 계정의 여백 데이터에 저장됩니다.",
        "en": "Once connected, the notes on this device are stored in Yeobaek's data in the Google account you choose.",
    },
    "drive.account": {"ko": "Google 계정", "en": "Google account"},
    "drive.same_account": {
        "ko": "다른 기기에서도 같은 Google 계정으로 연결하세요.",
        "en": "Connect your other devices with the same Google account.",
    },
    "drive.needs_client": {
        "ko": "Google Cloud에서 다운로드한 데스크톱 OAuth 클라이언트 JSON이 필요합니다.",
        "en": "You need the desktop OAuth client JSON downloaded from Google Cloud.",
    },
    "drive.disconnect": {"ko": "연결 해제", "en": "Disconnect"},
    "drive.sync_now": {"ko": "지금 동기화", "en": "Sync now"},
    "drive.connect": {"ko": "Drive 연결", "en": "Connect Drive"},
    "drive.other_client": {"ko": "다른 OAuth 파일 선택", "en": "Choose another OAuth file"},
    "drive.connecting": {"ko": "Google 계정 연결 중…", "en": "Connecting to Google…"},
    "drive.syncing": {"ko": "동기화 중…", "en": "Syncing…"},
    "drive.synced": {"ko": "동기화 완료 · {time}", "en": "Synced · {time}"},
    "drive.partly_synced": {
        "ko": "일부 동기화 · 읽지 못한 기록 {count}개",
        "en": ("Partly synced · {count} unreadable record", "Partly synced · {count} unreadable records"),
    },
    "drive.reconnect": {"ko": "다시 연결 필요", "en": "Reconnect needed"},
    "drive.waiting": {"ko": "동기화 대기 · 연결 확인", "en": "Sync waiting · check the connection"},
    "drive.check": {"ko": "연결 확인 필요", "en": "Check the connection"},
    "drive.check_message": {
        "ko": "Google Drive 연결을 확인해 주세요.",
        "en": "Check the connection to Google Drive.",
    },
    "drive.module_missing": {"ko": "Google 로그인 모듈 필요", "en": "Google login module needed"},
    "drive.module_missing_message": {
        "ko": "모바일용 Google 로그인 모듈과 OAuth 설정이 포함된 빌드가 필요해요.",
        "en": "This needs a build that includes the mobile Google login module and the OAuth settings.",
    },
    "drive.mobile_client_missing": {
        "ko": "이 모바일 빌드에 플랫폼용 Google OAuth 클라이언트 설정이 필요합니다.",
        "en": "This mobile build needs the Google OAuth client settings for its platform.",
    },
    "drive.allow": {"ko": "Google Drive 권한을 허용해 주세요.", "en": "Allow access to Google Drive."},

    # Google login and Drive errors
    "login.choose_client": {
        "ko": "Google Cloud의 데스크톱 앱 OAuth 클라이언트 JSON을 선택하세요.",
        "en": "Choose the OAuth client JSON of a desktop app from Google Cloud.",
    },
    "login.expired": {
        "ko": "Google 연결이 만료되었습니다. 다시 연결하세요.",
        "en": "The connection to Google has expired. Connect again.",
    },
    "login.not_confirmed": {
        "ko": "Google 로그인 정보를 확인할 수 없습니다. 계정과 OAuth 설정을 확인한 뒤 다시 연결하세요.",
        "en": "The Google login could not be confirmed. Check the account and the OAuth settings, then connect again.",
    },
    "login.scope_missing": {
        "ko": "Google 드라이브 앱 데이터 권한을 허용한 뒤 다시 연결하세요.",
        "en": "Allow access to the app's data in Google Drive, then connect again.",
    },
    "login.mobile_only": {
        "ko": "모바일에서는 해당 기기의 Google 로그인 연결이 필요합니다.",
        "en": "On mobile, connect through the Google login of the device.",
    },
    "login.wrong_address": {"ko": "여백 로그인 주소가 아닙니다.", "en": "This is not the Yeobaek login address."},
    "login.bad_response": {
        "ko": "로그인 응답의 형식이 올바르지 않습니다.",
        "en": "The login response is not valid.",
    },
    "login.bad_state": {
        "ko": "로그인 요청을 확인할 수 없습니다. 여백에서 다시 시도하세요.",
        "en": "The login request could not be confirmed. Try again in Yeobaek.",
    },
    "login.done": {
        "ko": "Google 로그인 응답을 여백에 전달했습니다. 이 창을 닫고 앱으로 돌아가세요.",
        "en": "The Google login response was passed to Yeobaek. Close this window and return to the app.",
    },
    "login.denied": {
        "ko": "Google 드라이브 권한이 허용되지 않았습니다.",
        "en": "Access to Google Drive was not allowed.",
    },
    "login.denied_page": {
        "ko": "Google 권한이 허용되지 않았습니다. 여백에서 다시 시도할 수 있습니다.",
        "en": "Access to Google was not allowed. You can try again in Yeobaek.",
    },
    "login.no_port": {
        "ko": "Google 로그인 응답을 받을 로컬 포트를 열 수 없습니다.",
        "en": "The local port that receives the Google login response could not be opened.",
    },
    "login.no_browser": {
        "ko": "기본 브라우저를 열 수 없습니다. 시스템의 기본 브라우저 설정을 확인하세요.",
        "en": "The default browser could not be opened. Check the default browser in the system settings.",
    },
    "login.timed_out": {
        "ko": "Google 로그인 시간이 초과되었습니다. 다시 연결하세요.",
        "en": "The Google login timed out. Connect again.",
    },
    "login.other_account_bound": {
        "ko": "이 기기에 이미 연결했던 Google 계정이 있습니다. 같은 계정으로 다시 연결하세요.",
        "en": "This device was already connected to a Google account. Connect with the same account again.",
    },
    "login.connect_first": {"ko": "Google 드라이브에 먼저 연결하세요.", "en": "Connect to Google Drive first."},
    "login.bad_token": {
        "ko": "Google 액세스 토큰의 형식이 올바르지 않습니다.",
        "en": "The Google access token is not valid.",
    },
    "login.unknown_account": {
        "ko": "연결한 Google 계정을 확인할 수 없습니다.",
        "en": "The connected Google account could not be confirmed.",
    },
    "login.bad_lifetime": {
        "ko": "Google 연결 유효 시간을 확인할 수 없습니다.",
        "en": "How long the Google connection is valid could not be confirmed.",
    },
    "login.account_changed": {
        "ko": "Google 로그인 계정이 달라졌습니다. 같은 계정으로 다시 연결하세요.",
        "en": "The Google account has changed. Connect with the same account again.",
    },
    "remote.unreadable": {
        "ko": "Google 드라이브에서 받은 데이터를 읽을 수 없습니다.",
        "en": "The data received from Google Drive could not be read.",
    },
    "remote.bad_data": {
        "ko": "Google 드라이브 데이터의 형식이 올바르지 않습니다.",
        "en": "The data from Google Drive is not valid.",
    },
    "remote.attachment_too_large": {
        "ko": "Drive에 있는 첨부 파일이 64 MiB를 초과합니다.",
        "en": "An attachment in Drive is larger than 64 MiB.",
    },
    "remote.no_connection": {
        "ko": "Google에 접속할 수 없습니다. 인터넷 연결을 확인한 뒤 다시 시도하세요.",
        "en": "Google could not be reached. Check the internet connection and try again.",
    },
    "remote.forbidden": {
        "ko": "Google 드라이브 접근이 거부되었습니다. Drive API 설정과 계정 권한을 확인하세요.",
        "en": "Google Drive refused access. Check the Drive API settings and the permissions of the account.",
    },
    "remote.not_found": {
        "ko": "Google 드라이브 동기화 파일을 찾을 수 없습니다. 다시 동기화하세요.",
        "en": "A sync file in Google Drive could not be found. Sync again.",
    },
    "remote.too_many_requests": {
        "ko": "Google 드라이브 요청이 많습니다. 잠시 후 다시 동기화하세요.",
        "en": "There were too many requests to Google Drive. Sync again in a moment.",
    },
    "remote.failed": {
        "ko": "Google 요청에 실패했습니다 ({status}). 다시 시도하세요.",
        "en": "The request to Google failed ({status}). Try again.",
    },
    "remote.bad_sync_file": {
        "ko": "Google 드라이브 동기화 파일의 형식이 올바르지 않습니다.",
        "en": "A sync file in Google Drive is not valid.",
    },
    "remote.no_revision_id": {
        "ko": "Google 드라이브 수정 기록 ID가 없습니다.",
        "en": "A revision in Google Drive has no ID.",
    },
    "remote.wrong_revision_ids": {
        "ko": "Google 드라이브 수정 기록 ID가 일치하지 않습니다.",
        "en": "The revision IDs in Google Drive do not match.",
    },
    "remote.incomplete_list": {
        "ko": "Google 드라이브 파일 목록을 끝까지 확인할 수 없습니다. 다시 동기화하세요.",
        "en": "The list of files in Google Drive could not be read to the end. Sync again.",
    },
    "remote.no_file_id": {
        "ko": "Google 드라이브에서 파일 ID를 발급받지 못했습니다.",
        "en": "Google Drive did not provide a file ID.",
    },
    "remote.different_record": {
        "ko": "Drive에 있는 기록이 이 기기의 업로드와 다릅니다. 다시 동기화하세요.",
        "en": "A record in Drive differs from the upload of this device. Sync again.",
    },
    "remote.local_attachment": {
        "ko": "기기의 첨부 파일을 확인할 수 없습니다.",
        "en": "An attachment on this device could not be verified.",
    },
    "remote.different_attachment": {
        "ko": "Drive에 있는 첨부 파일이 이 기기의 파일과 다릅니다.",
        "en": "An attachment in Drive differs from the file on this device.",
    },
    "remote.no_upload_address": {
        "ko": "Google 드라이브의 대용량 업로드 주소를 확인할 수 없습니다.",
        "en": "The Google Drive address for large uploads could not be confirmed.",
    },
    "remote.bad_upload_position": {
        "ko": "Drive에서 받은 업로드 진행 위치가 올바르지 않습니다.",
        "en": "The upload position received from Drive is not valid.",
    },
    "remote.upload_incomplete": {
        "ko": "Drive 업로드를 아직 완료하지 못했습니다. 다시 동기화하세요.",
        "en": "The upload to Drive is not finished yet. Sync again.",
    },

    # Checks of stored, imported and synchronized records
    "store.bad_revision_ids": {
        "ko": "수정 기록 ID 목록이 잘못되었습니다.",
        "en": "The list of revision IDs is not valid.",
    },
    "store.repeated_revision_ids": {"ko": "수정 기록 ID가 중복되었습니다.", "en": "A revision ID appears twice."},
    "store.bad_attachment_id": {"ko": "첨부 파일 ID가 올바르지 않습니다.", "en": "The attachment ID is not valid."},
    "store.unreadable_attachment": {
        "ko": "첨부 파일을 읽을 수 없습니다.",
        "en": "The attachment could not be read.",
    },
    "store.attachment_too_large": {
        "ko": "한 파일은 64 MiB까지 첨부할 수 있습니다.",
        "en": "An attached file can be up to 64 MiB.",
    },
    "store.damaged_attachment": {
        "ko": "첨부 파일의 내용이 저장된 ID와 일치하지 않습니다.",
        "en": "The contents of the attachment do not match its stored ID.",
    },
    "store.bad_kind": {
        "ko": "노트 또는 노트북 종류가 잘못되었습니다.",
        "en": "The record is neither a note nor a notebook.",
    },
    "store.bad_entity_id": {
        "ko": "노트 또는 노트북 ID가 잘못되었습니다.",
        "en": "The ID of the note or notebook is not valid.",
    },
    "store.bad_date": {
        "ko": "작성 또는 수정 날짜가 잘못되었습니다.",
        "en": "The creation or change date is not valid.",
    },
    "store.no_deletion_date": {"ko": "삭제 날짜가 없습니다.", "en": "The deletion date is missing."},
    "store.bad_deletion_date": {"ko": "삭제 날짜가 잘못되었습니다.", "en": "The deletion date is not valid."},
    "store.bad_notebook_name": {"ko": "노트북 이름이 잘못되었습니다.", "en": "The notebook name is not valid."},
    "store.bad_notebook_id": {"ko": "노트북 ID가 잘못되었습니다.", "en": "The notebook ID is not valid."},
    "store.bad_tags": {"ko": "태그가 잘못되었습니다.", "en": "The tags are not valid."},
    "store.bad_pinned": {"ko": "노트 고정 상태가 잘못되었습니다.", "en": "The favourite mark of the note is not valid."},
    "store.bad_title": {"ko": "노트 제목이 잘못되었습니다.", "en": "The note title is not valid."},
    "store.bad_body": {"ko": "노트 본문이 잘못되었습니다.", "en": "The note text is not valid."},
    "store.history_mismatch": {
        "ko": "노트의 수정 이력이 일치하지 않습니다.",
        "en": "The revision history of the note does not match.",
    },
    "store.bad_record_list": {
        "ko": "동기화 기록 목록이 잘못되었습니다.",
        "en": "The list of sync records is not valid.",
    },
    "store.bad_record_id": {"ko": "동기화 기록 ID가 잘못되었습니다.", "en": "The ID of a sync record is not valid."},
    "store.bad_record_order": {
        "ko": "동기화 기록 순서가 잘못되었습니다.",
        "en": "The order of the sync records is not valid.",
    },
    "store.own_parent": {
        "ko": "자기 자신을 이전 수정 기록으로 지정할 수 없습니다.",
        "en": "A revision cannot be its own earlier revision.",
    },
    "store.other_kind": {
        "ko": "이 ID에 다른 종류의 항목이 있습니다.",
        "en": "This ID belongs to a different kind of record.",
    },
    "store.different_record": {
        "ko": "같은 ID의 동기화 기록에 다른 내용이 있습니다.",
        "en": "Two sync records with the same ID have different contents.",
    },
    "store.bad_account": {"ko": "Drive 계정 ID가 잘못되었습니다.", "en": "The Drive account ID is not valid."},
    "store.no_account": {"ko": "Drive 계정 ID가 없습니다.", "en": "The Drive account ID is missing."},
    "store.no_wal": {"ko": "SQLite WAL을 활성화할 수 없습니다.", "en": "SQLite WAL mode could not be turned on."},
    "store.bad_patch": {
        "ko": "유효한 노트 또는 노트북이 필요합니다.",
        "en": "A valid note or notebook is required.",
    },
    "store.missing_parent": {
        "ko": "이 항목의 이전 수정 기록이 기기에 없습니다.",
        "en": "The earlier revision of this record is not on this device.",
    },
    "store.choose_parent": {
        "ko": "수정할 이전 기록을 선택해 주세요.",
        "en": "Choose the earlier revision to change.",
    },
    "store.order_out_of_range": {
        "ko": "수정 기록 순서가 허용 범위를 벗어났습니다.",
        "en": "The order of the revisions is out of range.",
    },
    "store.bad_attachment_list": {
        "ko": "첨부 파일 목록이 올바르지 않습니다.",
        "en": "The list of attachments is not valid.",
    },
    "store.bad_receipt": {
        "ko": "Drive 파일 수신 기록이 잘못되었습니다.",
        "en": "The record of a received Drive file is not valid.",
    },
    "store.empty_receipt": {
        "ko": "Drive 파일 수신 기록이 비어 있습니다.",
        "en": "The record of a received Drive file is empty.",
    },
    "store.unknown_revision": {
        "ko": "기기에 없는 수정 기록입니다.",
        "en": "This revision is not on this device.",
    },
    "store.bad_batch": {"ko": "업로드 묶음 ID가 잘못되었습니다.", "en": "The upload batch ID is not valid."},
    "store.no_batch": {"ko": "업로드 묶음 ID가 없습니다.", "en": "The upload batch ID is missing."},
    "store.bad_file_id": {"ko": "Drive 파일 ID가 잘못되었습니다.", "en": "The Drive file ID is not valid."},
    "store.no_file_id": {"ko": "Drive 파일 ID가 없습니다.", "en": "The Drive file ID is missing."},
}

# The app starts in the language it was written in; app.main() then picks the
# user's language before it draws the first screen.
_language = "ko"


def current_language():
    return _language


def set_language(code):
    """Show every following text in Korean ("ko") or English ("en")."""
    global _language
    if code not in LANGUAGES:
        raise ValueError(code)
    _language = code


def language_for(system_code):
    """Pick the app's language for a system language or locale such as ko, ko_KR.UTF-8 or en-US."""
    primary = (system_code or "").replace("-", "_").partition("_")[0].lower()
    return "ko" if primary in ("ko", "korean") else "en"


def t(key, /, **values):
    """Return the text for a key in the current language."""
    message = MESSAGES[key][_language]
    if isinstance(message, tuple):
        message = message[values["count"] != 1]
    return message.format(**values)
