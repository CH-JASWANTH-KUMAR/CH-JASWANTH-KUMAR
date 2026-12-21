"""Capture the static README preview image directly from the live pet-garden Canvas.

Guarantees 100% identical original kitten sprites, grass, flowers, and mushrooms.
Output: assets/generated/pet-garden-preview.png
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs


def generate_garden_preview() -> Path:
    """Screenshot pet-garden/index.html?preview=1 at 2x DPI into assets/generated/."""
    ensure_dirs()
    out_path = ASSETS_GENERATED / "pet-garden-preview.png"
    garden_html = ROOT / "pet-garden" / "index.html"
    if not garden_html.is_file():
        raise FileNotFoundError(f"Missing pet garden app: {garden_html}")

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=2)
        page = context.new_page()
        page.set_viewport_size({"width": 482, "height": 198})
        page.goto(f"{garden_html.as_uri()}?preview=1", wait_until="load")
        page.screenshot(path=str(out_path), type="png", omit_background=False)
        browser.close()

    return out_path


if __name__ == "__main__":
    out = generate_garden_preview()
    print(f"Generated: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
