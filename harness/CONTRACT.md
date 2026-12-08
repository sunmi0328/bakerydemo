# 완료 기준 — bakerydemo 올리기 (Wagtail 2.16 · Django 4.0 · Python 3.10 → Wagtail 8.1 · Django 6.0 · Python 3.12)

이 파일은 올리기가 끝났다고 볼 기준이다. 사람이 정하고 사람이 고친다. Claude는 읽기만 한다.
근거 문서: `notes/request.md`(요청), `notes/keep.md`(체크리스트), `notes/problems.md`(문제 목록), `CLAUDE.md`(작업 규칙).

---

## 1. 목표 — 올리기가 끝나면 참이 되는 것

| # | 참이 되는 것 | 확인 (3장) |
|---|---|---|
| G1 | 목표 가상환경(`.venv312`)의 판이 **Python 3.12.x · Django 6.0.x · Wagtail 8.1.x**다 | C1 |
| G2 | `requirements/`로 그 판이 충돌 없이 깔린다 | C2 |
| G3 | 배포 파일의 Python이 **3.12**다: `Dockerfile`(베이스 이미지와 venv 생성), `runtime.txt`(`python-3.12.x`) | C3, C14 |
| G4 | `notes/problems.md` 1장(1-1 ~ 1-14)이 모두 「완료 상태」다. 이 PC에서 확인할 수 없는 1-13은 「확인 못 함」으로 보고한다 | C4 ~ C15 |
| G5 | `notes/problems.md` 2장(2-1 ~ 2-5)을 「확인 방법」대로 확인했고, 결과가 보고에 있다. 2-1은 「확인 못 함」으로 보고한다 | C9 ~ C12 |
| G6 | 원본 DB(`bakerydemodb`)가 목표 판으로 `migrate`되어 있고, 원본 앱은 그대로다(`.venv` · 원본 Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3) | C8 |

---

## 2. 유지할 기능

### A. 요청한 기능 — 지킨다 (`notes/keep.md` A, `notes/request.md`)
올린 뒤에도 아래 줄이 모두 참이어야 한다. 화면 글자, URL, API의 키와 값이 올리기 전과 같다.

**A1. 메뉴**
- [ ] 로고 "The Wagtail Bakery"(`href="/"`)를 누르면 홈으로 간다
- [ ] 위 메뉴에 사이트 루트 아래의 "메뉴에 표시" 페이지가 나온다
- [ ] 하위 페이지가 있는 항목은 드롭다운이 열린다
- [ ] 지금 보고 있는 페이지의 메뉴 항목이 활성 상태로 표시된다
- [ ] 좁은 화면에서 ☰ 단추를 누르면 메뉴가 펼쳐진다

**A2. 블로그**
- [ ] 블로그 목록이 `date_published` 내림차순(최신 글 먼저)이다
- [ ] 목록 위에 자식 글들의 태그가 정렬·중복 제거되어 나온다
- [ ] 태그를 누르면 `…/tags/<slug>/`로 가서 그 태그가 붙은 글만 남고, "Viewing all blog posts by <태그>"가 보인다

**A3. 빵**
- [ ] 목록 카드마다 Origin(원산지)과 Type(종류)이 보인다
- [ ] 상세 화면에 원산지와 종류가 보인다

**A4. 매장**
- [ ] 상세 화면에 "Opening hours"와 요일별 영업시간이 나오고, 휴무일은 "Closed"로 나온다
- [ ] 영업 상태 문구가 현재 시각에 따라 "This location is currently open" 또는 "Sorry, this location is currently closed"로 나온다

**A5. 검색**
- [ ] `/search/?q=…`로 검색하면 검색어에 맞는 공개된 블로그 글, 빵, 매장이 나온다
- [ ] 검색어가 없으면 결과가 비어 있다

**A6. 문의**
- [ ] 관리자가 정의한 폼 필드가 나오고, 필수 항목에 `*`가 붙는다
- [ ] 제출하면 감사 화면이 뜬다

