from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("users", "0001_initial"),
        ("web_experiments", "0002_admin_labels"),
    ]
    operations = [
        migrations.AddField(
            model_name="user", name="display_name",
            field=models.CharField("Имя для отображения", max_length=80, blank=True),
        ),
        migrations.AddField(
            model_name="user", name="participant",
            field=models.OneToOneField(
                "web_experiments.user", on_delete=models.SET_NULL, null=True,
                blank=True, editable=False, related_name="account",
            ),
        ),
    ]
