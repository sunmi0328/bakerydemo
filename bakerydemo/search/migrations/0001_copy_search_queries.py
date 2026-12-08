from django.db import migrations


def copy_queries(apps, schema_editor):
    """검색어 기록(Query, QueryDailyHits)을 옛 wagtailsearch 테이블에서 새 wagtailsearchpromotions 테이블로 복사한다.

    Wagtail 2.x에서 한 번에 올리면 wagtailsearchpromotions.0004_copy_queries가 아무 일도 안 하고(6.0에서 no-op),
    옛 테이블은 wagtailsearch.0008에서 지워진다. 그 전에 여기서 옮긴다. id를 그대로 둬서 검색 프로모션의 연결도 유지된다.
    """
    OldQuery = apps.get_model('wagtailsearch', 'Query')
    OldHits = apps.get_model('wagtailsearch', 'QueryDailyHits')
    NewQuery = apps.get_model('wagtailsearchpromotions', 'Query')
    NewHits = apps.get_model('wagtailsearchpromotions', 'QueryDailyHits')
    db = schema_editor.connection.alias

    if NewQuery.objects.using(db).exists():
        return  # 이미 옮겨졌거나 새로 쌓인 기록이 있으면 건드리지 않는다.

    NewQuery.objects.using(db).bulk_create([
        NewQuery(id=q.id, query_string=q.query_string)
        for q in OldQuery.objects.using(db).all()
    ])
    NewHits.objects.using(db).bulk_create([
        NewHits(id=h.id, query_id=h.query_id, date=h.date, hits=h.hits)
        for h in OldHits.objects.using(db).all()
    ])


class Migration(migrations.Migration):

    dependencies = [
        ('wagtailsearch', '0007_delete_editorspick'),
        ('wagtailsearchpromotions', '0003_query_querydailyhits'),
    ]

    # 옛 Query 테이블이 지워지기 전에 실행한다.
    run_before = [
        ('wagtailsearch', '0008_remove_query_and_querydailyhits_models'),
    ]

    operations = [
        migrations.RunPython(copy_queries, migrations.RunPython.noop),
    ]
