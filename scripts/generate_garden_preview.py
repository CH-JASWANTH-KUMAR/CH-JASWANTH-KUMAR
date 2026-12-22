"""Capture the Autumn README preview directly from the built PixiJS pet-garden.

Adds subtle Risograph title and PLAY WITH THE KITTENS badge on top of the live
Autumn forest parallax scene with LuizMelo CC0 cat sprites and falling leaves.

Output: assets/generated/pet-garden-preview.png
"""

from __future__ import annotations

import functools
import http.server
import socketserver
import threading
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content


def generate_garden_preview() -> Path:
    """Capture pet-garden/dist/?weather=autumn and save assets/generated/pet-garden-preview.png."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    garden_cfg = content["footer"]["pet_garden"]
    dist_dir = ROOT / garden_cfg["app_dir"] / "dist"
    out_path = ASSETS_GENERATED / "pet-garden-preview.png"

    if not (dist_dir / "index.html").is_file():
        raise FileNotFoundError(f"Missing Vite build output: {dist_dir}/index.html — run `npm run build` inside pet-garden/")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(dist_dir))

    class QuietServer(socketserver.TCPServer):
        allow_reuse_address = True

        def handle_error(self, request, client_address) -> None:
            pass

    httpd = QuietServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
            )
            context = browser.new_context(viewport={"width": 768, "height": 480}, device_scale_factor=2)
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{port}/index.html?weather=autumn", wait_until="networkidle")
            page.wait_for_timeout(1100)
            canvas = page.locator("#stage canvas")
            canvas.screenshot(path=str(out_path))
            browser.close()
    finally:
        httpd.shutdown()

    # Composite subtle Risograph title + PLAY WITH THE KITTENS CTA onto the captured Autumn canvas
    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    slate = hex_to_rgb(tokens["warm_slate"])
    paper = hex_to_rgb(tokens["warm_paper"])
    stone = hex_to_rgb(tokens["muted_stone"])
    persimmon = hex_to_rgb(tokens["persimmon"])

    with Image.open(out_path) as raw:
        im = raw.convert("RGBA")
        # Resize cleanly to crisp 960x540 (16:9) for sharp lightweight README rendering
        im = im.resize((960, 540), Image.Resampling.NEAREST)
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)

        # Subtle dark top strip for crisp title readability
        od.rectangle((0, 0, im.width, 46), fill=(*obsidian, 175))
        od.rectangle((0, 0, im.width - 1, im.height - 1), outline=(*slate, 255), width=2)

        try:
            font_hd = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 16)
            font_sm = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 12)
        except OSError:
            font_hd = font_sm = ImageFont.load_default()

        # Persimmon registration dot + title
        od.ellipse((18, 17, 30, 29), fill=(*persimmon, 255))
        od.text((40, 14), garden_cfg["title"], fill=(*paper, 255), font=font_hd)
        od.text((238, 16), f"·  {garden_cfg['subtitle']}", fill=(*stone, 255), font=font_sm)

        # Subtle Persimmon CTA pill bottom-right
        cta = garden_cfg["cta"]
        cb = od.textbbox((0, 0), cta, font=font_sm)
        pw = (cb[2] - cb[0]) + 28
        ph = 30
        px = im.width - pw - 18
        py = im.height - ph - 16
        od.rectangle((px, py, px + pw, py + ph), fill=(*persimmon, 240))
        od.text((px + 14, py + 8), cta, fill=(*obsidian, 255), font=font_sm)

        composed = Image.alpha_composite(im, overlay).convert("RGB")
        composed.save(out_path, format="PNG", optimize=True)

    return out_path


if __name__ == "__main__":
    out = generate_garden_preview()
    print(f"Generated: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
