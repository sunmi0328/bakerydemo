# 업그레이드 문제 목록 — Wagtail 8.1 · Django 6 · Python 3.12

`notes/gap.md`에서 고른 문제를 정리했다. 코드를 읽고 줄 번호를 맞춰 봤지만 아무것도 실행하지 않았다. 그래서 "완료 상태"와 "확인 방법"은 앞으로 직접 확인할 기준이다.

- **1. 올리기를 막는 문제**: 설치, 기동, 마이그레이션이 실패한다.
- **2. keep.md 기능을 깨뜨릴 수 있는 문제**: 기동은 되지만 동작이 달라질 수 있다. keep.md의 걸리는 항목을 **요청(A)** 과 **코드에서 찾음(B)** 으로 나눠 적었다.
- **3. 뺀 줄**: gap.md에는 있지만 이 목록에서 뺀 줄과 그 이유다.

줄 번호를 "gap 1-3"처럼 쓰면 gap.md 표 1의 3번이라는 뜻이다. 경로 기준은 gap.md와 같다. `requirements/`, `Dockerfile`, `runtime.txt`, `bakerydemodb`는 저장소 루트에 있고, 나머지는 `bakerydemo/` 안에 있다.

시작하기 전에 할 일:
- `bakerydemodb`를 복사해 둔다. `migrate`는 복사본에서 해 본다.
- 올리기 **전에** 지금 상태를 저장해 둔다. 2-2, 2-4, 2-5번의 비교 기준이 된다.
  - 주요 화면의 HTML: 홈, 블로그 목록과 글 하나, 태그 목록, 빵 목록과 상세, 매장 목록과 상세, 문의, `/search/?q=bread`
  - `/api/v2/pages/?limit=100`와 상세 응답 몇 개
  - 페이지, 이미지, 문서의 개수와 URL 목록

명령은 PowerShell 기준이다. `curl`은 `curl.exe`로 실행한다.

---

## 1. 올리기를 막는 문제

### 1-1. 패키지 버전이 옛 판으로 고정돼 있음
- **문제**: 목표 버전의 Django와 Wagtail을 설치할 수 없다.
- **근거**: gap 1-1 · `requirements/base.txt:1` `Django>=4.0,<4.1`, `:3` `wagtail>=2.16,<2.17`
- **완료 상태**: 설치된 판이 Django 6.0.x, wagtail 8.1.x다.
- **확인 방법**: Python 3.12 가상환경에서 아래를 실행한다.
  ```
  pip install -r requirements/base.txt
  python -c "import django, wagtail; print(django.get_version(), wagtail.__version__)"
  ```

### 1-2. Python 버전이 3.12가 아님
- **문제**: Django 6은 Python 3.12 이상에서만 설치된다. 그래서 Docker 이미지와 배포 런타임 둘 다 설치에 실패한다.
- **근거**: gap 1-2 · `Dockerfile:1` `FROM python:3.9-slim`, `Dockerfile:33` `python3.9 -m venv`, `runtime.txt:1` `python-3.10.2`
- **완료 상태**: Docker 이미지와 `runtime.txt`가 모두 Python 3.12.x다.
- **확인 방법**:
  ```
  docker build -t bakerydemo-up .
  docker run --rm bakerydemo-up /venv/bin/python --version
  ```
  그리고 `runtime.txt`의 내용이 `python-3.12.x`인지 본다.

### 1-3. `wagtail.core` 임포트
- **문제**: Wagtail 5에서 `wagtail.core`가 삭제됐다. 그래서 임포트가 실패하고 서버가 뜨지 않는다.
- **근거**: gap 1-3 · `urls.py:9`, `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`
- **완료 상태**: 마이그레이션을 뺀 코드에 `wagtail.core`가 한 줄도 없고, `manage.py check`가 통과한다.
- **확인 방법**:
  ```
  git grep -n "wagtail\.core" -- "bakerydemo/*.py" ":!*/migrations/*"
  python manage.py check
  ```
  첫 명령은 0줄이 나와야 하고, 두 번째 명령은 `System check identified no issues`가 나와야 한다.

