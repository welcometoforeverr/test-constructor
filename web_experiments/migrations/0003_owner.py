from django.conf import settings
from django.db import migrations, models


def managers(apps, schema_editor):
    content, _ = apps.get_model("contenttypes", "ContentType").objects.get_or_create(
        app_label="web_experiments", model="experiment",
    )
    permission, _ = apps.get_model("auth", "Permission").objects.get_or_create(
        content_type=content, codename="manage_catalog",
        defaults={"name": "Управление каталогом рецептов"},
    )
    group, _ = apps.get_model("auth", "Group").objects.get_or_create(
        name="Менеджеры каталога",
    )
    group.permissions.add(permission)


class Migration(migrations.Migration):
    dependencies = [
        ("web_experiments", "0002_admin_labels"),
        ("users", "0002_profile"),
    ]
    operations = [
        migrations.AddField(
            model_name="experiment", name="owner",
            field=models.ForeignKey(
                settings.AUTH_USER_MODEL, on_delete=models.PROTECT,
                related_name="experiments", null=True, blank=True,
                verbose_name="Владелец",
            ),
        ),
        migrations.AlterModelOptions(
            name="experiment",
            options={
                "ordering": ["-experiment_date", "-id"],
                "verbose_name": "Эксперимент",
                "verbose_name_plural": "Эксперименты",
                "permissions": [("manage_catalog", "Управление каталогом рецептов")],
            },
        ),
        migrations.RunPython(managers, migrations.RunPython.noop),
    ]