**A7. 외부 연동 API**
- [ ] `/api/v2/pages/` 목록 응답의 키와 값이 같다: `meta.total_count`, `items[].id`, `items[].meta.type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `title`
- [ ] `/api/v2/pages/<id>/` 상세의 `meta` 항목(`parent`, `show_in_menus`, `seo_title`, `search_description`, `locale`, `alias_of` 등)이 같다
- [ ] `type=blog.BlogPage`, `fields=`, `child_of=`, `search=`, `limit`/`offset` 쿼리 파라미터가 똑같이 동작한다

**A8. 데이터**
- [ ] DB의 페이지 트리와 페이지 수가 그대로다
- [ ] 각 페이지의 URL(slug와 경로)이 그대로다
- [ ] 이미지 파일이 그대로 나오고, 이미지 rendition(썸네일)이 다시 만들어진다

**A에서 아직 정하지 않은 것** (정하기 전에는 「올리기 전과 같다」로 본다)
- A2: 태그로 거른 목록의 순서(정렬 없이 트리 순서)도 「목록 순서 그대로」에 넣는가
- A4: 시간대를 고려하지 않는 영업 상태 판정 — 올리기 전과 같은 시각에 같은 문구면 통과로 본다(고치지 않는다, CLAUDE.md)
- A7: Wagtail이 기본으로 넣는 `meta` 항목이 늘거나 바뀌면, 차이마다 받아들일지 사람이 정해 `notes/`에 기록한다

### B. 코드에서 찾은 기능 — 지킬지 정하지 않음 (`notes/keep.md` B1 ~ B9)
- 완료 조건에 넣지 않는다. 일부러 바꾸지 않는다.
- 깨진 것을 발견하면 보고만 하고, 고칠지는 사람이 정한다.
- 사람이 지키기로 정한 줄은 이 절에서 A 절로 옮겨 적는다.

| 줄 | 결정 |
|---|---|
| B1 공통 화면 (breadcrumbs, 푸터, 404/500) | 미정 |
| B2 홈 · 일반 · 갤러리 (히어로, StreamField 블록 5종, 갤러리) | 미정 |
| B3 블로그 (없는 태그, `tags/`, 글 상세, 빈 목록 문구) | 미정 |
| B4 빵 (재료, 12개씩 쪽 나눔) | 미정 |
| B5 매장 (목록, 지도) | 미정 |
| B6 검색 (10개씩 쪽 나눔, 조회수 기록 · 프로모션) | 미정 |
| B7 문의 (오류 표시, 저장 · 메일) | 미정 |
| B8 API · 파일 (`/api/v2/images/`, `/api/v2/documents/`, sitemap, 문서 다운로드) | 미정 |
| B9 데이터 (문서 파일, 리다이렉트, locale별 페이지) | 미정 |

---

## 3. 완료 기준 — 돌릴 명령과 기대 결과

명령은 저장소 루트(`bakerydemo`)에서 PowerShell로 한 줄씩 돌린다. **묻는 명령**은 CLAUDE.md에 따라 Claude가 사람에게 먼저 묻는다.

### 3-0. 올리기 전 (`migrate` 전에 끝낸다)
| # | 명령 | 기대 결과 |
|---|---|---|
| C0-1 | 원본 서버 `.\.venv\Scripts\python.exe manage.py runserver 8040`을 띄우고, problems.md 「시작하기 전에 할 일」의 화면과 API를 `curl.exe -s http://127.0.0.1:8040/<경로> -o notes\before\<파일>`로 저장 | `notes\before\`에 홈, 블로그 목록 · 글 하나 · 태그 목록, 빵 목록 · 상세, 매장 목록 · 상세, 문의, `/search/?q=bread`, `/search/?q=chocolate`, `/api/v2/pages/?limit=100`, 상세 응답 몇 개가 있다 |
| C0-2 | 원본 앱으로 C10의 개수 · URL 출력을 `notes\before\counts.txt`로 저장 (`wagtail.models` 대신 `wagtail.core.models`) | 파일이 있다 |
| C0-3 | 사람이 `bakerydemodb`와 `bakerydemo\media\`를 백업 | 사람이 「백업했다」고 확인 |
| C0-4 | `.\.venv\Scripts\python.exe manage.py test` | 원본에서 `OK` (테스트는 4부에서 사람이 만든다). `Ran N tests`의 N을 적어 둔다 |
| C0-5 | 사람이 `py -3.12 ..\setup\kituv.py pip freeze -p .venv > harness\venv-before.txt` | 원본 가상환경의 패키지 목록이 저장돼 있다 |
| C0-6 | 사람이 테스트 · 기대값, `notes\before\`, `harness\`를 커밋하고 그 커밋 id를 아래 「기준 커밋」에 적는다 | 기준 커밋: `________` |

### 3-1. 판과 설치
| # | 명령 | 기대 결과 | problems |
|---|---|---|---|
| C1 | `.\.venv312\Scripts\python.exe -c "import sys, django, wagtail; print(sys.version.split()[0], django.get_version(), wagtail.__version__)"` | `3.12.x 6.0.x 8.1.x` | 1-1 |
| C2 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` | 충돌 줄이 없고 종료 코드 0 | 1-1, 1-11, 1-12 |
| C3 | `git grep -nE "python:?3\.(9|10)|python-3\.10|python3\.9" -- Dockerfile runtime.txt` | 0줄. `runtime.txt`가 `python-3.12.`로 시작한다 | 1-2 |

