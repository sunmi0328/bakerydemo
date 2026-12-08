# 업그레이드 갭 — Wagtail 8.1 · Django 6 · Python 3.12

코드와 설정, 픽스처를 읽고 정리했다. 아직 아무것도 실행하지 않았으므로, "왜 문제인가"는 각 라이브러리의 릴리스 노트에 기댄 판단이다. 특히 오래된 배포용 패키지 몇 개는 3.12에서 실제로 설치해 봐야 확정된다.
표 1은 아예 설치나 기동이 안 되게 막는 것이고, 표 2는 기동은 되지만 기능이 달라질 수 있는 곳이다. 표 2의 오른쪽 열은 `notes/keep.md`의 항목 번호다.
경로 기준: `requirements/`, `Dockerfile`, `runtime.txt`, `bakerydemodb`는 저장소 루트이고, 나머지는 `bakerydemo/` 패키지 안이다.

## 1. 올리기를 막는 것 (설치·기동·마이그레이션 실패)

| # | 막는 것 | 근거 (파일:줄) | 왜 문제인가 |
|---|---|---|---|
| 1 | 버전이 고정돼 있음 | `requirements/base.txt:1`(Django <4.1), `:3`(wagtail <2.17) | 목표 버전을 설치할 수 없음 |
| 2 | Python 버전 | `Dockerfile:1`, `:33`(python 3.9), `runtime.txt`(3.10.2) | 3.12가 아님. Wagtail 8.1과 Django 6은 3.12 이상을 요구 |
| 3 | `wagtail.core` 모듈 | `urls.py:9`, `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8` | Wagtail 5에서 삭제됨(→ `wagtail`, `wagtail.blocks`, `wagtail.fields`, `wagtail.models`). 임포트가 실패해 기동 불가 |
| 4 | 마이그레이션이 `wagtail.core`를 임포트 | `base/migrations/0001_initial.py:8-9`, `0002_…:6-7`, `blog/migrations/0001…:10-11`, `0003…:6-7`, `breads/migrations/0001…:8-9`, `0003…:6-7`, `locations/migrations/0001…:9-10`, `0003…:6-7` | `migrate` 자체가 실패함 |
| 5 | `INSTALLED_APPS`의 `wagtail.core` | `settings/base.py:60` | 앱을 찾지 못해 기동 불가(→ `wagtail`) |
| 6 | `wagtail.admin.edit_handlers`와 `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel` | `base/models.py:8,14,19`, `blog/models.py:13,16,18`, `breads/models.py:7-8,14`, `locations/models.py:10,13` 외 사용처 다수 | Wagtail 5에서 삭제됨(→ `wagtail.admin.panels.FieldPanel`) |
| 7 | `wagtail.contrib.modeladmin` | `settings/base.py:57`, `base/wagtail_hooks.py:1-2,71-72` | Wagtail 6에서 코어에서 빠짐. 별도 패키지로 가거나 `SnippetViewSet`으로 바꿔야 함 |
| 8 | `wagtail.search.models.Query` | `search/views.py:6`, `:38` | `wagtail.contrib.search_promotions.models`로 옮겨짐. 지금은 검색 화면 진입 시 임포트 오류 |
| 9 | 픽스처의 `wagtailsearch.query` / `querydailyhits` | `base/fixtures/bakerydemo.json:1142`(첫 항목) | 모델이 옮겨져서 `load_initial_data`(`loaddata`)가 실패함 |
| 10 | 픽스처의 `grouppagepermission.permission_type` | `base/fixtures/bakerydemo.json:1451-1458` | Wagtail 5.1+에서 `permission`(FK)으로 바뀜. `loaddata`가 실패할 수 있음 |
| 11 | `wagtailfontawesome` | `requirements/base.txt:4`, `settings/base.py:65`, `templates/includes/head.html:30-31` | 오래된 Wagtail용 패키지. 공개 화면 `<head>`에서 `{% fontawesome_css %}`를 쓰므로 패키지가 빠지면 **모든 화면**이 템플릿 오류로 죽음 |
| 12 | `django-debug-toolbar <4` | `requirements/base.txt:5`, `settings/base.py:66,78`, `urls.py:5,24` | Django 6을 지원하지 않음. URL도 `DEBUG`와 관계없이 항상 등록돼 있음 |
| 13 | Elasticsearch 5 | `requirements/production.txt:2`, `settings/production.py:54` | `elasticsearch5` 백엔드는 삭제됨. 운영에서 `ELASTICSEARCH_ENDPOINT`를 설정하면 기동 실패 |
| 14 | 오래된 배포용 패키지 | `requirements/production.txt:5-10,12,14`(uwsgi, psycopg2, whitenoise 5.0, boto3 1.9, google-cloud-storage 1.20, django-storages 1.8, botocore 1.12, django-redis 5.2) | Python 3.12와 Django 6을 지원하지 않거나 설치가 실패할 가능성이 큼. 실제 설치로 확인 필요 |

