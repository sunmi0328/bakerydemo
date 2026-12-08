# bakerydemo 현대화 — Wagtail 2.16 · Django 4.0 · Python 3.10 → Wagtail 8.1 · Django 6 · Python 3.12

2022년에 멈춘 Wagtail 사이트를 목표 판으로 올린다. 유저가 쓰는 기능은 그대로 둔다.

| 문서 | 내용 | 쓰는 법 |
|---|---|---|
| `notes/request.md` | 사람의 요청: 목표 판과 유지할 기능 8개 | 범위의 기준. 고치지 않는다 |
| `notes/keep.md` | 유지할 기능 체크리스트. A = 요청한 기능, B = 코드에서 찾은 기능(지킬지 아직 안 정함) | 올린 뒤 확인할 항목 |
| `notes/problems.md` | 문제마다 근거, 완료 상태, 확인 방법 | 일의 목록. 「완료 상태」가 끝났다고 볼 기준이다 |
| `notes/gap.md` | 처음 만든 차이 분석 | 참고만 한다. 줄 번호 일부와 「권장 경로」는 `problems.md`와 아래 공통 규칙이 앞선다 |

## 목표

**올리는 것**
- Python 3.12.x, Django 6.0.x, Wagtail 8.1.x. 이 판이 깔리고 서버가 뜨게 하는 데 필요한 패키지도 함께 올린다(`requirements/`).
- 배포 파일의 Python 판도 같이 맞춘다: `Dockerfile`, `runtime.txt`.
- `notes/problems.md` 1장(막는 문제)을 모두 「완료 상태」로 만든다. 2장(깨질 수 있는 문제)은 「확인 방법」대로 확인하고 결과를 보고한다.

**그대로 두는 것**
- `notes/keep.md`의 **A. 유지할 기능** 8개: 메뉴, 블로그, 빵, 매장, 검색, 문의, `/api/v2/pages/` 응답, DB의 페이지와 이미지. 화면 글자, URL, API의 키와 값이 올리기 전과 같아야 한다.
- `notes/keep.md`의 **B. 코드에서 찾은 기능**: 지킬지 사람이 아직 정하지 않았다. 일부러 바꾸지 않는다. 깨지면 보고하고, 고칠지는 사람에게 묻는다.
- 프런트엔드: jQuery 1.12, Bootstrap 3.3, CSS, JS(`bakerydemo/static/`). 목표 판과 상관없으므로 올리지 않는다.
- 데이터: `bakerydemodb`의 페이지, 이미지, 문서, URL. `bakerydemo/media/`의 파일.
- 관리자 화면은 keep.md 범위 밖이다. 다만 기동이 막히는 문제(problems.md 1-6, 1-7)는 고친다.

**하지 않는 것**
- 업그레이드와 상관없는 리팩터링, 서식 정리, 새 기능
- 시간대처럼 지금도 있는 문제 고치기(problems.md 3장의 「뺀 줄」). 눈에 띄면 보고만 한다.

## 실행 명령