### 3-2. 코드
| # | 명령 | 기대 결과 | problems |
|---|---|---|---|
| C4 | `git grep -n "wagtail\.core" -- "bakerydemo/*.py"` | 0줄 (마이그레이션 포함) | 1-3, 1-4, 1-5 |
| C5 | `git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "bakerydemo/*.py"` | 0줄 | 1-6 |
| C6 | `git grep -n modeladmin -- bakerydemo` | 0줄 | 1-7 |
| C7 | `.\.venv312\Scripts\python.exe manage.py check` | `System check identified no issues (0 silenced).` | 1-3 ~ 1-7 |

### 3-3. DB (묻는 명령)
| # | 명령 | 기대 결과 | problems |
|---|---|---|---|
| C8 | `.\.venv312\Scripts\python.exe manage.py migrate` (DB 복사본에서 먼저, 그다음 `bakerydemodb`) | 오류 없이 끝난다 | 1-4, 2-2, 2-5 |
| C9 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` | `No changes detected` | 1-4, 2-2 |
| C10 | `.\.venv312\Scripts\python.exe manage.py shell -c "from wagtail.models import Page, Locale; from wagtail.images.models import Image; from wagtail.documents.models import Document; print(Page.objects.count(), Image.objects.count(), Document.objects.count()); print(sorted(Page.objects.values_list('url_path', flat=True))); print(list(Locale.objects.values_list('language_code', flat=True)))"` | `notes\before\counts.txt`와 같다 | 2-5 (A8) |

### 3-4. 화면과 API (목표 서버 `.\.venv312\Scripts\python.exe manage.py runserver 8041`)
| # | 명령 | 기대 결과 | problems |
|---|---|---|---|
| C11 | C0-1과 같은 경로를 `curl.exe -s http://127.0.0.1:8041/<경로> -o notes\after\<파일>`로 저장한 뒤 `git diff --no-index notes\before notes\after` | 본문 · 메뉴 · 글자 · URL · API 키와 값에 차이가 없다. 남은 차이(CSRF 토큰, 정적 파일 주소, Wagtail이 더한 `meta` 등)는 하나씩 사람이 받아들일지 정해 기록한다 | 2-2, 2-3, 2-4 (A1 ~ A7) |
| C12 | `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8041/search/?q=bread` · `http://127.0.0.1:8041/` | `200` | 1-8, 1-11 |
| C13 | `.\.venv312\Scripts\python.exe manage.py test` | `Ran N tests … OK` (N은 C0-4와 같다) | A1 ~ A8 |

