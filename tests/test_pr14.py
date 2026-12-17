import re

import pytest
from django.contrib.auth.models import Group, Permission
from django.core import mail
from django.urls import reverse
from django.utils import timezone

from users.models import User
from web_experiments.models import Experiment

pytestmark = pytest.mark.django_db


def test_registration_profile_and_password(client):
    data = dict(username="chef", email="chef@example.org", display_name="Повар",
                password1="Lemon!216Cook", password2="Lemon!216Cook")
    register = reverse("register")
    wrong = client.post(register, {**data, "password2": "different"})
    assert "password2" in wrong.context["form"].errors
    result = client.post(register, data, follow=True)
    assert "Регистрация завершена" in result.content.decode()
    assert "username" in client.post(register, data).context["form"].errors
    login = reverse("login")
    assert client.post(login, {"username": "chef", "password": "no"}).status_code == 200
    assert client.post(login, {
        "username": "chef", "password": data["password1"],
    }).status_code == 302
    profile = reverse("profile")
    client.post(profile, {"display_name": "Никита", "email": "new@example.org",
                          "username": "changed", "is_staff": True})
    account = User.objects.get(username="chef")
    assert account.display_name == "Никита" and not account.is_staff
    assert account.email == "new@example.org"
    changed = "Pasta!389Salt"
    assert client.post(reverse("password_change"), {
        "old_password": data["password1"],
        "new_password1": changed, "new_password2": changed,
    }).status_code == 302
    assert client.get(profile).status_code == 200
    assert client.post(reverse("logout")).status_code == 302
    assert client.get(profile).status_code == 302
    assert client.login(username="chef", password=changed)


def test_reset(client):
    user = User.objects.create_user("test", "test@example.org", "original")
    url = reverse("password_reset")
    assert client.post(url, {"email": "none@example.org"}).status_code == 302
    assert not mail.outbox
    assert client.post(url, {"email": user.email}).status_code == 302
    link = re.search(r"/accounts/reset/\S+", mail.outbox[0].body)[0]
    form = client.get(link).url
    password = "Cook!8954Salt"
    assert client.post(form, {
        "new_password1": password, "new_password2": password,
    }).status_code == 302
    assert not client.get(link).context["validlink"]
    assert client.login(username="test", password=password)


def test_private_journal(legacy_seed, client):
    for path in ["/", "/recipes/", "/experiments/statistics/"]:
        assert client.get(path).status_code == 200
    for path in ["/experiments/", "/experiments/create/", "/experiments/1/"]:
        assert client.get(path).url.startswith("/accounts/login/?next=")
    alice = User.objects.create_user("alice")
    bob = User.objects.create_user("bob")
    payload = dict(recipe=1, temperature=175, duration_minutes=25, taste_score=9,
                   experiment_date=timezone.localdate(), owner=bob.pk, user=1,
                   change_description="Только корица")
    client.force_login(alice)
    detail = client.post("/experiments/create/", payload).url
    item = Experiment.objects.get(owner=alice)
    assert item.user.account == alice
    assert client.get(detail).status_code == 200
    assert client.get("/experiments/1/").status_code == 404
    client.force_login(bob)
    client.post("/experiments/create/", {**payload, "change_description": "Имбирь"})
    for path in ["/", "/experiments/?sort=score&min_score=8&user=1&page=2"]:
        body = client.get(path).content.decode()
        assert "Имбирь" in body and "Только корица" not in body
    for path in [detail, "/experiments/999999/"]:
        assert client.get(path).status_code == 404
        assert client.get(path + "edit/").status_code == 404
        assert client.post(path + "edit/", payload).status_code == 404
        assert client.post(path + "cancel/").status_code == 404
    item.refresh_from_db()
    assert not item.is_cancelled and item.change_description == "Только корица"


def test_permissions(client):
    account = User.objects.create_user("manager")
    client.force_login(account)
    path = "/recipes/create/"
    assert client.get(path).status_code == 403
    permission = Permission.objects.get(codename="manage_catalog")
    account.user_permissions.add(permission)
    assert client.get(path).status_code == 200
    account.user_permissions.remove(permission)
    assert client.get(path).status_code == 403
    account.groups.add(Group.objects.get(name="Менеджеры каталога"))
    assert client.get(path).context["can_manage_catalog"]
