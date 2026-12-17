"""Capture actual terminal checks of the two revisions in an isolated CI job."""

import os
import subprocess
import time
from base64 import b64encode
from io import BytesIO
from pathlib import Path

from PIL import ImageGrab


def capture(version, directory):
    marker = Path.cwd() / f"complete-{version}"
    cmd = (
        "set -ex; python manage.py check; python -m pytest -q; "
        'touch "$MARKER"; sleep 15'
    )
    terminal = subprocess.Popen(
        ["xterm", "-geometry", "86x10+0+0", "-fa", "DejaVu Sans Mono",
         "-fs", "14", "-e", "bash", "-c", cmd],
        cwd=directory, env={**os.environ, "MARKER": str(marker)},
    )
    try:
        for _ in range(75):
            if terminal.poll() is not None:
                raise RuntimeError("Terminal exited before completing checks")
            if marker.exists():
                time.sleep(0.5)
                image = ImageGrab.grab().crop((0, 0, 1040, 230))
                image.save(f"screenshots/terminal-{version}.png")
                buffer = BytesIO()
                image.save(buffer, "WEBP", lossless=True)
                print(f"preview-term{version} data:image/webp;base64," +
                      b64encode(buffer.getvalue()).decode())
                return
            time.sleep(1)
        raise TimeoutError("Terminal checks timed out")
    finally:
        terminal.terminate()
        terminal.wait(timeout=10)


if __name__ == "__main__":
    capture(13, "previous")
    capture(14, ".")