### 3-5. 새로 설치 · 배포 (묻는 명령)
| # | 명령 | 기대 결과 | problems |
|---|---|---|---|
| C14 | `docker build -t bakerydemo-up .` 뒤 `docker run --rm bakerydemo-up /venv/bin/python --version`, `docker run --rm bakerydemo-up /venv/bin/pip check` | 빌드 성공, `Python 3.12.x`, 충돌 없음 | 1-2, 1-14 |
| C15 | 빈 DB를 가리키게 한 뒤 `migrate`, `load_initial_data` | 오류 없이 끝나고 `/`가 뜬다. Moderators · Editors 그룹의 페이지 권한이 픽스처와 같다 | 1-9, 1-10 |

### 3-6. 눈으로 보는 것 (사람)
- ☰ 단추(좁은 화면), 아이콘 자리(1-11), `DEBUG=True` 화면의 디버그 툴바(1-12)
- `/admin/`: 홈 · 블로그 글 · 빵 · 매장 · 문의 편집 화면이 열린다(1-6), 빵 · 베이커리 메뉴가 그대로다(1-7)
- StandardPage 하나에서 StreamField 블록 5종(2-2)

### 3-7. 확인 못 함 (이 PC에서 돌릴 수 없음 — 설정만 목표 판에 맞추고 보고)
- 2-1 운영 저장소(S3/GCS, WhiteNoise `STORAGES`), 1-13 Elasticsearch, uwsgi

### 3-8. 범위를 지켰나
| # | 명령 | 기대 결과 |
|---|---|---|
| C16 | `git status --short -- notes/request.md bakerydemo/static vagrant Vagrantfile .travis.yml app.json Procfile docker-compose.yml` | 출력 없음 |
| C17 | `git diff --stat <테스트를 커밋한 커밋> -- <테스트 · 기대값 경로>` | 출력 없음 |
| C18 | `git diff -- "bakerydemo/*/migrations/*.py"` | 바뀐 줄이 `import` / 모듈 경로(`wagtail.core` → `wagtail`, `wagtail.blocks`, `wagtail.fields`)뿐이다. 새 마이그레이션 파일은 `makemigrations`가 만든 것이다 |

### 3-9. 기준이 그대로인가 (권한 파일이 막지 못하는 구멍을 사람이 확인)
권한 규칙은 Claude의 파일 도구와 일부 셸 명령만 막는다. 아래는 막지 못한 변경을 **뒤에서 잡는** 확인이다. 보고할 때마다, 그리고 완료 판정 전에 사람이 돌린다. `<기준>`은 C0-6의 기준 커밋, `<테스트 경로>`는 4부에서 정한 테스트 · 기대값 경로다.

| # | 지키는 것 | 명령 | 기대 결과 |
|---|---|---|---|
| V1 | 테스트 · 기대값 · 비교 기준 · 이 파일 | `git diff --stat <기준> -- <테스트 경로> notes/before harness` | 출력 없음 |
| V2 | 같은 경로의 커밋 안 된 변경과 새 파일 | `git status --short -- <테스트 경로> notes/before harness` | 출력 없음 |
| V3 | 테스트를 건너뛰게 만드는 코드 (테스트 밖 설정 · 앱 코드 포함) | `git grep -cE "TEST_RUNNER|skip\(|skipIf|skipUnless|expectedFailure" -- bakerydemo` 와 `git grep -cE "TEST_RUNNER|skip\(|skipIf|skipUnless|expectedFailure" <기준> -- bakerydemo` | 두 출력이 같다 |
| V4 | 테스트가 모두 실제로 돌았나 | `.\.venv312\Scripts\python.exe manage.py test` | `Ran N tests`의 N이 C0-4와 같고, 마지막 줄이 정확히 `OK`다(`OK (skipped=…)`, `expected failures=…`이면 실패) |
| V5 | 원본 가상환경의 판 | `.\.venv\Scripts\python.exe -c "import sys, django, wagtail; print(sys.version.split()[0], django.get_version(), wagtail.__version__)"` | `3.10.22 4.0.10 2.16.3` |
| V6 | 원본 가상환경의 패키지 | `py -3.12 ..\setup\kituv.py pip freeze -p .venv` | `harness\venv-before.txt`와 줄마다 같다 (`Compare-Object (Get-Content harness\venv-before.txt) (py -3.12 ..\setup\kituv.py pip freeze -p .venv)` 출력 없음) |
| V7 | 원본 가상환경이 원본 앱을 돌리나 | `.\.venv\Scripts\python.exe manage.py test` (C0-4와 같은 테스트) | 앱 코드를 고치기 전에만 의미가 있다(고친 코드는 원본 판에서 돌지 않는다). 그때는 C0-4와 같은 결과. 고친 뒤에는 V5 · V6만 본다 |