## 2. 올리면 깨질 수 있는 기능 (기동은 되지만 동작이 달라짐)

| # | 깨질 수 있는 기능 | 근거 (파일:줄) | 무엇이 바뀌나 | keep.md |
|---|---|---|---|---|
| 1 | 운영 환경의 정적·미디어 파일 | `settings/production.py:92`(`STATICFILES_STORAGE`), `:101`, `:110`(`DEFAULT_FILE_STORAGE`) | Django 5.1에서 두 설정이 삭제되고 `STORAGES`로 바뀜. 오류 없이 **무시돼서** WhiteNoise 매니페스트와 S3/GCS 업로드가 조용히 꺼짐 | A8, B8 |
| 2 | StreamField 본문 전체 | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`, `base/blocks.py` | 저장 방식이 텍스트에서 JSON으로 바뀜(새 마이그레이션 필요). 변환이 잘못되면 홈, 블로그, 빵, 매장, 문의 본문이 비거나 깨짐 | A2–A6, A8, B2 |
| 3 | 검색 결과와 조회수 기록 | `search/views.py:22-38` | DB 검색 백엔드가 바뀌어 일치나 순서가 달라질 수 있음. `Query`를 옮기고 나서 조회수 기록, 검색 프로모션, 기존 기록 데이터가 이어지는지 확인해야 함 | A5, B6 |
| 4 | 매장 영업 상태 문구 | `locations/models.py:186`(`datetime.now()`), `settings/base.py:148,154` | 시간대를 고려하지 않는 계산이라 Django 6 / Python 3.12 환경이나 서버 TZ에 따라 open/closed가 뒤바뀔 수 있음 | A4 |
| 5 | `/api/v2/pages/` 응답 | `api.py`, 모델에 `api_fields` 없음 | Wagtail이 넣는 기본 `meta` 항목(`locale`, `alias_of` 등)이 버전 따라 늘거나 바뀌면 "항목 이름과 값 그대로"가 깨짐 | A7 |
| 6 | 블로그 태그 링크 | `blog/models.py:110-123`(`tag.url` 수동 조립), `:181-197`(`@route`) | `get_parent().url` 형식이나 RoutablePage 경로 매칭이 바뀌면 태그 링크가 404가 남 | A2 |
| 7 | 태그로 거른 블로그 목록 순서 | `blog/models.py:206-210` | `order_by`가 없어 DB와 Wagtail 기본 정렬에 따라 순서가 바뀔 수 있음 | A2 |
| 8 | 위 메뉴, ☰ 단추, breadcrumbs | `base/templatetags/navigation_tags.py`, `templates/includes/header.html:8` | `get_children().live().in_menu()`의 결과 타입이나 다국어(locale) 필터가 바뀌면 메뉴 항목이 달라짐. ☰는 Bootstrap 3 JS에 의존 | A1, B1 |
| 9 | 문의 폼 | `base/models.py:330-360`(`AbstractEmailForm`), `templates/base/form_page.html` | 폼 필드 `clean_name` 생성 방식과 메일 발송 API가 바뀜. 기존 제출 데이터와 필드 이름이 맞는지 확인해야 함 | A6, B7 |
| 10 | 이미지 표시 | `templates/**`의 `{% image … fill-… %}`(예: `templates/base/home_page.html:7,31,49,87`) | Wagtail 버전이 바뀌면 rendition을 다시 생성하고 필터 규칙이 달라질 수 있음. 이미지 깨짐이나 크기 차이 | A8 |
| 11 | 기존 DB 데이터 | `bakerydemodb`(저장소 루트, SQLite), `settings/base.py:116-121` | Wagtail 2.16에서 8.1까지 코어 마이그레이션 수백 개(locale, revision, permission 구조 변경)를 통과해야 함. 페이지와 이미지 수, URL을 비교해야 함 | A8, B9 |
| 12 | `USE_L10N` | `settings/base.py:152` | Django 5.0에서 삭제됨(항상 켜짐). 날짜와 숫자 표기가 바뀔 수 있음 | A4, B3 |
| 13 | `BASE_URL` | `settings/dev.py:8`, `settings/production.py:34` | 이름이 `WAGTAILADMIN_BASE_URL`로 바뀜. 알림 메일의 링크가 빠짐(관리자 쪽 영향) | — |

## 권장 경로
표 1의 3–8번(`wagtail.core`, `edit_handlers`, `modeladmin`, `Query`)은 Wagtail 2.16에서 한 번에 8.1로 가면 동시에 터진다.
그래서 2.16 → 4.1 LTS → 5.2 LTS → 6.x → 7.x → 8.1처럼 LTS를 거치며 단계적으로 올리고, 단계마다 `notes/keep.md`를 확인한다.
특히 Wagtail 2.x의 데이터 마이그레이션은 3.x/4.x 단계에서 거쳐야 기존 DB가 안전하다.
