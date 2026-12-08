# 유지할 기능 체크리스트 — Wagtail 8.1 · Django 6 · Python 3.12 업그레이드

범위는 사용자가 보는 화면과 외부 연동 API다. 관리자 화면은 넣지 않았다.

- **A. 유지할 기능**: `notes/request.md`에서 요청한 8개 기능이다. 항목마다 코드에서 확인한 확인 항목을 붙였다.
- **B. 코드에서 찾은 기능**: 요청에는 없지만 코드에 있어서 업그레이드 후에도 동작해야 하는 기능이다. 지킬지는 따로 정해야 한다.

---

# A. 유지할 기능 (notes/request.md)

## A1. 메뉴 — 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] 로고 "The Wagtail Bakery"(`href="/"`)를 누르면 홈으로 간다
- [ ] 위 메뉴에 사이트 루트 아래의 "메뉴에 표시" 페이지가 나온다 (`base/templatetags/navigation_tags.py`의 `top_menu`)
- [ ] 하위 페이지가 있는 항목은 드롭다운이 열린다 (`top_menu_children`)
- [ ] 지금 보고 있는 페이지의 메뉴 항목이 활성 상태로 표시된다 (`url_path`로 판단)
- [ ] 좁은 화면에서 ☰ 단추(`navbar-toggle`, `data-target="#main-navigation"`)를 누르면 메뉴가 펼쳐진다 (`templates/includes/header.html`, Bootstrap 3 JS)

## A2. 블로그 — 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] 블로그 목록이 `date_published` 내림차순(최신 글 먼저)이다 (`blog/models.py`의 `BlogIndexPage.get_context`)
- [ ] 목록 위에 자식 글들의 태그가 정렬·중복 제거되어 나온다 (`get_child_tags`)
- [ ] 태그를 누르면 `…/tags/<slug>/`로 가서 그 태그가 붙은 글만 남고, "Viewing all blog posts by <태그>"가 보인다

> 주의: 태그로 거른 목록은 `get_posts()` 결과를 정렬하지 않으므로 트리 순서로 나온다. 이 순서도 "목록 순서 그대로"에 넣을지 정해야 한다.

## A3. 빵 — 빵마다 원산지와 종류가 보인다
- [ ] 목록 카드마다 Origin(원산지)과 Type(종류)이 보인다 (`templates/breads/breads_index_page.html`)
- [ ] 상세 화면에 원산지와 종류가 보인다 (`templates/breads/bread_page.html`)

## A4. 매장 — 영업시간과 영업 상태 문구가 보인다
- [ ] 상세 화면에 "Opening hours"와 요일별 영업시간이 나오고, 휴무일은 "Closed"로 나온다
- [ ] 영업 상태 문구가 현재 시각에 따라 "This location is currently open" 또는 "Sorry, this location is currently closed"로 나온다

> 주의: `is_open()`은 `datetime.now()`를 쓰는데 시간대를 고려하지 않고, `TIME_ZONE='UTC'`다. 같은 시각에 같은 문구가 나오는지 확인해야 한다.

## A5. 검색 — 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] `/search/?q=…`로 검색하면 검색어에 맞는 공개된 블로그 글, 빵, 매장이 나온다 (DB 백엔드일 때는 이 세 모델만 검색)
- [ ] 검색어가 없으면 결과가 비어 있다

> 위험: 검색 화면이 쓰는 `wagtail.search.models.Query`는 최신 Wagtail에서 `wagtail.contrib.search_promotions`로 옮겨졌다. 그대로 두면 검색 화면 자체가 깨진다.

## A6. 문의 — 문의를 보내면 감사 화면이 뜬다
- [ ] 관리자가 정의한 폼 필드가 나오고, 필수 항목에 `*`가 붙는다
- [ ] 제출하면 감사 화면(`form_page_landing.html`, `thank_you_text`)이 뜬다

