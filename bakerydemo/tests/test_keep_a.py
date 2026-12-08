"""notes/keep.md — A. 유지할 기능 (notes/request.md의 8개).

각 테스트 이름의 A1~A8은 keep.md의 절 번호다.
"""
import json
import sqlite3
from datetime import datetime
from pathlib import Path
from unittest import mock

from bs4 import BeautifulSoup
from django.template import Context, Template
from django.test import SimpleTestCase
try:
    from wagtail.models import Page
except ImportError:  # 옛 판(Wagtail 5 미만)
    from wagtail.core.models import Page
from wagtail.images.models import Image

from . import expected
from .base import KeepTestCase, load_snapshot, norm, search_titles

PROJECT = Path(__file__).resolve().parents[2]
REAL_DB = PROJECT / 'bakerydemodb'
REAL_MEDIA = PROJECT / 'bakerydemo' / 'media'


def menu_items(soup):
    """위 메뉴의 최상위 항목: [(제목, URL, active 여부, 드롭다운 여부)]"""
    items = []
    for li in soup.select('#main-navigation ul.nav > li'):
        link = li.find('a', recursive=False)
        classes = li.get('class', [])
        items.append((norm(link.get_text()), link['href'], 'active' in classes, 'has-submenu' in classes))
    return items


class A1MenuTests(KeepTestCase):
    def test_logo_goes_home(self):
        soup = self.soup('/')
        logo = soup.select_one('a.logo')
        self.assertEqual(logo['href'], '/')
        self.assertEqual(norm(logo.get_text()), 'The Wagtail Bakery')

    def test_top_menu_lists_pages_shown_in_menus(self):
        got = [(t, u) for t, u, _, _ in menu_items(self.soup('/'))]
        self.assertEqual(got, expected.MENU)

    def test_dropdown_only_when_child_is_in_menu(self):
        # 지금 데이터에는 메뉴에 표시되는 하위 페이지가 없다 -> 드롭다운 없음
        self.assertFalse(any(d for *_, d in menu_items(self.soup('/'))))
        # 빵 하나를 메뉴에 표시하면 Breads에 드롭다운이 생긴다
        Page.objects.filter(slug='bagel').update(show_in_menus=True)
        soup = self.soup('/')
        items = {t: d for t, _, _, d in menu_items(soup)}
        self.assertTrue(items['Breads'])
        self.assertFalse(items['Blog'])
        dropdown = soup.select_one('#main-navigation ul.dropdown-menu')
        self.assertEqual([(norm(a.get_text()), a['href']) for a in dropdown.select('a')],
                         [('Bagel', '/breads/bagel/')])

    def test_active_item_follows_current_page(self):
        cases = {
            '/': set(),
            '/breads/': {'Breads'},
            '/breads/bagel/': {'Breads'},   # 하위 페이지에서도 Breads가 활성
            '/blog/': {'Blog'},
            '/about/': {'About'},
        }
        for path, want in cases.items():
            with self.subTest(path=path):
                got = {t for t, _, active, _ in menu_items(self.soup(path)) if active}
                self.assertEqual(got, want)

    def test_mobile_toggle_markup(self):
        soup = self.soup('/')
        button = soup.select_one('button.navbar-toggle')
        self.assertEqual(button['data-target'], '#main-navigation')
        self.assertIsNotNone(soup.select_one('#main-navigation'))
        # 단추를 눌렀을 때 실제로 열리는 동작은 테스트로 못 본다 -> 눈으로 확인


class A2BlogTests(KeepTestCase):
    def titles(self, soup):
        return [norm(h.get_text()) for h in soup.select('h2.blog-list-title')]

    def test_posts_newest_first(self):
        self.assertEqual(self.titles(self.soup('/blog/')), expected.BLOG_ORDER)

    def test_child_tags_sorted_and_unique(self):
        tags = [norm(a.get_text()) for a in self.soup('/blog/').select('ul.blog-tags li a')]
        self.assertEqual(tags, expected.BLOG_TAGS)

    def test_clicking_a_tag_reaches_its_page(self):
        # 링크는 끝 / 없이 만들어지고(/blog/tags/yeast) 서버가 /를 붙여 보낸다. 눌렀을 때 도착하는 화면을 본다.
        links = {norm(a.get_text()): a['href'] for a in self.soup('/blog/').select('ul.blog-tags li a')}
        for tag in expected.BLOG_TAGS:
            with self.subTest(tag=tag):
                self.assertTrue(links[tag].startswith('/blog/tags/%s' % tag), links[tag])
                response = self.client.get(links[tag], follow=True)
                self.assertEqual(response.status_code, 200)
                text = norm(BeautifulSoup(response.content, 'html.parser').get_text())
                self.assertIn('Viewing all blog posts by %s' % tag, text)

    def test_tag_filter_keeps_only_that_tag(self):
        for tag, want in expected.BLOG_BY_TAG.items():
            with self.subTest(tag=tag):
                soup = self.soup('/blog/tags/%s/' % tag)
                self.assertEqual(set(self.titles(soup)), want)
                self.assertEqual(len(self.titles(soup)), len(want))
                self.assertIn('Viewing all blog posts by %s' % tag, norm(soup.get_text()))