### 1-4. 마이그레이션 파일의 `wagtail.core` 임포트
- **문제**: 마이그레이션 파일이 `wagtail.core.blocks`와 `wagtail.core.fields`를 임포트한다. 그래서 `migrate` 자체가 실패한다.
- **근거**: gap 1-4 · `base/migrations/0001_initial.py:8-9`, `base/migrations/0002_auto_20170329_0055.py:6-7`, `blog/migrations/0001_initial.py:10-11`, `blog/migrations/0003_auto_20170329_0055.py:6-7`, `breads/migrations/0001_initial.py:8-9`, `breads/migrations/0003_auto_20170329_0055.py:6-7`, `locations/migrations/0001_initial.py:9-10`, `locations/migrations/0003_auto_20170329_0055.py:6-7`
- **완료 상태**: DB 복사본에서 `migrate`가 끝까지 성공하고, 모델과 마이그레이션 사이에 차이가 없다.
- **확인 방법**:
  ```
  git grep -n "wagtail\.core" -- "bakerydemo/*/migrations/*.py"
  python manage.py migrate
  python manage.py makemigrations --check --dry-run
  ```
  첫 명령은 0줄, 마지막 명령은 `No changes detected`가 나와야 한다.

### 1-5. `INSTALLED_APPS`의 `wagtail.core`
- **문제**: 앱을 찾지 못해 서버가 뜨지 않는다. 지금 이름은 `wagtail`이다.
- **근거**: gap 1-5 · `settings/base.py:60`
- **완료 상태**: `INSTALLED_APPS`에 `'wagtail'`이 있고 `'wagtail.core'`는 없다. `manage.py check`가 통과한다.
- **확인 방법**: `settings/base.py`의 `INSTALLED_APPS`를 보고, `python manage.py check`를 실행한다.

