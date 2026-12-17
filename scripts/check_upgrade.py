"""Capture the PR13 browser state before exercising the database upgrade."""

import time
from base64 import b64encode
from io import BytesIO

from PIL import Image, ImageGrab
from playwright.sync_api import sync_playwright


def preview(name, image):
    image.thumbnail((1080, 1300))
    buffer = BytesIO()
    image.save(buffer, "WEBP", quality=83)
    print(f"preview-{name} data:image/webp;base64," +
          b64encode(buffer.getvalue()).decode())


with sync_playwright() as driver:
    browser = driver.chromium.launch(
        channel="chrome", headless=False,
        args=["--window-size=1250,950", "--window-position=0,0"],
    )
    context = browser.new_context(base_url="http://127.0.0.1:8130",
                                  viewport={"width": 1200, "height": 800})
    for name, path in [
        ("home", "/"),
        ("journal", "/experiments/?sort=score"),
        ("next", "/experiments/?sort=score&page=2"),
        ("detail", "/experiments/1/"),
        ("create", "/experiments/create/"),
        ("edit", "/experiments/1/edit/"),
    ]:
        page = context.new_page()
        assert page.goto(path).status == 200
        print(name, page.title())
        preview("old" + name, Image.open(BytesIO(page.screenshot(full_page=True))))
    time.sleep(1)
    preview("tabs", ImageGrab.grab().crop((0, 0, 1240, 175)))
    browser.close()