class A3BreadTests(KeepTestCase):
    def test_list_cards_show_origin_and_type(self):
        cards = self.soup('/breads/').select('.bread-list-item')
        got = []
        for card in cards:
            meta = {norm(li.span.get_text()): norm(li.get_text()).replace(norm(li.span.get_text()), '', 1).strip()
                    for li in card.select('.bread-meta li')}
            got.append((norm(card.h2.get_text()), meta.get('Origin'), meta.get('Type')))
        # 순서는 -first_published_at(원본 화면 순서는 html_text 스냅샷으로 확인). 여기서는 내용만 본다.
        self.assertEqual(sorted(got), sorted(expected.BREADS))

    def test_detail_shows_origin_and_type(self):
        for path, (origin, kind) in expected.BREAD_DETAIL.items():
            with self.subTest(path=path):
                meta = {}
                for li in self.soup(path).select('ul.bread-meta > li'):
                    h4 = li.find('h4')
                    if h4 is not None and li.find('p') is not None:
                        meta[norm(h4.get_text())] = norm(li.find('p').get_text())
                self.assertEqual(meta.get('Origin'), origin)
                self.assertEqual(meta.get('Type'), kind)


class A4LocationTests(KeepTestCase):
    @staticmethod
    def shown(hhmm):
        """템플릿이 시각을 찍는 방식 그대로 바꾼다."""
        h, m = map(int, hhmm.split(':'))
        return Template('{{ t }}').render(Context({'t': datetime(2000, 1, 1, h, m).time()}))

    def test_opening_hours_table(self):
        for loc_id, rows in expected.LOCATION_HOURS.items():
            with self.subTest(location=loc_id):
                soup = self.soup(expected.LOCATION_URLS[loc_id])
                self.assertIn('Opening hours', norm(soup.get_text()))
                times = soup.select('time.location-time')
                self.assertEqual(len(times), len(rows))
                for node, (day, opening, closing) in zip(times, rows):
                    self.assertEqual(norm(node.select_one('.day').get_text()), day)
                    hours = norm(node.select_one('.hours').get_text())
                    if opening is None:
                        self.assertIn('Closed', hours)
                    else:
                        self.assertNotIn('Closed', hours)
                        self.assertIn(self.shown(opening), hours)
                        self.assertIn(self.shown(closing), hours)

    def status(self, loc_id, now):
        with mock.patch('bakerydemo.locations.models.datetime') as fake:
            fake.now.return_value = now
            text = norm(self.soup(expected.LOCATION_URLS[loc_id]).get_text())
        return ('This location is currently open' in text,
                'Sorry, this location is currently closed' in text)

    def test_status_text_follows_the_clock(self):
        # 2026-12-07은 월요일. (화요일과 목요일은 DB의 요일 코드가 TUES, THUR라 쓰지 않는다.)
        cases = [
            (64, datetime(2026, 12, 7, 10, 0), (True, False)),    # 월 08~18시 안
            (64, datetime(2026, 12, 7, 7, 0), (False, True)),     # 열기 전
            (64, datetime(2026, 12, 7, 19, 0), (False, True)),    # 닫은 뒤
            (64, datetime(2026, 12, 12, 10, 0), (False, True)),   # 토요일 휴무
            (66, datetime(2026, 12, 9, 9, 0), (True, False)),     # 수 08~18시 안
            (66, datetime(2026, 12, 13, 10, 0), (True, False)),   # 일 09~12시 안
        ]
        for loc_id, now, want in cases:
            with self.subTest(location=loc_id, now=now):
                self.assertEqual(self.status(loc_id, now), want)


