from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    id = models.AutoField(primary_key=True)
    display_name = models.CharField("Имя для отображения", max_length=80, blank=True)
    participant = models.OneToOneField(
        "web_experiments.User", on_delete=models.SET_NULL, null=True,
        blank=True, editable=False, related_name="account",
    )

    class Meta(AbstractUser.Meta):
        db_table = "auth_user"

    def __str__(self):
        return self.display_name or self.username
