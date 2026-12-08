"""keep.md 확인 테스트의 공통 도구.

- 예제 데이터(fixture)를 테스트 DB에 올린다. `bakerydemodb`는 건드리지 않는다.
- 이미지 파일은 임시 폴더에 복사해 쓴다. 그래서 `bakerydemo/media/`에는 아무것도 쓰지 않는다.
- 기대값은 `expected.py`(사람이 확인한 값)와 `snapshots/`(올리기 전 원본 앱에서 뽑은 값)에 있다.
"""
import json
import shutil
import tempfile
from pathlib import Path

from bs4 import BeautifulSoup
from django.conf import settings
from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings

SNAPSHOTS = Path(__file__).parent / 'snapshots'


def load_demo_data():
    """`load_initial_data`와 같은 순서: 설치 때 생기는 기본 사이트와 페이지를 지우고 예제 데이터를 올린다."""
    try:
        from wagtail.models import Page, Site
    except ImportError:  # 옛 판(Wagtail 5 미만)
        from wagtail.core.models import Page, Site
    Site.objects.filter(hostname='localhost').delete()
    Page.objects.filter(title='Welcome to your new Wagtail site!').delete()
    call_command('loaddata', 'bakerydemo.json', verbosity=0)
    call_command('update_index', verbosity=0)   # load_initial_data와 같게. 8.1은 픽스처 저장을 색인하지 않는다.
    cache.clear()


def load_snapshot(name):
    with open(SNAPSHOTS / name, encoding='utf-8') as f:
        return json.load(f)


def norm(text):
    """공백을 하나로 모은다."""
    return ' '.join(text.split())


def visible_text(soup):
    """script, style을 뺀 화면 글자."""
    soup = BeautifulSoup(str(soup), 'html.parser')
    for tag in soup(['script', 'style']):
        tag.decompose()
    return norm(soup.get_text(' '))


def search_titles(soup):
    """검색 결과 화면의 결과 제목 목록(화면 순서)."""
    return [norm(a.get_text()) for a in soup.select('ul li h4 a')]


class KeepTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        load_demo_data()

    def setUp(self):
        cache.clear()

    @classmethod
    def setUpClass(cls):
        cls._media_dir = tempfile.mkdtemp(prefix='bakerydemo-test-media-')
        shutil.copytree(settings.MEDIA_ROOT, cls._media_dir, dirs_exist_ok=True)
        cls._media_override = override_settings(MEDIA_ROOT=cls._media_dir)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media_dir, ignore_errors=True)

    def soup(self, path, status=200, **kwargs):
        response = self.client.get(path, **kwargs)
        self.assertEqual(response.status_code, status, '%s -> %s' % (path, response.status_code))
        return BeautifulSoup(response.content, 'html.parser')

    def api(self, path):
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200, '%s -> %s' % (path, response.status_code))
        return json.loads(response.content)
