"""Capture an animated Autumn README GIF preview directly from the built PixiJS pet-garden.

Renders genuine live frames (all three enlarged LuizMelo CC0 cats visibly walking,
falling autumn leaves, parallax forest layers) at 12 FPS for ~4.5 seconds, then
optimizes into a seamless looping GIF under 1 MB.

Output: assets/generated/pet-garden-preview.gif
"""

from __future__ import annotations

import functools
import http.server
import io
import socketserver
import threading
import time
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content

GIF_W = 576
GIF_H = 324
FPS = 12
DURATION_S = 4.5
FRAME_COUNT = int(round(FPS * DURATION_S))  # 54 frames
FRAME_MS = int(round(1000 / FPS))  # ~83 ms


def _build_overlay(width: int, height: int, tokens: dict[str, str], garden_cfg: dict) -> Image.Image:
    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    slate = hex_to_rgb(tokens["warm_slate"])
    paper = hex_to_rgb(tokens["warm_paper"])
    stone = hex_to_rgb(tokens["muted_stone"])
    persimmon = hex_to_rgb(tokens["persimmon"])

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Subtle top title strip
    od.rectangle((0, 0, width, 32), fill=(*obsidian, 185))
    od.rectangle((0, 0, width - 1, height - 1), outline=(*slate, 255), width=2)

    try:
        font_hd = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 11)
        font_sm = ImageFont.truetype("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Bold.otf", 9)
    except OSError:
        font_hd = font_sm = ImageFont.load_default()

    od.ellipse((12, 12, 20, 20), fill=(*persimmon, 255))
    od.text((28, 10), garden_cfg["title"], fill=(*paper, 255), font=font_hd)
    od.text((168, 11), f"·  {garden_cfg['subtitle']}", fill=(*stone, 255), font=font_sm)

    # Persimmon CTA badge top-right inside header strip so all 3 cats stay 100% unobstructed
    cta = garden_cfg["cta"]
    cb = od.textbbox((0, 0), cta, font=font_sm)
    pw = (cb[2] - cb[0]) + 18
    ph = 20
    px = width - pw - 8
    py = 6
    od.rectangle((px, py, px + pw, py + ph), fill=(*persimmon, 245))
    od.text((px + 9, py + 5), cta, fill=(*obsidian, 255), font=font_sm)
    return overlay


def generate_garden_preview() -> Path:
    """Capture animated frames from pet-garden/dist/?weather=autumn and save optimized GIF."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    garden_cfg = content["footer"]["pet_garden"]
    dist_dir = ROOT / garden_cfg["app_dir"] / "dist"
    out_path = ASSETS_GENERATED / garden_cfg["preview_image"].split("/")[-1]

    if not (dist_dir / "index.html").is_file():
        raise FileNotFoundError(
            f"Missing Vite build output: {dist_dir}/index.html — run `npm run build` inside pet-garden/"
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

    raw_frames: list[Image.Image] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]
            )
            context = browser.new_context(
                viewport={"width": 768, "height": 480},
                device_scale_factor=1,
                reduced_motion="no-preference",
            )
            page = context.new_page()
            page.goto(f"http://127.0.0.1:{port}/index.html?weather=autumn", wait_until="networkidle")
            page.wait_for_timeout(450)
            canvas = page.locator("#stage canvas")

            # Capture genuine animation frames paced at ~12 FPS
            target_interval = 1.0 / FPS
            for _ in range(FRAME_COUNT):
                t0 = time.monotonic()
                png_bytes = canvas.screenshot(type="png")
                with Image.open(io.BytesIO(png_bytes)) as im:
                    frame = im.convert("RGBA").resize((GIF_W, GIF_H), Image.Resampling.NEAREST)
                    raw_frames.append(frame)
                elapsed = time.monotonic() - t0
                if elapsed < target_interval:
                    time.sleep(target_interval - elapsed)
            browser.close()
    finally:
        httpd.shutdown()

    overlay = _build_overlay(GIF_W, GIF_H, tokens, garden_cfg)

    # Create a subtle 4-frame tail crossfade back to frame 0 for a smooth seamless loop
    loop_count = len(raw_frames)
    fade_n = 4
    composited: list[Image.Image] = []
    for i, fr in enumerate(raw_frames):
        if i >= loop_count - fade_n:
            alpha = (i - (loop_count - fade_n) + 1) / (fade_n + 1)
            blended = Image.blend(fr, raw_frames[i - (loop_count - fade_n)], alpha)
        else:
            blended = fr
        composited.append(Image.alpha_composite(blended, overlay).convert("RGB"))

    # Quantize with a shared 64-color adaptive palette (crisp pixels, small file size)
    def encode_gif(colors: int) -> bytes:
        sample = Image.new("RGB", (GIF_W, GIF_H * 4))
        idxs = [0, len(composited) // 3, (2 * len(composited)) // 3, len(composited) - 1]
        for row, idx in enumerate(idxs):
            sample.paste(composited[idx], (0, row * GIF_H))
        pal_img = sample.quantize(colors=colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        p_frames = [
            f.quantize(palette=pal_img, dither=Image.Dither.NONE)
            for f in composited
        ]
        buf = io.BytesIO()
        p_frames[0].save(
            buf,
            format="GIF",
            save_all=True,
            append_images=p_frames[1:],
            duration=FRAME_MS,
            loop=0,
            optimize=True,
            disposal=1,
        )
        return buf.getvalue()

    gif_bytes = encode_gif(64)
    if len(gif_bytes) > 980_000:
        gif_bytes = encode_gif(48)
    if len(gif_bytes) > 980_000:
        gif_bytes = encode_gif(32)

    out_path.write_bytes(gif_bytes)
    return out_path


if __name__ == "__main__":
    out = generate_garden_preview()
    print(f"Generated: {out.relative_to(ROOT)} ({out.stat().st_size // 1024} KB)")
