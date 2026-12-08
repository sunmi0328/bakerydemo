"""기대값 — 올리기 전 `bakerydemodb`(원본 앱이 쓰던 DB)를 읽어서 정한 값이다.

테스트가 실패해도 이 값을 지금 화면 값으로 바꾸지 않는다. 앱 코드를 고치거나, 틀렸다고 보이면 근거를 들어 보고한다.
사이트 루트가 홈(id=60)이라 URL에는 /home/이 붙지 않는다.
"""

# A1: 위 메뉴 (제목, URL). 트리 순서.
MENU = [
    ('Breads', '/breads/'),
    ('Locations', '/locations/'),
    ('Blog', '/blog/'),
    ('Gallery', '/gallery/'),
    ('Contact Us', '/contact-us/'),
    ('About', '/about/'),
]

# A2: 블로그 목록, date_published 내림차순
BLOG_ORDER = [
    'The Great Icelandic Baking Show',          # 2019-03-21
    'Desserts with Benefits',                   # 2019-02-24
    'Bread and Circuses',                       # 2019-02-14
    'The Joy of (Baking) Soda',                 # 2019-02-08
    'The Greatest Thing Since Sliced Bread',    # 2019-02-02
    'Tracking Wild Yeast',                      # 2019-01-12
]

# A2: 목록 위 태그 (정렬, 중복 제거)
BLOG_TAGS = ['baking', 'dessert', 'fermentation', 'fire', 'grain', 'sandwich', 'soda', 'yeast']

# A2: 태그 → 그 태그가 붙은 글
BLOG_BY_TAG = {
    'yeast': {'Tracking Wild Yeast', 'Bread and Circuses', 'The Joy of (Baking) Soda'},
    'fermentation': {'Tracking Wild Yeast', 'The Great Icelandic Baking Show'},
    'grain': {'The Great Icelandic Baking Show', 'The Joy of (Baking) Soda'},
    'fire': {'Bread and Circuses'},
    'baking': {'The Greatest Thing Since Sliced Bread'},
}

# A3: 빵 (제목, 원산지, 종류). 원산지의 줄바꿈은 공백으로 본다.
BREADS = [
    ('Anadama', 'United States (New England)', 'Yeast bread'),
    ('Anpan', 'Japan', 'Sweet bun'),
    ('Appam', 'India (Kerala) Sri Lanka', 'Varies widely'),
    ('Arepa', 'South America (Northern)', 'Cornbread'),
    ('Bagel', 'Polish/Ashkenazi Jewish', 'Yeast bread'),
    ('Baguette', 'France', 'Yeast bread'),
    ('Bammy', 'Jamaica', 'Flatbread'),
    ('Bazin', 'Libya', 'Unleavened bread'),
    ('Bhakri', 'India Pakistan', 'Unleavened Flatbread'),
    ('Black bread', 'Scandinavia', 'Rye bread'),
    ('Bolani', 'Afghanistan', 'Flatbread'),
]
BREAD_DETAIL = {
    '/breads/anadama-bread/': ('United States (New England)', 'Yeast bread'),
    '/breads/appam-hoppers/': ('India (Kerala) Sri Lanka', 'Varies widely'),
    '/breads/bagel/': ('Polish/Ashkenazi Jewish', 'Yeast bread'),
}

# A4: 매장 id → 요일별 (요일, 열기, 닫기). 휴무는 (요일, None, None).
LOCATION_HOURS = {
    64: [('MON', '08:00', '18:00'), ('TUES', '08:00', '20:00'), ('WED', '08:00', '20:00'),
         ('THUR', '08:00', '17:00'), ('FRI', '08:00', '17:00'), ('SAT', None, None), ('SUN', None, None)],
    66: [('MON', '06:00', '20:00'), ('TUES', '05:00', '21:00'), ('WED', '08:00', '18:00'),
         ('THUR', '07:00', '19:00'), ('FRI', None, None), ('SAT', '07:00', '19:00'), ('SUN', '09:00', '12:00')],
}
LOCATION_URLS = {64: '/locations/new-york/', 66: '/locations/london/'}

# A6: 문의
FORM_LABELS = ['Subject', 'Your Name', 'Your Email', 'Purpose', 'Body']
THANK_YOU = "Thanks! We've received your message and will get back to you shortly."

# A8: 개수
PAGE_COUNT = 31      # root 포함
IMAGE_COUNT = 37

# B1
FOOTER_TEXT = "If you eat a lot you're well bread."