class A5SearchTests(KeepTestCase):
    def test_results_match_original(self):
        want = load_snapshot('search.json')
        for q, titles in want.items():
            with self.subTest(q=q):
                self.assertEqual(search_titles(self.soup('/search/?q=' + q)), titles)

    def test_search_covers_post_bread_and_location(self):
        self.assertIn('Bagel', search_titles(self.soup('/search/?q=bread')))          # 빵
        self.assertIn('Bread and Circuses', search_titles(self.soup('/search/?q=bread')))   # 글
        self.assertIn('Hof', search_titles(self.soup('/search/?q=chocolate')))        # 매장

    def test_empty_query_has_no_results(self):
        for url in ['/search/', '/search/?q=']:
            with self.subTest(url=url):
                soup = self.soup(url)
                self.assertEqual(search_titles(soup), [])
                self.assertIn('You didn’t search for anything!', norm(soup.get_text()))

    def test_no_match_message(self):
        self.assertIn('No results found', norm(self.soup('/search/?q=zzznomatch').get_text()))


class A6ContactTests(KeepTestCase):
    def form_data(self, soup):
        data = {}
        for wrapper in soup.select('.fieldWrapper'):
            control = wrapper.find(['input', 'select', 'textarea'])
            name = control['name']
            if control.name == 'select':
                data[name] = control.find('option')['value']
            elif control.get('type') == 'email':
                data[name] = 'reader@example.com'
            else:
                data[name] = 'test'
        return data

    def test_fields_and_required_marks(self):
        soup = self.soup('/contact-us/')
        wrappers = soup.select('.fieldWrapper')
        self.assertEqual([norm(w.label.get_text()) for w in wrappers], expected.FORM_LABELS)
        for w in wrappers:
            self.assertIsNotNone(w.select_one('span.required'), norm(w.label.get_text()))
            self.assertEqual(norm(w.select_one('span.required').get_text()), '*')

    def test_submit_shows_thank_you(self):
        data = self.form_data(self.soup('/contact-us/'))
        response = self.client.post('/contact-us/', data)
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'base/form_page_landing.html')
        soup = BeautifulSoup(response.content, 'html.parser')
        self.assertIn(expected.THANK_YOU, norm(soup.select_one('.form-page-thanks').get_text(' ')))


class A7ApiTests(KeepTestCase):
    def test_responses_match_original(self):
        snap = load_snapshot('api.json')
        for name, path in snap['_paths'].items():
            with self.subTest(name=name, path=path):
                response = self.client.get(path)
                self.assertEqual(json.loads(response.content), snap[name])

    def test_list_keys(self):
        item = self.api('/api/v2/pages/?limit=1')
        self.assertEqual(sorted(item), ['items', 'meta'])
        self.assertEqual(sorted(item['meta']), ['total_count'])
        self.assertEqual(sorted(item['items'][0]), ['id', 'meta', 'title'])
        self.assertEqual(sorted(item['items'][0]['meta']),
                         ['detail_url', 'first_published_at', 'html_url', 'locale', 'slug', 'type'])


class A8DataTests(KeepTestCase):
    def test_page_tree_and_urls_in_test_db(self):
        got = [[p.id, p.depth, p.url_path, p.slug, p.title, p.content_type.model, p.live, p.locale.language_code]
               for p in Page.objects.order_by('path').select_related('content_type', 'locale')]
        self.assertEqual(len(got), expected.PAGE_COUNT)
        self.assertEqual(got, load_snapshot('real_db.json')['pages'])

    def test_image_renditions_are_recreated(self):
        self.assertEqual(Image.objects.count(), expected.IMAGE_COUNT)
        for image in Image.objects.all():
            rendition = image.get_rendition('fill-100x100')
            self.assertTrue(Path(rendition.file.path).exists(), image.title)


class A8RealDbTests(SimpleTestCase):
    """실제 `bakerydemodb`와 `media/`를 읽기 전용으로 본다. migrate 뒤에도 같아야 한다."""

    def setUp(self):
        if not REAL_DB.exists():
            self.skipTest('bakerydemodb 없음')
        self.con = sqlite3.connect('file:%s?mode=ro' % REAL_DB.as_posix(), uri=True)
        self.addCleanup(self.con.close)

    def test_pages_unchanged(self):
        rows = self.con.execute(
            'select p.id, p.depth, p.url_path, p.slug, p.title, ct.model, p.live, l.language_code '
            'from wagtailcore_page p join django_content_type ct on ct.id=p.content_type_id '
            'join wagtailcore_locale l on l.id=p.locale_id order by p.path').fetchall()
        self.assertEqual([list(r) for r in rows], load_snapshot('real_db.json')['pages'])

    def test_images_unchanged(self):
        rows = self.con.execute('select id, file from wagtailimages_image order by id').fetchall()
        self.assertEqual([list(r) for r in rows], load_snapshot('real_db.json')['images'])
        self.assertEqual(len(rows), expected.IMAGE_COUNT)
        missing = [f for _, f in rows if not (REAL_MEDIA / f).exists()]
        self.assertEqual(missing, [])
