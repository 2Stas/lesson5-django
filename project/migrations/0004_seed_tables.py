from django.db import migrations


def seed_tables(apps, schema_editor):
    Table = apps.get_model("project", "Table")
    tables = [
        {"number": 1, "seats": 2},
        {"number": 2, "seats": 2},
        {"number": 3, "seats": 4},
        {"number": 4, "seats": 4},
        {"number": 5, "seats": 6},
    ]
    for table in tables:
        Table.objects.using(schema_editor.connection.alias).get_or_create(
            number=table["number"],
            defaults={"seats": table["seats"], "available": True},
        )


class Migration(migrations.Migration):

    dependencies = [
        ("project", "0003_remove_reservation_unique_active_table_reservation_slot_and_more"),
    ]

    operations = [
        migrations.RunPython(seed_tables, migrations.RunPython.noop),
    ]
