"""Capture a crisp static Autumn PNG README preview directly from the built PixiJS pet-garden.

Shows all three enlarged LuizMelo CC0 cats in natural, well-spaced poses on the
autumn forest floor with the Risograph header strip and PLAY THE LIVE GARDEN CTA.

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
    out_path = ASSETS_GENERATED / Path(garden_cfg["preview_image"]).name

    if not (dist_dir / "index.html").is_file():
        raise FileNotFoundError(
            f"Missing Vite build output: {dist_dir}/index.html - run `npm run build` inside pet-garden/"
        )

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
            context = browser.new_context(
                viewport={"width": 768, "height": 480},
                device_scale_factor=2,
                reduced_motion="no-preference",
            )
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{port}/index.html?weather=autumn", wait_until="networkidle")
            # Let cats separate into natural, well-spaced poses before snapshotting
            page.wait_for_timeout(450)
            canvas = page.locator("#stage canvas")
            canvas.screenshot(path=str(out_path))
            browser.close()
    finally:
        httpd.shutdown()

    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    slate = hex_to_rgb(tokens["warm_slate"])
    paper = hex_to_rgb(tokens["warm_paper"])
    stone = hex_to_rgb(tokens["muted_stone"])
    persimmon = hex_to_rgb(tokens["persimmon"])

    with Image.open(out_path) as raw:
        im = raw.convert("RGBA").resize((960, 540), Image.Resampling.NEAREST)
        overlay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)

        # Clean top header strip keeps all three cats 100% unobstructed on the grass
        od.rectangle((0, 0, im.width, 48), fill=(*obsidian, 190))
        od.rectangle((0, 0, im.width - 1, im.height - 1), outline=(*slate, 255), width=2)

        try:
            font_hd = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 16)
            font_sm = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 12)
        except OSError:
            font_hd = font_sm = ImageFont.load_default()

        od.ellipse((18, 18, 30, 30), fill=(*persimmon, 255))
        od.text((40, 15), garden_cfg["title"], fill=(*paper, 255), font=font_hd)
        od.text((238, 17), f"·  {garden_cfg['subtitle']}", fill=(*stone, 255), font=font_sm)

        # Persimmon CTA pill neatly inside header strip (top-right)
        cta = garden_cfg["cta"]
        cb = od.textbbox((0, 0), cta, font=font_sm)
        pw = (cb[2] - cb[0]) + 26
        ph = 28
        px = im.width - pw - 14
        py = 10
        od.rectangle((px, py, px + pw, py + ph), fill=(*persimmon, 245))
        od.text((px + 13, py + 7), cta, fill=(*obsidian, 255), font=font_sm)

        composed = Image.alpha_composite(im, overlay).convert("RGB")
        composed.save(out_path, format="PNG", optimize=True)

    return out_path


if __name__ == "__main__":
    out = generate_garden_preview()
    print(f"Generated: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