### 1-6. `edit_handlers`와 옛 패널 클래스
- **문제**: Wagtail 5에서 `wagtail.admin.edit_handlers`와 `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 삭제됐다. 모델 파일의 임포트가 실패한다. 지금은 `wagtail.admin.panels.FieldPanel`로 쓴다.
- **근거**: gap 1-6 · `base/models.py:8,14,19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13`. 그 밖에 사용처가 많다.
- **완료 상태**: 코드에 이 이름들이 한 줄도 없다. 관리자 화면에서 각 페이지 종류의 편집 화면이 열린다.
- **확인 방법**:
  ```
  git grep -nE "edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "bakerydemo/*.py"
  python manage.py check
  ```
  첫 명령은 0줄이 나와야 한다. 그다음 `/admin/`에서 홈, 블로그 글, 빵, 매장, 문의 페이지의 편집 화면을 하나씩 열어 본다.

### 1-7. `wagtail.contrib.modeladmin`
- **문제**: Wagtail 6에서 코어에서 빠졌다. `INSTALLED_APPS`와 `wagtail_hooks.py`에서 기동이 실패한다.
- **근거**: gap 1-7 · `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72`
- **완료 상태**: 코드에 `modeladmin`이 없다. 관리자 메뉴에 빵 관련 메뉴(`BreadModelAdminGroup` 자리)와 베이커리 관련 메뉴(`BakeryModelAdminGroup` 자리)가 그대로 있다. `SnippetViewSet`으로 바꾸거나 별도 패키지를 써서 살린다.
- **확인 방법**: `git grep -n modeladmin -- bakerydemo` 결과가 0줄인지 본다. `python manage.py check`를 실행하고, `/admin/` 왼쪽 메뉴를 확인한다.

### 1-8. 검색 화면의 `wagtail.search.models.Query`
- **문제**: `Query`가 `wagtail.contrib.search_promotions.models`로 옮겨졌다. 지금 코드로는 검색 화면을 열면 임포트 오류가 난다.
- **근거**: gap 1-8 · `search/views.py:6`(임포트), `:38`(`Query.get(search_query)`)
- **완료 상태**: `/search/?q=bread` 화면이 200으로 열리고 결과가 나온다.
- **확인 방법**: 서버를 띄우고 아래를 실행한다. 브라우저로 `http://localhost:8000/search/?q=bread`를 직접 열어 봐도 된다.
  ```
  curl.exe -s -o NUL -w "%{http_code}" "http://localhost:8000/search/?q=bread"
  ```

### 1-9. 픽스처의 `wagtailsearch.query` · `querydailyhits`
- **문제**: 모델이 옮겨져서 `load_initial_data`(`loaddata`)가 실패한다. 이 문제는 빈 DB로 새로 설치할 때만 막는다. 지금 있는 `bakerydemodb`를 올리는 경로와는 상관없다.
- **근거**: gap 1-9 · `base/fixtures/bakerydemo.json:1142,1149,1156`(`wagtailsearch.query`), `:1163,1172,1181`(`wagtailsearch.querydailyhits`). gap.md에는 1142만 적혀 있다.
- **완료 상태**: 빈 DB에서 `load_initial_data`가 오류 없이 끝나고, 홈 화면이 뜬다.
- **확인 방법**: `bakerydemodb`를 다른 이름으로 옮기거나 빈 DB를 가리키게 한 뒤 아래를 실행하고, `/`를 열어 본다.
  ```
  python manage.py migrate
  python manage.py load_initial_data
  ```

### 1-10. 픽스처의 `grouppagepermission.permission_type`
- **문제**: Wagtail 5.1부터 `permission_type` 필드가 `permission`(FK)으로 바뀌었다. 그래서 `loaddata`가 실패한다. 1-9와 마찬가지로 새로 설치할 때만 막는다.
- **근거**: gap 1-10 · `base/fixtures/bakerydemo.json`의 `permission_type` 6곳: `:1458,1469,1480,1491,1502,1513`. gap.md에는 첫 항목(1451-1458)만 적혀 있다.
- **완료 상태**: 1-9와 같다. 추가로 관리자 화면의 그룹 설정에서 Moderators와 Editors 그룹의 페이지 권한(add, edit, publish, lock)이 픽스처와 같게 들어가 있다.
- **확인 방법**: 1-9의 명령을 실행한다. 그다음 `/admin/groups/`에서 각 그룹을 열어 페이지 권한을 확인한다.

### 1-11. `wagtailfontawesome`
- **문제**: 오래된 Wagtail용 패키지다. 공개 화면의 `<head>`가 `{% fontawesome_css %}`를 쓰므로, 패키지가 깔리지 않거나 빠지면 **모든 공개 화면**이 템플릿 오류로 열리지 않는다.
- **근거**: gap 1-11 · `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31`
- **완료 상태**: `pip check`가 충돌 없이 끝나고, `/`가 200으로 열린다. 아이콘이 쓰이던 곳이 깨지지 않는다.
- **확인 방법**:
  ```
  pip check
  curl.exe -s -o NUL -w "%{http_code}" http://localhost:8000/
  ```
  그다음 브라우저로 홈을 열어 아이콘 자리를 본다.

### 1-12. `django-debug-toolbar <4` (설치해 봐야 확정)
- **문제**: `<4`로 고정돼 있어 3.x 계열만 깔린다. 3.x는 공식 지원이 Django 4.1까지라서 Django 6에서 막힐 가능성이 크다. 다만 설치 자체는 될 수도 있다. 이와 별개로, URL이 `DEBUG`와 관계없이 항상 등록돼 있다. 이건 올리기를 막는 문제가 아니라 따로 다룰 문제다.
- **근거**: gap 1-12 · `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24`
- **완료 상태**: Django 6을 지원한다고 밝힌 판이 깔려 있고, `DEBUG=True`로 띄운 화면 오른쪽에 툴바가 나온다.
- **확인 방법**: `pip show django-debug-toolbar`로 판을 보고, `pip check`를 실행한다. dev 설정으로 `python manage.py runserver`를 띄워 홈을 열어 본다.

### 1-13. Elasticsearch 5 백엔드 (운영 환경, 조건부)
- **문제**: `elasticsearch5` 백엔드는 삭제됐다. 운영 환경에서 `ELASTICSEARCH_ENDPOINT`를 설정했을 때만 기동이 실패한다.
- **근거**: gap 1-13 · `requirements/production.txt:2` `elasticsearch==5.5.3`, `settings/production.py:54` `'wagtail.search.backends.elasticsearch5'`
- **완료 상태**: `settings/production.py`의 백엔드가 Wagtail 8.1이 지원하는 Elasticsearch 또는 OpenSearch 백엔드이고, 클라이언트 패키지 판이 그에 맞는다.
- **확인 방법**: production 설정에 `ELASTICSEARCH_ENDPOINT`를 넣고 아래를 실행한 뒤 `/search/?q=bread`를 연다.
  ```
  python manage.py check
  python manage.py update_index
  ```

### 1-14. 오래된 배포용 패키지 (설치해 봐야 확정)
- **문제**: Python 3.12와 Django 6에서 설치나 동작이 실패할 수 있다. 다만 `psycopg2>=2.7,<3.0`과 `uwsgi>=2.0.17,<2.1`은 허용 범위 안에 3.12를 지원하는 판이 있어서, 고정 때문에 막히지는 않는다. 의심되는 것은 나머지 패키지다.
- **근거**: gap 1-14 · `requirements/production.txt:7`(whitenoise 5.0), `:8`(boto3 1.9.189), `:9`(google-cloud-storage 1.20.0), `:10`(django-storages 1.8), `:12`(botocore 1.12), `:14`(django-redis 5.2.0)
- **완료 상태**: Python 3.12 Docker 이미지에서 `production.txt`가 설치되고 `pip check`가 충돌 없이 끝난다. production 설정으로 서버가 뜬다.
- **확인 방법**: 1-2의 `docker build`가 성공하는지 본다. 그다음 아래를 실행한다.
  ```
  docker run --rm bakerydemo-up /venv/bin/pip check
  ```

---

## 2. keep.md 기능을 깨뜨릴 수 있는 문제

### 2-1. 운영 환경의 정적 파일과 미디어 파일 저장소
- **문제**: Django 5.1에서 `STATICFILES_STORAGE`와 `DEFAULT_FILE_STORAGE` 설정이 삭제됐다. 이 설정은 오류 없이 **무시된다**. 그래서 WhiteNoise 매니페스트와 S3/GCS 업로드가 조용히 꺼지고, 이미지와 문서가 서버 로컬 디스크로 간다. 운영 환경에서만 해당한다.
- **keep.md**: 요청 A8 / 코드에서 찾음 B8
- **근거**: gap 2-1 · `settings/production.py:92`(`STATICFILES_STORAGE`), `:101`(S3 `DEFAULT_FILE_STORAGE`), `:110`(GCS `DEFAULT_FILE_STORAGE`)
- **완료 상태**: 이 설정들이 `STORAGES`로 바뀌어 있다. production 설정에서 기본 저장소는 S3 또는 GCS이고, staticfiles 저장소는 WhiteNoise다. 운영 화면의 이미지 URL이 버킷 주소다.
- **확인 방법**: production 설정으로 아래를 실행한다. 그다음 운영 화면에서 이미지 주소를 열어 보고, `/documents/<id>/<파일명>`으로 문서를 내려받아 본다.
  ```
  python manage.py shell -c "from django.core.files.storage import default_storage, storages; print(type(default_storage)); print(type(storages['staticfiles']))"
  ```

### 2-2. StreamField 본문
- **문제**: 저장 방식이 텍스트에서 JSON으로 바뀌어서 새 마이그레이션이 필요하다. 변환이 잘못되면 홈, 블로그, 빵, 매장, 문의 페이지의 본문이 비거나 깨진다.
- **keep.md**: 요청 A2–A6, A8 / 코드에서 찾음 B2
- **근거**: gap 2-2 · `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, `base/blocks.py`
- **완료 상태**: 모델과 마이그레이션 사이에 차이가 없다. 올리기 전에 저장한 HTML과 올린 뒤 HTML의 본문 영역이 같다. 제목, 문단, 이미지, 인용, 임베드 블록이 모두 그대로 나온다.
- **확인 방법**: `python manage.py makemigrations --check --dry-run`을 실행한다. 그다음 저장해 둔 화면들을 다시 저장해서 diff한다. 브라우저로 StandardPage 하나를 열어 블록 다섯 종류를 눈으로 본다.

### 2-3. 검색 결과와 조회수 기록
- **문제**: `Query`가 `search_promotions`로 옮겨지면서 조회수 기록, 검색 프로모션, 기존 검색어 기록이 이어지는지 확인해야 한다. 검색 인덱스도 새 판에서 다시 만들어야 한다.
  - gap.md의 "DB 검색 백엔드가 바뀐다"는 이유는 맞지 않는다. 설정은 이미 `wagtail.search.backends.database`다(`settings/base.py:181`).
- **keep.md**: 요청 A5 / 코드에서 찾음 B6
- **근거**: gap 2-3 · `search/views.py:22-38`(모델 세 개를 검색), `:38-41`(`Query.get(...).add_hit()`)
- **완료 상태**: 같은 검색어(`bread`, `chocolate`)로 얻는 글, 빵, 매장 결과가 올리기 전과 같다. 관리자 화면에 기존 검색어 기록이 남아 있고, 검색할 때마다 조회수가 오른다.
- **확인 방법**: `python manage.py update_index`를 실행한다. `/search/?q=bread`와 `/search/?q=chocolate`의 결과 목록을 저장해 둔 것과 비교한다. 관리자 화면의 검색어 통계(search promotions / 검색어 보고서)에서 `chocolate` 기록을 찾고, 한 번 더 검색한 뒤 조회수가 오르는지 본다.

### 2-4. `/api/v2/pages/` 응답
- **문제**: 어느 모델에도 `api_fields`가 없어서 응답이 Wagtail 기본 `meta`에 그대로 의존한다. Wagtail 판이 바뀌면서 항목이 늘거나 바뀌면 "항목 이름과 값 그대로"가 깨진다.
- **keep.md**: 요청 A7
- **근거**: gap 2-5 · `api.py`, 모든 모델(`api_fields` 정의 없음)
- **완료 상태**: 올리기 전과 후의 응답 diff에서 키 이름과 값이 같다. 차이가 나면 그 하나하나를 받아들일지 정해서 기록한다.
- **확인 방법**: 올리기 전과 후에 같은 명령으로 저장해서 diff한다. `type=blog.BlogPage`, `fields=`, `child_of=`, `search=`도 같은 방식으로 비교한다.
  ```
  curl.exe -s "http://localhost:8000/api/v2/pages/?limit=100" -o api_pages.json
  curl.exe -s "http://localhost:8000/api/v2/pages/<id>/" -o api_page_<id>.json
  ```

### 2-5. 기존 DB 데이터
- **문제**: Wagtail 2.16에서 8.1까지 코어 마이그레이션(locale, revision, permission 구조 변경)을 모두 거쳐야 한다. 중간에 실패하거나 데이터가 빠지면 페이지, 이미지, 문서가 사라진다.
- **keep.md**: 요청 A8 / 코드에서 찾음 B9
- **근거**: gap 2-11 · `bakerydemodb`(저장소 루트, SQLite), `settings/base.py:116-121`(DB 설정)
- **완료 상태**: DB 복사본에서 `migrate`가 끝나고, 아래 숫자와 URL 목록이 올리기 전과 같다. 리다이렉트와 locale별 페이지도 그대로다.
- **확인 방법**: 올리기 전과 후에 `python manage.py shell`에서 같은 것을 출력해 비교한다. 화면에서는 페이지 몇 개의 URL을 직접 열고, 이미지가 나오는지 본다.
  ```python
  from wagtail.models import Page, Locale   # 올리기 전에는 wagtail.core.models
  from wagtail.images.models import Image
  from wagtail.documents.models import Document
  print(Page.objects.count(), Image.objects.count(), Document.objects.count())
  print(sorted(Page.objects.values_list('url_path', flat=True)))
  print(list(Locale.objects.values_list('language_code', flat=True)))
  ```

---

## 3. 뺀 줄

**업그레이드와 무관하거나 범위 밖이다.**
- **gap 2-4 매장 영업 상태**: `locations/models.py:186`의 `datetime.now()`는 Django 6이나 Python 3.12에서 동작이 바뀌지 않는다. 시간대를 고려하지 않는 문제는 지금도 있다(keep.md A4의 주의 문구가 다룸).
- **gap 2-7 태그 목록 순서**: `blog/models.py`의 `get_posts()`에 `order_by`가 없는 건 지금도 마찬가지다. Wagtail의 기본 정렬(트리 순서)은 바뀌지 않는다. keep.md A2의 "정할 것"에 이미 들어 있다.
- **gap 2-12 `USE_L10N`**: `settings/base.py:152`에서 이미 `True`다. Django 5의 "항상 켜짐"과 결과가 같다.
- **gap 2-13 `BASE_URL`**: 관리자 알림 메일에만 영향이 있다. keep.md는 관리자 화면을 범위에서 뺐다.

**근거가 추측이다.** 기능 자체는 1장과 2장의 확인 방법(화면 비교)으로 걸러진다.
- **gap 2-6 태그 링크, gap 2-8 메뉴**: 코드가 쓰는 `get_parent().url`, `@route`, `get_children().live().in_menu()`, `Site.find_for_request`는 지금도 있는 API다. 실제로 막히는 부분은 `wagtail.core` 임포트뿐이고, 1-3에 들어 있다. ☰ 단추는 저장소에 들어 있는 Bootstrap 3 정적 파일이라 업그레이드의 영향을 받지 않는다.
- **gap 2-9 문의 폼**: `clean_name`과 메일 API 변화가 이 코드에서 어떻게 깨지는지 근거가 없다. 폼 페이지의 임포트 문제는 1-3과 1-6에 들어 있다.
- **gap 2-10 이미지 표시**: `{% image … fill-… %}` 문법은 그대로다. rendition을 다시 만드는 일은 2-5의 확인(이미지가 나오는지)으로 충분하다.