가상환경을 활성화하지 않고, 가상환경의 Python을 직접 부른다. 명령은 이 `bakerydemo` 폴더에서 PowerShell로 실행한다. Git Bash에서는 `\`를 `/`로 바꾼다.

| 무엇 | 경로 | 판 |
|---|---|---|
| 원본 앱 Python | `.\.venv\Scripts\python.exe` | Python 3.10.22, Django 4.0.10, Wagtail 2.16.3. 셋업이 만든 비교 기준이다. **바꾸지 않는다** |
| 목표 앱 Python | `.\.venv312\Scripts\python.exe` | Python 3.12, Django 6, Wagtail 8.1. 아직 없다. 아래 명령으로 만든다 |
| 키트 Python 3.12 | `..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe` | 목표 가상환경을 만들 때만 쓴다 |

목표 가상환경은 키트 uv로 만든다. 그래야 캐시가 키트 안에 들어간다. **실행 전에 사람에게 묻는다.**
```
py -3.12 ..\setup\kituv.py venv .venv312 --python ..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe
py -3.12 ..\setup\kituv.py pip install -p .venv312 -r requirements\base.txt
py -3.12 ..\setup\kituv.py pip check -p .venv312
```

**서버** (두 서버 모두 `127.0.0.1`에만 띄운다)
- 원본: `.\.venv\Scripts\python.exe manage.py runserver 8040` → http://127.0.0.1:8040/
- 목표: `.\.venv312\Scripts\python.exe manage.py runserver 8041` → http://127.0.0.1:8041/
- 두 서버는 같은 DB(`bakerydemodb`, 경로가 `settings/base.py`에 고정)를 쓴다. 목표 앱으로 `migrate`를 하고 나면 원본 서버는 그 DB로 뜨지 않는다. 그래서 원본 화면과 API는 `migrate` **전에** 저장해 둔다(「공통 규칙」).

**묻지 않고 실행해도 되는 명령**
| 하는 일 | 명령 |
|---|---|
| Django 점검 | `.\.venv312\Scripts\python.exe manage.py check` |
| 테스트 | `.\.venv312\Scripts\python.exe manage.py test` |
| 같은 테스트를 원본에서 | `.\.venv\Scripts\python.exe manage.py test` |
| 마이그레이션 차이 | `.\.venv312\Scripts\python.exe manage.py makemigrations --check --dry-run` |
| 패키지 충돌 | `py -3.12 ..\setup\kituv.py pip check -p .venv312` |
| 화면과 API 응답 저장 | `curl.exe -s http://127.0.0.1:8041/<경로> -o <파일>` |
| git 조회 | `git status`, `git diff`, `git log`, `git show` |

- 테스트는 별도 테스트 DB를 쓴다. 그래서 `bakerydemodb`를 바꾸지 않는다. 테스트는 아직 없고, 교안 4부에서 사람이 만든다.
- 명령은 한 줄에 하나씩 실행한다. `;`나 `&&`로 잇지 않고, 앞에 `cd`를 붙이지 않는다.
- **먼저 묻는 명령**: `pip install`, `uv`로 가상환경 만들기, `migrate`, `load_initial_data`, `update_index`, `docker build`. DB나 파일을 지우거나 덮는 명령도 먼저 묻는다.

## 폴더 규칙

| 폴더·파일 | 역할 | Claude가 해도 되는 일 |
|---|---|---|
| `notes/request.md` | 사람의 요청 | 읽기만 한다 |
| `notes/`의 나머지 | 메모: keep, gap, problems, 보고 | 사람이 요청할 때 쓴다. 문제 상태를 바꾸면 `problems.md`에 적어도 된다 |
| `bakerydemo/` 앱 코드 (`*.py`, `templates/`) | 앱 | `problems.md`에 있는 문제를 고치는 데 필요한 곳만 고친다. 목록에 없는 곳을 고쳐야 하면 먼저 묻는다 |
| `bakerydemo/*/migrations/`의 기존 파일 | 마이그레이션 | 모듈 경로(`wagtail.core` → `wagtail`, `wagtail.blocks`, `wagtail.fields`)만 바꾼다. 연산(operations)은 고치지 않는다. 새 마이그레이션은 `makemigrations`로만 만든다 |
| `bakerydemo/base/fixtures/` | 새로 설치할 때 쓰는 예제 데이터 | problems.md 1-9, 1-10에 해당하는 항목만 바꾼다. 페이지와 글 내용은 바꾸지 않는다 |
| `bakerydemo/static/` | jQuery, Bootstrap, CSS, JS | 고치지 않는다 |
| `bakerydemo/media/`, `bakerydemodb` | 작업본 데이터(git이 무시함) | 직접 고치지 않는다. 바꾸는 건 사람이 허락한 `migrate`뿐이다 |
| 테스트와 기대값 (4부에서 사람이 만든다) | 기능을 지키는 기준 | 고치지 않는다. 실행만 한다 |
| `requirements/`, `requirements.txt`, `Dockerfile`, `runtime.txt` | 의존성, 배포 | 목표 판에 맞추는 범위에서 고친다 |
| `.venv/` | 원본 앱 가상환경 | 건드리지 않는다 |
| `.venv312/` | 목표 앱 가상환경 | 만들기와 설치는 먼저 묻는다 |
| `.claude/`, `CLAUDE.md` | 권한, 스킬, 이 규칙 | 쓸 때마다 사람이 확인한다 |
| `vagrant/`, `Vagrantfile`, `.travis.yml`, `.gitpod*`, `app.json`, `Procfile`, `docker-compose.yml` | 옛 개발·배포 도구 | 고치지 않는다. 고쳐야 할 것 같으면 보고한다 |
| `..` (키트 폴더: `setup/`, `.tools/`, `optional-skills/`) | 실습 키트 | 고치지 않는다. `setup\kituv.py`를 실행하는 것만 된다 |