## A7. 외부 연동 API — /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] `/api/v2/pages/` 목록 응답의 키와 값이 같다: `meta.total_count`, `items[].id`, `items[].meta.type`, `detail_url`, `html_url`, `slug`, `first_published_at`, `title`
- [ ] `/api/v2/pages/<id>/` 상세의 `meta` 항목(`parent`, `show_in_menus`, `seo_title`, `search_description`, `locale`, `alias_of` 등)이 같다
- [ ] `type=blog.BlogPage`, `fields=`, `child_of=`, `search=`, `limit`/`offset` 같은 쿼리 파라미터가 똑같이 동작한다

> 주의: 어느 모델에도 `api_fields`가 정의돼 있지 않다. 그래서 응답에는 Wagtail이 기본으로 주는 필드만 나오고, 메이저 버전이 바뀌면서 Wagtail이 넣는 `meta` 항목이 늘거나 바뀔 수 있다. 업그레이드 전에 지금 응답을 저장해 두고 비교해야 한다.

## A8. 데이터 — DB의 페이지와 이미지가 그대로다
- [ ] DB의 페이지 트리와 페이지 수가 그대로다
- [ ] 각 페이지의 URL(slug와 경로)이 그대로다
- [ ] 이미지 파일이 그대로 나오고, 이미지 rendition(썸네일)이 다시 만들어진다

---

# B. 코드에서 찾은 기능 (요청에는 없음)

## B1. 공통 화면
- [ ] 홈이 아닌 페이지에는 breadcrumbs가 나오고, 홈에는 나오지 않는다 (`depth <= 2`)
- [ ] 푸터 문구가 FooterText 스니펫의 첫 항목으로 나온다
- [ ] 404 화면이 나오고, 서버 오류 때는 500 화면이 나온다

## B2. 홈 · 일반 · 갤러리 페이지
- [ ] 홈(HomePage)의 히어로, 본문, 추천 섹션이 그대로 보인다
- [ ] StandardPage의 StreamField 블록(제목, 문단, 이미지, 인용, 임베드)이 그대로 렌더링된다
- [ ] GalleryPage가 지정한 컬렉션의 이미지를 보여 준다 (`gallery` 태그)

## B3. 블로그
- [ ] 없는 태그 주소로 가면 블로그 목록으로 돌아가고, `There are no blog posts tagged with "…"` 메시지가 뜬다
- [ ] `…/tags/`만 치면 목록으로 돌아간다
- [ ] 글 상세에 제목, 부제, 대표 이미지, 게시일, 저자(People), 태그, 본문이 나온다
- [ ] 글이 하나도 없으면 "Oh, snap. …" 문구가 나온다

## B4. 빵
- [ ] 상세 화면에 재료 목록이 보인다
- [ ] 목록이 한 쪽에 12개씩 나뉘고, `?page=`가 숫자가 아니면 1쪽, 범위를 넘으면 마지막 쪽이 나온다

## B5. 매장
- [ ] 매장 목록이 나온다
- [ ] 위도·경도로 Google 지도가 보인다 (`GOOGLE_MAP_API_KEY`)

## B6. 검색
- [ ] 결과가 한 쪽에 10개씩 나뉘고, 잘못된 쪽 번호도 빵 목록과 같은 규칙으로 처리된다
- [ ] 검색어 조회수 기록(`Query.get(...).add_hit()`)과 검색 프로모션이 계속 동작한다

## B7. 문의
- [ ] 잘못 입력하면 오류가 표시된다
- [ ] 제출 내용이 저장되고, 설정된 주소(`to_address`)로 메일이 나간다 (지금은 console 백엔드)

## B8. 외부 연동 API · 파일
- [ ] `/api/v2/images/`와 `/api/v2/documents/`의 응답 구조가 같다
- [ ] `/sitemap.xml`에 공개 페이지가 모두 나온다
- [ ] `/documents/<id>/<파일명>` 문서 다운로드가 된다

## B9. 데이터
- [ ] 문서 파일이 그대로다
- [ ] 리다이렉트(`wagtail.contrib.redirects`)가 동작한다
- [ ] 다국어 설정(`WAGTAIL_I18N_ENABLED`)에서 locale별 페이지가 유지된다

---

## 검증 방법
업그레이드 전에 주요 URL의 HTML과 `/api/v2/` 응답을 저장해 두고, 업그레이드 후 같은 요청의 결과와 비교한다.
