# 여백

[English](README.md) · **한국어**

[![라이선스: MIT](https://img.shields.io/github/license/jongsu-king/yeobaek)](LICENSE)
[![최신 릴리스](https://img.shields.io/github/v/release/jongsu-king/yeobaek)](https://github.com/jongsu-king/yeobaek/releases/latest)
[![시험](https://github.com/jongsu-king/yeobaek/actions/workflows/tests.yml/badge.svg)](https://github.com/jongsu-king/yeobaek/actions/workflows/tests.yml)

노트북, 태그, 즐겨찾기, 제목·본문 검색, 휴지통을 갖춘 개인 노트 앱입니다. Python과 SQLite로 노트를 관리하고 Flet으로 데스크톱과 모바일의 네이티브 화면을 표시합니다. 연결이 끊긴 상태에서도 작성하고 검색할 수 있고, 원하면 자신의 Google Drive로 여러 기기를 동기화합니다.

![여백의 화면. 왼쪽에 보기·노트북·태그, 가운데에 노트 목록, 오른쪽에 수식과 표와 체크리스트가 렌더링된 노트가 보인다](docs/images/latex-preview-ko.png)

*노트 미리보기: LaTeX 수식, 표, 체크리스트. 이 문서의 그림은 모두 소스에서 실행한 한국어 화면을 브라우저에 띄워 시연용 노트로 찍은 것입니다.*

**차례:** [하는 일](#하는-일) · [설치 파일](#설치-파일) · [실행](#실행) · [사용법](#사용법) · [Google Drive 설정](#google-drive-설정) · [동작 방식](#동작-방식) · [데이터와 파일 형식](#데이터와-파일-형식) · [패키징](#패키징) · [폴더 구조](#폴더-구조) · [시험과 검증 범위](#시험과-검증-범위) · [한계](#한계) · [문제 해결](#문제-해결) · [변경 내역](#변경-내역) · [라이선스](#라이선스)

## 하는 일

- **정리:** 노트북, 태그, 즐겨찾기, 휴지통, 미완료 할 일 보기, 미분류 보기. 최근 수정순·최근 작성순·제목순으로 정렬합니다.
- **작성:** Markdown 편집과 미리보기, 체크리스트, LaTeX 수식, 회의록·실험 기록·일지·할 일 목록 템플릿.
- **첨부:** 모든 확장자의 파일을 한 파일에 64 MiB까지 붙입니다. PDF, Excel, CSV·TSV, 이미지, 텍스트는 노트 안에서 바로 봅니다.
- **찾기:** 제목·본문·태그·노트북을 함께 검색하고 조건을 조합합니다. 열어 둔 노트의 본문에서도 찾습니다.
- **되돌리기:** 저장할 때마다 수정 기록이 남아 이전 버전으로 복원할 수 있습니다.
- **동기화:** Google Drive의 앱 전용 폴더로 기기 사이를 맞춥니다. 같은 노트를 동시에 고치면 양쪽 버전을 모두 남기고 고르게 합니다.
- **내보내기:** Markdown, 첨부를 함께 담은 ZIP, 전체 JSON 백업. Markdown·텍스트 파일과 백업을 가져올 수도 있습니다.

화면은 한국어와 영어로 나옵니다. 운영체제의 첫 번째 언어가 한국어면 한국어로, 그 밖에는 영어로 시작합니다. **설정 및 백업 → 언어**에서 바꿀 수 있고, 고른 언어는 그 기기에 남습니다.

## 설치 파일

[GitHub 최신 릴리스](https://github.com/jongsu-king/yeobaek/releases/latest)에서 운영체제에 맞는 파일을 받으세요. 함께 제공하는 `SHA256SUMS.txt`로 다운로드한 파일의 SHA-256을 확인할 수 있습니다.

| 플랫폼 | 파일 | 크기 | 확인한 범위 |
|---|---|---|---|
| macOS Apple Silicon | `Yeobaek-0.5.0-macOS-arm64.zip` | 78.6 MiB | 0.5.0을 영어와 한국어로 실행해 0.4.0에서 만든 노트를 열고, 포함 코드·버전·서명 확인. 버튼 직접 클릭 미검증, Apple 공증 없음 |
| Android ARM64 | [0.4.0 릴리스](https://github.com/jongsu-king/yeobaek/releases/tag/v0.4.0)의 `Yeobaek-0.4.0-Android-arm64.apk` | 52.8 MiB | 아직 0.4.0이고 한국어 화면뿐임. Android 7.0 이상. Android 14 ARM64 에뮬레이터에서 0.3.1→0.4.0 업데이트·데이터 보존·재실행 확인. 테스트 서명, 실기기 미검증 |
| Windows x64 | `Yeobaek-0.5.0-Windows-x64-Setup.exe` | 51.6 MiB | 0.5.0 설치·네이티브 창·정상 종료·제거·재설치·외부 데이터 보존 확인. 코드 서명 없음 |
| Debian·Ubuntu ARM64 | `yeobaek_0.5.0_arm64.deb` | 51.7 MiB | 0.5.0 포함 코드·버전 확인. 0.3.0을 Ubuntu 24.04 가상 머신에서 설치·실행·저장 확인 |
| Debian·Ubuntu AMD64 | `yeobaek_0.5.0_amd64.deb` | 57.3 MiB | 0.5.0 Ubuntu 24.04 AMD64 설치·GUI 노트 저장·제거·재설치·외부 데이터 보존 확인 |
| iOS 시뮬레이터 ARM64 | `Yeobaek-0.5.0-iOS-Simulator-arm64.zip` | 73.4 MiB | 0.5.0을 iOS 26.4 시뮬레이터에 설치해 언어 변경·노트 저장·재실행 확인. PDF 페이지 이동은 0.3.0에서 확인 |

설치할 때 알아 둘 점:

- **Windows:** 코드 서명이 없어서 SmartScreen 경고가 뜰 수 있습니다. 체크섬을 확인한 뒤 실행하세요. 설치가 끝나면 시작 메뉴에서 해당 버전의 **Yeobaek**을 엽니다.
- **macOS:** Apple 공증을 받지 않은 앱이라 처음 열 때 막힐 수 있습니다. **시스템 설정 → 개인정보 보호 및 보안**에서 여는 것을 허용하세요.
- **Debian 계열 Linux:** Ubuntu 22.04와 Debian 12 이상에서 `sudo apt install ./yeobaek_0.5.0_amd64.deb`처럼 설치합니다. 필요한 시스템 패키지는 `apt`가 함께 설치합니다.

iPhone 실기기용 설치 파일은 Apple 서명 인증서와 프로비저닝 프로파일이 있어야 만들 수 있습니다. 릴리스의 iOS 파일은 시뮬레이터 전용입니다.

## 실행

Mac에서는 빌드한 `dist/Yeobaek.app`을 엽니다. 소스에서 실행하려면 Python 3.12와 [uv](https://docs.astral.sh/uv/)를 준비하고 이 폴더에서 실행합니다.

```sh
uv sync --python 3.12 --extra desktop-preview
uv run python main.py
```

`desktop-preview`는 PDF 페이지를 그림으로 그리는 `pypdfium2`를 함께 설치합니다. 없으면 PDF는 글자만 추출해 보여 줍니다.

앱 데이터는 운영체제의 애플리케이션 지원 디렉터리 아래 `Yeobaek/notes.sqlite3`에 저장됩니다. `YEOBAEK_DATA_DIR`를 설정하면 별도 경로에서 실험할 수 있습니다.

```sh
YEOBAEK_DATA_DIR=/tmp/yeobaek-try uv run python main.py
```

회귀 검사는 화면을 띄우지 않고 돌아갑니다.

```text
$ uv run python -m unittest discover -s tests
Ran 94 tests in 0.580s

OK
```

직접 빌드한 설치 파일은 `dist`에 생성됩니다. [Windows·Linux 설치 및 빌드 안내](packaging/README.md)

## 사용법

### 쓰기와 미리보기

![편집 화면. Markdown 원문과 LaTeX 수식, 표가 글자 그대로 보이고 위쪽에 서식 도구가 있다](docs/images/edit-ko.png)

*편집 화면. 도구 막대의 단추는 왼쪽부터 미리보기, 첨부, 수식, 굵게, 기울임, 제목, 목록, 체크리스트, 인용, 코드입니다.*

입력을 멈추면 0.5초 남짓 뒤에 저장합니다. 데스크톱 창을 닫을 때는 대기 중인 편집 내용을 먼저 저장하고, 저장에 실패하면 창과 입력 내용을 유지합니다. **미리보기**를 누르면 Markdown이 렌더링되고, 미리보기의 체크 상자를 누르면 본문의 `[ ]`와 `[x]`가 바뀝니다.

∑ 버튼으로 LaTeX를 삽입하거나, 본문에 `$E=mc^2$`처럼 작성하세요. 여러 줄 수식은 시작과 끝에 `$$`를 각각 별도 줄에 적습니다. 본문 수식의 앞뒤는 띄어 쓰세요. `$c$일`처럼 닫는 `$` 바로 뒤에 글자가 오거나 괄호 안에 수식만 넣으면 수식으로 바뀌지 않고 글자 그대로 남습니다. 체크리스트 항목 안의 수식도 렌더링되지 않습니다.

### 첨부와 미리보기

노트 상단의 클립 아이콘으로 파일을 붙입니다. 첨부 이름을 누르면 내용이 노트 안에 표시됩니다. 첨부 파일 메뉴(…)에서 원본을 저장하거나, 다른 앱으로 열거나, 노트에서 뺄 수 있습니다.

![노트 안에 열린 PDF 첨부. 쪽 이동과 확대 단추가 위에 있고 아래에 그래프가 있는 첫 쪽이 보인다](docs/images/pdf-preview-ko.png)

*PDF 첨부. 두 쪽짜리 시연용 문서이고 그래프의 점은 합성 데이터입니다.*

![노트 안에 열린 Excel 첨부. 시트 선택, 행과 열 이동 단추, 표가 보인다](docs/images/excel-preview-ko.png)

*Excel 첨부. 시트를 고르고 행과 열을 넘겨 봅니다. 값은 합성 데이터입니다.*

| 종류 | 확장자 | 표시 방법 |
|---|---|---|
| PDF | `.pdf` | 한 쪽씩 표시. 확대·축소·이동·확대 초기화 |
| 표 | `.xlsx` `.xlsm` `.xltx` `.xltm` `.xls` `.csv` `.tsv` | 시트별로 24행 × 8열씩 표시. `.xlsx` 계열의 수식은 계산하지 않고 수식 그대로 보여 줍니다. CSV·TSV는 UTF-8, UTF-16, CP949를 읽습니다 |
| 이미지 | `.png` `.jpg` `.jpeg` `.gif` `.webp` `.bmp` | 최대 6배까지 확대 |
| 텍스트 | `.txt` `.md` `.markdown` `.log` `.json` `.yaml` `.yml` `.xml` `.py` `.r` `.tex` `.ini` `.toml` | 파일 앞부분(64 KiB, 최대 8,000자) |
| 그 밖 | 모든 확장자 | 미리보기 없음. 저장하거나 다른 앱으로 엽니다 |

### 검색

![검색창에 is:task -tag:공부를 입력해 노트 한 개만 남은 목록](docs/images/search-ko.png)

*`is:task -tag:공부`: 미완료 할 일이 있고 `공부` 태그가 없는 노트.*

| 조건 | 뜻 |
|---|---|
| `전압 측정` | 제목, 본문, 태그, 노트북 이름을 함께 찾습니다. 단어가 모두 있어야 합니다 |
| `title:"회의 기록"` | 제목에서만. 띄어쓰기가 있으면 따옴표로 묶습니다 |
| `body:전압` | 본문에서만 |
| `tag:업무` | 태그가 정확히 일치 |
| `book:프로젝트` | 노트북 이름 |
| `is:pinned`, `is:task`, `is:file` | 즐겨찾기, 미완료 할 일이 있는 노트, 첨부가 있는 노트 |
| `-tag:보관` | 앞에 `-`를 붙이면 그 조건을 제외합니다 |

전각·반각과 대소문자를 구별하지 않습니다. **노트 메뉴 → 본문에서 찾기**는 지금 열어 둔 노트에서 찾습니다.

### 노트 메뉴

![노트 메뉴 창. 본문에서 찾기, 수정 기록, 노트 복제, Markdown으로 내보내기, 첨부와 함께 ZIP 내보내기, 휴지통으로 이동](docs/images/note-menu-ko.png)

*노트 오른쪽 위의 …를 누르면 나오는 메뉴.*

| 항목 | 하는 일 |
|---|---|
| 본문에서 찾기 | 현재 본문을 검색합니다. Enter를 누르면 일치하는 본문을 선택합니다 |
| 수정 기록 | 최근 50개까지의 버전을 보고 복원합니다. 복원도 새 수정 기록으로 남습니다 |
| 노트 복제 | 같은 내용의 새 노트를 만듭니다 |
| Markdown으로 내보내기 | 본문을 `.md` 파일로 저장합니다 |
| 첨부와 함께 ZIP 내보내기 | Markdown과 첨부 원본을 함께 저장합니다. 파일이 누락되거나 손상되면 내보내기 전에 알립니다 |
| 휴지통으로 이동 | 휴지통으로 옮깁니다. 휴지통에서는 복원으로 바뀝니다 |
| 충돌한 버전 보기 | 동시 수정이 있을 때만 나타납니다. 적용할 버전을 고르거나 별도 노트로 복사합니다 |

왼쪽 아래의 **설정 및 백업**에는 언어 선택, Markdown·텍스트 노트 가져오기(여러 파일 가능), 전체 노트 백업 저장, 백업 파일 가져오기가 있습니다.

### 단축키

| 키 | 하는 일 |
|---|---|
| `Ctrl/Cmd+N` | 새 노트 |
| `Ctrl/Cmd+S` | 바로 저장 |
| `Ctrl/Cmd+K` | 노트 검색창으로 이동 |
| `Ctrl/Cmd+F` | 본문에서 찾기 |
| `F3` 또는 `Ctrl/Cmd+G` | 다음 일치 |
| `Shift+F3` 또는 `Ctrl/Cmd+Shift+G` | 이전 일치 |
| `Escape` | 찾기 닫기 |

### 좁은 화면

![폭 400픽셀에서 본 노트 목록과 노트 화면](docs/images/narrow-ko.png)

*폭이 850픽셀보다 좁으면 목록과 노트를 한 화면씩 보여 줍니다. 브라우저 창을 폭 400픽셀로 줄여 찍은 것이고 휴대전화 화면이 아닙니다.*

## Google Drive 설정

동기화는 선택입니다. 연결하지 않으면 노트는 이 기기에만 저장됩니다.

모든 기기에서 같은 Google 계정과 같은 Google Cloud 프로젝트의 OAuth 클라이언트를 사용합니다. 노트 수정 이력은 Drive의 [앱 데이터 폴더](https://developers.google.com/workspace/drive/api/guides/appdata)에 저장됩니다. 동시 수정이 발견되면 **노트 메뉴 → 충돌한 버전 보기**에서 적용할 버전을 선택하거나 별도 노트로 복사할 수 있습니다.

1. [Google Cloud 콘솔](https://console.cloud.google.com/)에서 프로젝트를 만들고 Google Drive API를 사용 설정합니다.
2. Google 인증 플랫폼에서 앱 이름과 대상, 테스트 사용자를 설정합니다. 데이터 액세스 범위는 `https://www.googleapis.com/auth/drive.appdata`를 사용합니다.
3. Mac, Windows, Linux에서는 **데스크톱 앱** 유형의 OAuth 클라이언트를 만들고 JSON을 다운로드합니다.
4. 여백의 **Google Drive → Drive 연결**에서 JSON을 선택한 뒤 시스템 브라우저에서 권한을 허용합니다. `YEOBAEK_GOOGLE_CLIENT_JSON`에 설정 파일 경로를 지정할 수도 있습니다.
5. Android와 iOS는 각 플랫폼용 OAuth 클라이언트와 빌드 구성이 필요합니다. [모바일 설정](mobile_auth/README.md)을 참고하세요.

제공하는 모바일 빌드는 개발용 Google OAuth 구성으로 만들었습니다. Google 프로젝트가 테스트 상태인 동안에는 등록된 테스트 사용자만 로그인할 수 있습니다. 자신의 Google 계정과 프로젝트로 모바일을 사용하려면 위 설정을 적용해 다시 빌드하세요.

연결된 앱은 저장 후 동기화를 요청하고 30초마다 Drive의 변경을 확인합니다. 일시적인 네트워크 오류에는 재시도하며, 서버에서 일부 기록을 읽을 수 없으면 동기화 상태에 개수를 표시합니다. 데스크톱 앱은 마지막으로 연결한 OAuth JSON의 위치를 기억합니다. 토큰은 실행 중 메모리에 보관하므로 재실행 후 **Drive 연결**을 누릅니다.

## 동작 방식

```mermaid
flowchart LR
  UI["화면<br/>yeobaek/app.py"] -->|"저장할 때마다 새 수정 기록"| DB[("notes.sqlite3<br/>yeobaek/store.py")]
  DB --> UI
  DB --> PV["첨부 미리보기<br/>yeobaek/previews.py"] --> UI
  DB --> EX["내보내기<br/>yeobaek/exports.py"]
  DB <--> DR["동기화<br/>yeobaek/drive.py"]
  DR <--> GD["Google Drive<br/>앱 데이터 폴더"]
```

노트를 고칠 때 기존 기록을 덮어쓰지 않습니다. 저장할 때마다 노트 전체를 담은 새 수정 기록을 추가하고, 어느 기록을 고친 것인지 부모 기록의 ID를 함께 적습니다(`Store.put`). 다른 기록의 부모가 아닌 기록이 최신 버전입니다. 두 기기가 같은 버전을 따로 고치면 최신 버전이 둘이 되고, 앱은 이것을 충돌로 보여 줍니다.

```mermaid
flowchart LR
  R1["수정 기록 1"] --> A["기기 A에서 오프라인 수정"]
  R1 --> B["기기 B에서 오프라인 수정"]
  A --> S["동기화"]
  B --> S
  S --> C["최신 버전이 둘:<br/>충돌한 버전 보기"]
  C --> P["한 버전을 고름"]
  C --> D["별도 노트로 복사"]
```

- **동기화 순서** (`DriveSession.sync`): Drive에서 새 기록을 받고, 아직 보내지 않은 기록을 250개씩 묶어 올리고, 본문에서 참조하는 첨부를 맞춥니다. 저장하면 3초 뒤에, 그 밖에는 30초마다 실행합니다.
- **계정 고정:** 데이터 폴더 하나는 처음 연결한 Google 계정에 묶입니다. 다른 계정으로는 연결되지 않습니다.
- **첨부:** 내용의 SHA-256으로 구별하므로 같은 파일을 여러 노트에 붙여도 한 번만 저장합니다. 읽을 때 무결성을 확인합니다. 손상된 로컬 첨부는 보존하고, 다음 동기화에서 정상 원본이 있으면 받아 복구합니다.
- **파일 저장:** 데스크톱의 백업·파일 저장은 임시 파일을 완성한 뒤 교체합니다. 도중에 실패해도 기존 파일이 남습니다.

## 데이터와 파일 형식

| 대상 | 내용 |
|---|---|
| `Yeobaek/notes.sqlite3` | 노트, 노트북, 수정 기록, 첨부 원본이 모두 든 SQLite 데이터베이스 |
| `yeobaek-backup.json` | 전체 백업. `format`이 `yeobaek-backup-v1`이고 수정 기록과 첨부(base64)를 담습니다 |
| Markdown 내보내기 | 본문 하나를 담은 `.md` |
| ZIP 내보내기 | `note.md`와 `attachments/`. 본문의 첨부 링크를 상대 경로로 바꿉니다 |
| 가져오기 | `.md` `.markdown` `.txt` (UTF-8, 또는 BOM이 있는 UTF-16). Markdown은 첫 줄의 `# 제목`을 제목으로 씁니다 |

시연용 PDF 노트를 내보낸 ZIP의 내용입니다.

```text
attachments/d90001809a92…24678e-demo_report.pdf   31262
note.md                                             166
```

| 환경 변수 | 뜻 |
|---|---|
| `YEOBAEK_DATA_DIR` | 데이터 폴더. 이 아래에 `Yeobaek/notes.sqlite3`가 생깁니다 |
| `YEOBAEK_GOOGLE_CLIENT_JSON` | 데스크톱용 Google OAuth 클라이언트 JSON의 경로 |

## 패키징

[Flet 빌드 도구](https://flet.dev/docs/publish/)로 대상 운영체제의 빌드를 만들 수 있습니다. Windows와 Debian 계열 Linux 설치 파일은 사전 빌드된 대상 런타임을 묶는 [패키징 도구](packaging/README.md)로도 만듭니다.

| 타깃 | 프로젝트 폴더에서 실행 |
|---|---|
| macOS | `uv run flet build macos` |
| Windows | `uv run flet build windows` |
| Linux | `uv run flet build linux` |
| Android | `uv run flet build apk` |
| iOS 시뮬레이터 | `uv run flet build ios-simulator` |
| iPhone·iPad | Apple 개발자 팀과 서명 설정 후 `uv run flet build ipa` |

Mac의 PyInstaller 패키징 방법은 `uv pip install pyinstaller` 후 `uv run python packaging/build_macos.py --build-number 3`입니다. 이 도구는 격리된 폴더에서 빌드하고 앱 번들의 버전 정보를 보정하며 PDFium을 포함해 서명을 확인합니다. Python 코드 수정판은 [기존 네이티브 런타임을 재사용하는 패키징 도구](packaging/README.md#python-코드-수정판-만들기)로 만들 수도 있습니다.

0.3.0의 Android 네이티브 빌드는 APK 생성 뒤 Gradle 캐시 저장 오류가 발생했습니다. 이후 Python 수정판은 검증된 네이티브 런타임을 재사용하며 배포 APK의 서명과 포함 파일을 검사합니다.

## 폴더 구조

| 경로 | 내용 |
|---|---|
| `main.py` | 시작 파일 |
| `yeobaek/app.py` | 화면과 편집, 메뉴, 동기화 일정 |
| `yeobaek/store.py` | SQLite 저장소와 수정 기록, 첨부 |
| `yeobaek/drive.py` | Google 로그인(데스크톱)과 Drive 동기화 |
| `yeobaek/notes.py` | 검색 문법, 가져오기, 템플릿 |
| `yeobaek/previews.py` | PDF·표 미리보기 |
| `yeobaek/exports.py` | ZIP 내보내기와 안전한 파일 저장 |
| `yeobaek/i18n.py` | 화면에 나오는 모든 문구의 한국어·영어 표 |
| `mobile_auth/` | Android·iOS의 Google 로그인과 PDF 미리보기용 Flet 확장 |
| `packaging/` | 설치 파일 빌드와 검사 도구, 검증 기록 |
| `tests/` | 회귀 검사 |
| `docs/images/` | 두 README의 화면 그림(`-ko`: 한국어 화면, `-en`: 영어 화면) |

## 시험과 검증 범위

0.5.0의 회귀 검사 94개는 Windows·macOS·Linux Python 3.12에서 각각 통과했습니다. Windows·Linux에 실제 설치된 코드로 첨부 ZIP의 상대 링크·원본 바이트·파일 저장과 PDF 이미지·Excel 셀도 확인했습니다. [검증 기록과 범위](packaging/VALIDATION-0.5.0.md)(영어)

- GitHub Actions의 `Tests`는 코드를 올릴 때마다 세 운영체제에서 회귀 검사를 돌립니다. `Installer smoke tests`는 릴리스를 게시할 때 Windows x64와 Ubuntu AMD64 설치 파일을 설치·실행·제거·재설치합니다.
- Mac과 Ubuntu 가상 머신 사이에서는 실제 Google Drive로 PDF·Excel을 양방향 전송해 원본 바이트, PDF 이미지와 Excel 셀을 확인했습니다. 이 확인은 0.3.0으로 했습니다. 이후 버전도 같은 프로토콜을 쓰고, 오류 복구는 모의 HTTP로 검사합니다.
- Android와 iPhone 실기기 간 Drive 동기화는 미검증입니다. 실물 휴대전화에서는 앱을 실행해 보지 않았습니다.
- 포장된 0.5.0 Mac 앱은 두 언어의 창을 눈으로 확인했고, 버튼을 직접 눌러 보지는 못했습니다.
- Linux ARM64 0.5.0은 포함 코드와 패키지 구조만 검사했습니다.

## 한계

- 0.5.0에는 Android 설치 파일이 없습니다. 0.4.0 파일은 화면이 한국어뿐이고, 동기화 형식은 같습니다.
- 누구나 쓸 수 있는 Google 로그인은 제공하지 않습니다. 동기화하려면 자신의 Google Cloud 프로젝트와 OAuth 클라이언트가 필요합니다.
- 데스크톱에서는 앱을 다시 켤 때마다 **Drive 연결**을 눌러야 합니다.
- 데이터베이스와 백업 파일은 암호화하지 않습니다.
- 첨부는 한 파일에 64 MiB까지입니다. Excel 미리보기는 압축을 푼 크기가 256 MiB를 넘는 파일을 열지 않습니다.
- 표 미리보기는 읽기 전용입니다. `.xlsx` 계열은 수식의 계산 결과 대신 수식을 보여 줍니다.
- 미리보기는 `![...](...)`로 넣은 이미지를 표시하지 않습니다. 이미지는 첨부로 붙이세요.
- 코드 서명과 Apple 공증이 없고 자동 업데이트도 없습니다.

## 문제 해결

| 증상 | 볼 것 |
|---|---|
| 수식이 `$...$` 글자 그대로 나온다 | 수식 앞뒤를 띄어 씁니다. 여러 줄 수식의 `$$`는 별도 줄에 둡니다 |
| PDF가 그림이 아니라 글자로 나온다 | 소스에서 실행한다면 `--extra desktop-preview`로 설치했는지 봅니다 |
| "이 기기에 파일이 아직 없습니다" | 첨부가 아직 내려오지 않았습니다. Drive에 연결하고 동기화합니다 |
| "이 기기에 이미 연결했던 Google 계정이 있습니다" | 처음 연결한 계정으로 다시 연결합니다. 다른 계정을 쓰려면 `YEOBAEK_DATA_DIR`로 데이터 폴더를 나눕니다 |
| 동기화 상태가 "다시 연결 필요" | 인증이 끝났습니다. **Drive 연결**을 다시 누릅니다 |
| Google 로그인에서 접근이 막힌다 | Google 프로젝트가 테스트 상태면 로그인할 계정을 테스트 사용자로 등록해야 합니다 |

그래도 안 되면 [이슈](https://github.com/jongsu-king/yeobaek/issues)에 운영체제, 앱 버전, 증상을 적어 주세요. 노트 내용, OAuth JSON, 데이터베이스 파일은 올리지 마세요.

## 변경 내역

- **0.5.0**: 영어 화면. 운영체제 언어를 따라 정하거나 **설정 및 백업 → 언어**에서 고릅니다. 노트, 백업, 동기화 형식은 그대로입니다.
- **0.4.0**: **노트 메뉴 → 첨부와 함께 ZIP 내보내기**. 압축을 풀면 `note.md`가 `attachments/`의 파일을 상대 경로로 참조합니다. PDF·이미지의 확대·축소·이동과 확대 초기화. 본문에서 찾기와 단축키. 데스크톱의 백업·파일 저장은 임시 파일을 완성한 뒤 교체하고, 첨부 원본을 읽을 때 무결성을 확인합니다. 손상된 로컬 첨부는 다음 동기화에서 복구합니다.
- **0.3.1**: 데스크톱 창을 닫을 때 대기 중인 편집 내용을 먼저 저장합니다. 첨부 전송 중 Google 인증이 만료되면 기존 모바일 로그인 갱신 처리를 거쳐 다시 동기화합니다. 행·열 범위를 잘못 기록한 Excel 파일과 CP949 한글 CSV·TSV, 긴 셀의 미리보기를 개선했습니다.
- **0.3.0**: 모든 확장자의 파일 첨부(한 파일 64 MiB까지)와 노트 안 미리보기, `is:file` 검색. 첨부는 Drive와 전체 백업에도 포함됩니다. LaTeX 수식.
- **0.2.0**: 회의록·실험 기록·일지 템플릿, 미완료 할 일과 미분류 보기, 노트북 이름 변경, 노트 복제, 여러 Markdown·텍스트 파일 가져오기, 수정 기록 복원, 검색 조건 조합.

## 구현 참고

[REA 6.8.0](https://github.com/morluto/rea)의 브라우저 조사 도구로 [Evernote 한국어 공개 사이트](https://evernote.com/ko-kr)를 읽었습니다. 공개 기능 안내의 노트북, 태그, 검색, 오프라인 편집과 동기화 흐름을 바탕으로 여백을 구현했습니다.

## 라이선스

[MIT](LICENSE). 설치 파일에 함께 들어 있는 Flet, Python, PDFium 같은 외부 구성 요소에는 각자의 라이선스가 적용됩니다.
