"""Keep the original Django auth tables and their primary keys."""

from django.contrib.auth.models import UserManager
from django.contrib.auth.validators import UnicodeUsernameValidator
from django.db import migrations, models
from django.utils.timezone import now


class Migration(migrations.Migration):
    initial = True
    dependencies = [("auth", "0012_alter_user_first_name_max_length")]
    operations = [
        migrations.CreateModel(
            name="User",
            fields=[
                ("id", models.AutoField(primary_key=True, serialize=False)),
                ("password", models.CharField("password", max_length=128)),
                ("last_login",
                 models.DateTimeField("last login", blank=True, null=True)),
                ("is_superuser", models.BooleanField(
                    "superuser status", default=False,
                    help_text="Designates that this user has all permissions without "
                              "explicitly assigning them.",
                )),
                ("username", models.CharField(
                    "username", max_length=150, unique=True,
                    validators=[UnicodeUsernameValidator()],
                    error_messages={
                        "unique": "A user with that username already exists.",
                    },
                    help_text="Required. 150 characters or fewer. Letters, digits "
                              "and @/./+/-/_ only.",
                )),
                ("first_name",
                 models.CharField("first name", max_length=150, blank=True)),
                ("last_name",
                 models.CharField("last name", max_length=150, blank=True)),
                ("email",
                 models.EmailField("email address", max_length=254, blank=True)),
                ("is_staff", models.BooleanField(
                    "staff status", default=False,
                    help_text="Designates whether the user can log into "
                              "this admin site.",
                )),
                ("is_active", models.BooleanField(
                    "active", default=True,
                    help_text="Designates whether this user should be "
                              "treated as active. "
                              "Unselect this instead of deleting accounts.",
                )),
                ("date_joined", models.DateTimeField("date joined", default=now)),
                ("groups", models.ManyToManyField(
                    to="auth.group", blank=True, related_name="user_set",
                    related_query_name="user", verbose_name="groups",
                    help_text="The groups this user belongs to. A user will get all "
                              "permissions granted to each of their groups.",
                )),
                ("user_permissions", models.ManyToManyField(
                    to="auth.permission", blank=True, related_name="user_set",
                    related_query_name="user", verbose_name="user permissions",
                    help_text="Specific permissions for this user.",
                )),
            ],
            options={"db_table": "auth_user", "verbose_name": "user",
                     "verbose_name_plural": "users"},
            managers=[("objects", UserManager())],
        ),
    ]