## 공통 규칙

- **목표 판으로 한 번에 간다.** 2.16 → 4.1 → 5.2처럼 중간 판을 거치지 않는다. 이 규칙은 `notes/gap.md`의 「권장 경로」보다 앞선다. 한 번에 가서 막히면(예: `migrate`가 옛 데이터 때문에 실패) 중간 판으로 돌아가지 말고, 막힌 곳과 출력을 그대로 보고하고 묻는다.
- **테스트와 기대값은 고치지 않는다.** 테스트가 실패하면 앱 코드를 고친다. 테스트나 기대값이 틀렸다고 보이면 고치지 말고 근거를 들어 보고한다. 테스트를 건너뛰거나(`skip`), 지우거나, 기대값을 지금 화면 값으로 바꾸는 것도 고치는 것이다.
- 테스트가 원본(`.venv`)에서 실패하면 테스트도 앱 코드도 고치지 말고 사람에게 묻는다.
- **커밋은 사람이 한다.** 요청받지 않으면 `git commit`, `git tag`, `git push`, `git stash`, `git reset`, `git checkout -- <파일>`을 하지 않는다.
- `migrate` 전에 할 일. 하나라도 빠지면 `migrate`를 하지 않는다.
  1. 원본 서버(8040)에서 keep.md 확인용 화면 HTML과 `/api/v2/` 응답을 `notes/before/`에 저장한다. 목록은 `problems.md`의 「시작하기 전에 할 일」에 있다.
  2. 페이지, 이미지, 문서의 개수와 URL 목록을 저장한다.
  3. `bakerydemodb`와 `bakerydemo/media/`를 사람이 백업해 두었는지 확인한다. 둘 다 git에 없어서 잃으면 되돌릴 수 없다.
- 고칠 때는 업그레이드에 필요한 최소한만 바꾼다. 테스트나 비교에 쓰는 특정 값에 맞춘 분기나 상수를 넣지 않는다.
- 운영 전용 기능(S3/GCS 저장소, Elasticsearch, uwsgi)은 이 PC에서 확인할 수 없다. 설정은 목표 판에 맞추되, 결과는 「확인 못 함」으로 보고한다.
- 라이브러리가 어떻게 바뀌었는지는 기억으로 단정하지 않는다. 설치된 패키지의 코드, 실행 결과, 릴리스 노트로 확인한다. 확인하지 못한 것은 「추측」이라고 쓴다.
- 답과 보고는 한국어로 쓴다.

## 보고 틀

일을 마치거나 멈출 때 이 순서로 보고한다.

1. **결론**: 한두 줄. 무엇이 됐고 무엇이 남았는지.
2. **근거**: 표 하나. `problems.md 번호 | 결과(완료 / 남음 / 확인 못 함) | 근거`. 근거는 `파일:줄`이나 명령 출력의 요약 줄(예: `System check identified no issues`, `Ran 12 tests … OK`)을 그대로 붙인다. 출력에 없는 숫자는 쓰지 않는다. keep.md 항목을 말할 때는 A(요청)와 B(코드에서 찾음)를 섞지 않는다.
3. **내가 판단할 것**: 사람이 정하거나 직접 확인할 것 1~3줄. 예: B 항목을 지킬지, 받아들일지 정해야 할 차이, 화면에서 눈으로 볼 곳. 마음에 들지 않을 때 다시 요청하는 말 한 줄도 붙인다.