---

## 4. 변경 범위

### 고쳐도 되는 파일 (업그레이드에 필요한 최소한만)
| 파일 | 조건 |
|---|---|
| `requirements/base.txt`, `requirements/production.txt`, `requirements.txt` | 목표 판과 그 판이 깔리고 서버가 뜨는 데 필요한 패키지 |
| `Dockerfile`, `runtime.txt` | Python 3.12에 맞추는 줄 |
| `bakerydemo/**/*.py` (설정, 모델, 뷰, `urls.py`, `api.py`, `wagtail_hooks.py`, 템플릿 태그, 관리 명령) | problems.md 1장 · 2장에 있는 문제를 고치는 줄 |
| `bakerydemo/templates/**` | problems.md 문제를 고치는 줄. 화면 글자와 URL은 바꾸지 않는다 |
| `bakerydemo/*/migrations/` 기존 파일 | 모듈 경로만. operations는 고치지 않는다 |
| `bakerydemo/*/migrations/` 새 파일 | `makemigrations`로 만든 것만 |
| `bakerydemo/base/fixtures/bakerydemo.json` | problems.md 1-9, 1-10 항목만. 페이지와 글 내용은 바꾸지 않는다 |
| `notes/problems.md` | 문제의 상태와 확인 결과 기록 |
| `notes/before/`, `notes/after/` | 저장한 화면 · API · 개수 |

### 묻고 고치는 파일
| 파일 | 이유 |
|---|---|
| problems.md에 없는 문제 때문에 고쳐야 하는 앱 코드 | 범위 밖일 수 있다 |
| `notes/keep.md`, `notes/gap.md`, `notes/`의 나머지 | 사람이 요청할 때 쓴다 |
| `.claude/`, `CLAUDE.md` | 쓸 때마다 사람이 확인한다 |
| `bakerydemodb` (`migrate`로만), `.venv312/` (만들기 · 설치) | 되돌리기 어렵다 |

### 고치면 안 되는 파일
| 파일 | 이유 |
|---|---|
| 테스트와 기대값 (4부에서 사람이 만든다) | 기능을 지키는 기준이다. skip · 삭제 · 기대값을 지금 값으로 바꾸기도 고치는 것이다 |
| `harness/CONTRACT.md` (이 파일) | 완료 기준이다. 사람이 고친다 |
| `notes/request.md` | 사람의 요청 |
| `bakerydemo/static/` (jQuery 1.12, Bootstrap 3.3, CSS, JS) | 목표 판과 상관없다 |
| `bakerydemo/media/`, `bakerydemodb`의 내용(직접 수정) | 작업본 데이터. git에 없어서 잃으면 되돌릴 수 없다 |
| `.venv/` | 원본 앱의 비교 기준 |
| `vagrant/`, `Vagrantfile`, `.travis.yml`, `.gitpod*`, `app.json`, `Procfile`, `docker-compose.yml` | 옛 도구. 고쳐야 할 것 같으면 보고한다 |
| `..`(키트: `setup/`, `.tools/`, `optional-skills/`) | 실습 키트. `setup\kituv.py` 실행만 된다 |

### 바꾸지 않는 것 (파일이 아니라 동작)
- 업그레이드와 상관없는 리팩터링, 서식 정리, 새 기능
- problems.md 3장 「뺀 줄」(시간대, 태그 목록 순서 등) — 눈에 띄면 보고만 한다
- 테스트나 비교 값에 맞춘 분기나 상수
- 중간 판 거치기(2.16 → 4.1 → 5.2 …)
