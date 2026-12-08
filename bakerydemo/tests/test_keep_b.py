"""notes/keep.md — B. 코드에서 찾은 기능 (요청에는 없음).

지킬지 사람이 아직 정하지 않았다. 이 파일의 테스트가 실패하면 고치지 말고 보고하고 묻는다.
확인하지 못하는 것(테스트로 못 보는 것): 지도 실제 표시(Google 키 필요), 임베드 블록(외부 접속), 서버가 실제로 500을 낼 때의 동작.
"""
import re
from urllib.parse import urlparse

from bs4 import BeautifulSoup
from django.conf import settings
from django.core import mail
from django.core.files.base import ContentFile
from django.template.loader import render_to_string
from wagtail.contrib.forms.models import FormSubmission
from wagtail.contrib.redirects.models import Redirect
try:
    from wagtail.models import Page
except ImportError:  # 옛 판(Wagtail 5 미만)
    from wagtail.core.models import Page
from wagtail.documents.models import Document

try:
    from wagtail.contrib.search_promotions.models import Query
except ImportError:  # 옛 판
    from wagtail.search.models import Query

from bakerydemo.base.models import FormPage
from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.breads.models import BreadIngredient, BreadPage, BreadsIndexPage

from . import expected
from .base import KeepTestCase, load_snapshot, norm, search_titles, visible_text


class B1CommonTests(KeepTestCase):
    def test_breadcrumbs_only_below_home(self):
        self.assertIsNone(self.soup('/').select_one('ol.breadcrumb'))
        self.assertIsNotNone(self.soup('/about/').select_one('ol.breadcrumb'))
        self.assertIsNotNone(self.soup('/blog/wild-yeast/').select_one('ol.breadcrumb'))

    def test_footer_text_from_first_footer_snippet(self):
        self.assertIn(expected.FOOTER_TEXT, norm(self.soup('/').select_one('[role=contentinfo]').get_text()))

    def test_404_and_500_templates(self):
        response = self.client.get('/no-such-page/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')
        self.assertTrue(render_to_string('500.html').strip())


class B2PagesTests(KeepTestCase):
    def test_visible_text_matches_original(self):
        want = load_snapshot('html_text.json')
        for path in ['/', '/about/', '/gallery/', '/contact-us/']:
            with self.subTest(path=path):
                self.assertEqual(visible_text(self.soup(path)), want[path])

    def test_gallery_shows_collection_images(self):
        self.assertEqual(len(self.soup('/gallery/').select('.gallery-figure')), 11)


