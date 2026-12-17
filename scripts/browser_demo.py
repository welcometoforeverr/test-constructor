"""Browser walkthrough for an isolated CI database with test accounts."""

import os
import secrets
from base64 import b64encode
from io import BytesIO
from pathlib import Path

from django.contrib.auth.models import Group
from PIL import Image
from playwright.sync_api import sync_playwright

from users.models import User

if os.getenv("GITHUB_ACTIONS") != "true" or User.objects.exists():
    raise RuntimeError("Run only in CI on a fresh database")

output = Path("screenshots")
output.mkdir(exist_ok=True)
password = secrets.token_urlsafe(24)
group = Group.objects.get(name="Менеджеры каталога")
manager = User.objects.create_superuser("demo_admin", "admin@example.org", password)
manager.groups.add(group)


def snap(name, path=None):
    if path:
        page.goto(path)
    print(name, page.title(), page.url)
    raw = page.screenshot(path=output / f"{name}.png", full_page=True)
    # Compact preview for the coursework report; originals stay in the artifact.
    preview = Image.open(BytesIO(raw))
    preview.thumbnail((900, 1100))
    buffer = BytesIO()
    preview.save(buffer, "WEBP", quality=78)
    print(f"preview-{name} data:image/webp;base64," +
          b64encode(buffer.getvalue()).decode())


def fill(**fields):
    for field, value in fields.items():
        page.locator(f'[name="{field}"]').first.fill(str(value))


def submit():
    page.locator('main button[type="submit"]').first.click()


with sync_playwright() as driver:
    browser = driver.chromium.launch(channel="chrome")
    page = browser.new_page(base_url="http://127.0.0.1:8000",
                            viewport={"width": 1200, "height": 700})
    snap("register", "/accounts/register/")
    fill(username="demo_chef", display_name="Никита", email="chef@example.org",
         password1=password, password2=password)
    submit()
    assert page.url.endswith("/registered/")
    snap("registered")
    snap("login", "/experiments/")
    assert "/login/?next=" in page.url
    fill(username="demo_chef", password=password)
    submit()
    snap("create", "/experiments/create/")
    page.locator('select[name="recipe"]').select_option("1")
    fill(change_description="Уменьшил количество сахара", temperature=180,
         duration_minutes=25, experiment_date="2026-10-10", taste_score=9)
    submit()
    page.wait_for_url("**/experiments/*/")
    detail = page.url
    assert not detail.endswith("/create/")
    snap("detail")
    snap("edit", detail + "edit/")
    for change in ["Корица", "Ваниль", "Какао", "Мёд", "Орехи"]:
        page.goto("/experiments/create/")
        page.locator('select[name="recipe"]').select_option("1")
        fill(change_description=change, temperature=170, duration_minutes=25,
             experiment_date="2026-10-10", taste_score=8)
        submit()
        assert not page.url.endswith("/create/")
    snap("home", "/")
    snap("journal", "/experiments/?status=active&sort=score")
    page.get_by_text("Вперёд →").click()
    assert "page=2" in page.url and "sort=score" in page.url
    snap("next")
    page.goto("/accounts/profile/")
    fill(display_name="Никита Калугин")
    submit()
    snap("profile")
    snap("change", "/accounts/password_change/")
    page.get_by_text("Выйти", exact=True).click()
    snap("guest")
    snap("reset", "/accounts/password_reset/")
    fill(email="chef@example.org")
    submit()
    assert list(Path("sent_emails").glob("*.log"))
    snap("sent")
    snap("mail", Path("sent_emails").resolve().as_uri() + "/")
    page.goto("/accounts/login/")
    fill(username="demo_admin", password=password)
    submit()
    assert page.goto(detail).status == 404
    snap("foreign")
    snap("group", f"/admin/auth/group/{group.pk}/change/")
    page.goto("/admin/web_experiments/experiment/")
    snap("owners")
    browser.close()