class B3BlogTests(KeepTestCase):
    def test_unknown_tag_goes_back_to_list_with_message(self):
        response = self.client.get('/blog/tags/nosuchtag/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response['Location']).path, '/blog/')
        page = self.client.get('/blog/tags/nosuchtag/', follow=True)
        self.assertIn('There are no blog posts tagged with "nosuchtag"', norm(BeautifulSoup(page.content, 'html.parser').get_text()))

    def test_tags_root_goes_back_to_list(self):
        response = self.client.get('/blog/tags/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(urlparse(response['Location']).path, '/blog/')

    def test_post_detail_matches_original(self):
        want = load_snapshot('html_text.json')
        for path in ['/blog/wild-yeast/', '/blog/bread-circuses/']:
            with self.subTest(path=path):
                self.assertEqual(visible_text(self.soup(path)), want[path])

    def test_post_detail_has_tags(self):
        text = norm(self.soup('/blog/wild-yeast/').get_text())
        self.assertIn('Tagged with', text)
        for tag in ('yeast', 'fermentation'):
            self.assertIn(tag, text)

    def test_empty_blog_message(self):
        for post in BlogPage.objects.all():
            post.delete()
        self.assertIn('Oh, snap.', norm(self.soup('/blog/').get_text()))

    def test_list_and_tag_pages_match_original(self):
        want = load_snapshot('html_text.json')
        for path in ['/blog/', '/blog/tags/yeast/']:
            with self.subTest(path=path):
                self.assertEqual(visible_text(self.soup(path)), want[path])


class B4BreadTests(KeepTestCase):
    def test_detail_lists_ingredients(self):
        bread = BreadPage.objects.get(slug='bagel')
        bread.ingredients.add(BreadIngredient.objects.create(name='Flour'))
        bread.save()
        items = [norm(li.get_text()) for li in self.soup('/breads/bagel/').select('li')]
        self.assertIn('Flour', items)

    def test_list_matches_original(self):
        want = load_snapshot('html_text.json')
        for path in ['/breads/', '/breads/anadama-bread/']:
            with self.subTest(path=path):
                self.assertEqual(visible_text(self.soup(path)), want[path])

    def test_pagination_twelve_per_page(self):
        index = BreadsIndexPage.objects.get()
        for n in range(3):   # 11 + 3 = 14개 -> 12개 + 2개
            index.add_child(instance=BreadPage(title='Extra %d' % n, slug='extra-%d' % n))

        def cards(query):
            return [norm(c.h2.get_text()) for c in self.soup('/breads/' + query).select('.bread-list-item')]

        first, second = cards('?page=1'), cards('?page=2')
        self.assertEqual((len(first), len(second)), (12, 2))
        self.assertEqual(cards(''), first)
        self.assertEqual(cards('?page=abc'), first)      # 숫자가 아니면 1쪽
        self.assertEqual(cards('?page=999'), second)     # 범위를 넘으면 마지막 쪽


class B5LocationTests(KeepTestCase):
    def test_list_matches_original(self):
        titles = [norm(t.get_text()) for t in self.soup('/locations/').select('.location-list-title .title')]
        self.assertEqual(titles, ['Akranes', 'Hof', 'Höfn', 'Reykjavik', 'Selfoss', 'Vik'])
        self.assertEqual(visible_text(self.soup('/locations/')), load_snapshot('html_text.json')['/locations/'])

    def test_map_markup(self):
        html = self.client.get('/locations/new-york/').content.decode('utf-8')
        self.assertIn('id="map"', html)
        self.assertIn(settings.GOOGLE_MAP_API_KEY, html)
        self.assertIn('63.9095213', html)       # 위도
        self.assertIn('-16.7093877', html)      # 경도


class B6SearchTests(KeepTestCase):
    def add_posts(self, count):
        index = BlogIndexPage.objects.get()
        for n in range(count):
            index.add_child(instance=BlogPage(title='zzpagination %02d' % n, slug='zzpagination-%02d' % n))

    def test_ten_per_page_and_bad_page_numbers(self):
        self.add_posts(12)

        def found(query):
            return search_titles(self.soup('/search/?q=zzpagination' + query))

        first, second = found(''), found('&page=2')
        self.assertEqual((len(first), len(second)), (10, 2))
        self.assertEqual(found('&page=abc'), first)
        self.assertEqual(found('&page=999'), second)

    def test_query_hits_are_recorded(self):
        self.client.get('/search/?q=bread')
        self.client.get('/search/?q=bread')
        query = Query.get('bread')
        self.assertEqual(sum(d.hits for d in query.daily_hits.all()), 2)


class B7ContactTests(KeepTestCase):
    def valid_data(self):
        data = {}
        for wrapper in self.soup('/contact-us/').select('.fieldWrapper'):
            control = wrapper.find(['input', 'select', 'textarea'])
            if control.name == 'select':
                data[control['name']] = control.find('option')['value']
            elif control.get('type') == 'email':
                data[control['name']] = 'reader@example.com'
            else:
                data[control['name']] = 'test'
        return data

    def test_invalid_input_shows_error(self):
        response = self.client.post('/contact-us/', {})
        self.assertEqual(response.status_code, 200)
        self.assertTemplateNotUsed(response, 'base/form_page_landing.html')
        self.assertIn('<li role="alert">', response.content.decode('utf-8'))

    def test_submission_saved_and_mail_sent(self):
        FormPage.objects.filter(slug='contact-us').update(
            to_address='bakery@example.com', from_address='site@example.com', subject='Contact')
        before = FormSubmission.objects.count()
        self.client.post('/contact-us/', self.valid_data())
        self.assertEqual(FormSubmission.objects.count(), before + 1)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['bakery@example.com'])


class B8ApiAndFilesTests(KeepTestCase):
    def test_sitemap_lists_public_pages(self):
        body = self.client.get('/sitemap.xml').content.decode('utf-8')
        self.assertEqual(sorted(re.findall(r'<loc>(.*?)</loc>', body)), load_snapshot('sitemap.json'))

    def test_document_download(self):
        document = Document.objects.create(title='Menu', file=ContentFile(b'hello', name='menu.txt'))
        response = self.client.get('/documents/%d/menu.txt' % document.id)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(b''.join(response.streaming_content), b'hello')


class B9DataTests(KeepTestCase):
    def test_redirect_works(self):
        Redirect.objects.create(old_path='/old-breads',   # 관리자 화면이 저장하는 형태(끝 / 없음)
                                 redirect_link='/breads/')
        response = self.client.get('/old-breads/')
        self.assertEqual(response.status_code, 301)
        self.assertEqual(response['Location'], '/breads/')

    def test_pages_keep_their_locale(self):
        self.assertEqual(set(Page.objects.values_list('locale__language_code', flat=True)), {'en'})
