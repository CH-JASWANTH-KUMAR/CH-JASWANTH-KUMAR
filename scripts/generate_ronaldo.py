"""Generate the side-by-side editorial Cristiano Ronaldo quote card & photo derivative.

IMPORTANT: Never modifies or overwrites assets/source/ronaldo.jpeg.
Outputs:
  - assets/generated/ronaldo-portrait.png (tasteful warm Risograph crop/treatment)
  - assets/generated/ronaldo-quote.png    (compact side-by-side editorial quote card)
"""

from __future__ import annotations

import base64
import html
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont, ImageOps
from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content

SRC_PHOTO = ROOT / "assets" / "source" / "ronaldo.jpeg"
OUT_PORTRAIT = ASSETS_GENERATED / "ronaldo-portrait.png"
OUT_CARD = ASSETS_GENERATED / "ronaldo-quote.png"

CARD_W = 960
CARD_H = 196
TEXT_COL_W = 700
SERIF_FONT_CANDIDATES = (
    "/usr/share/fonts/bitstream-charter-fonts/CharterBT-Italic.otf",
    "/usr/share/fonts/google-crosextra-caladea-fonts/Caladea-Italic.ttf",
    "/usr/share/fonts/liberation-serif-fonts/LiberationSerif-Italic.ttf",
    "/usr/share/fonts/liberation-serif/LiberationSerif-Italic.ttf",
)


def _find_serif_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for path in SERIF_FONT_CANDIDATES:
        if Path(path).is_file():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _fit_quote_lines(text: str, max_width: int, max_height: int) -> tuple[int, list[str], int, int]:
    """Use Pillow textbbox to choose an elegant editorial serif size and clean line break."""
    probe = Image.new("RGB", (CARD_W, CARD_H))
    draw = ImageDraw.Draw(probe)
    words = text.split()

    def measure(size: int, lines: list[str]) -> tuple[int, int]:
        font = _find_serif_font(size)
        widths = [int(draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]) for ln in lines]
        bh_box = draw.textbbox((0, 0), "Ag", font=font)
        line_h = int(bh_box[3] - bh_box[1])
        return max(widths), int(line_h * len(lines) * 1.24)

    # Prefer a commanding single line for short quotes (if <= 42px fits cleanly)
    for size in range(42, 31, -1):
        w, h = measure(size, [text])
        if w <= max_width and h <= max_height:
            return size, [text], w, h

    # Otherwise choose balanced 2-line split
    for size in range(38, 22, -1):
        best_lines: list[str] | None = None
        best_imbalance = 10**9
        for i in range(2, len(words) - 1):
            lines = [" ".join(words[:i]), " ".join(words[i:])]
            font = _find_serif_font(size)
            ws = [int(draw.textbbox((0, 0), ln, font=font)[2] - draw.textbbox((0, 0), ln, font=font)[0]) for ln in lines]
            if max(ws) <= max_width:
                imb = abs(ws[0] - ws[1])
                if imb < best_imbalance:
                    best_imbalance = imb
                    best_lines = lines
        if best_lines is not None:
            w, h = measure(size, best_lines)
            if h <= max_height:
                return size, best_lines, w, h

    w, h = measure(24, [text])
    return 24, [text], w, h


def generate_ronaldo_portrait(tokens: dict[str, str]) -> Path:
    """Create a tasteful, recognizable dark warm-toned derivative of assets/source/ronaldo.jpeg."""
    if not SRC_PHOTO.is_file():
        raise FileNotFoundError(f"Missing source Ronaldo photo: {SRC_PHOTO}")

    with Image.open(SRC_PHOTO) as raw:
        transposed = ImageOps.exif_transpose(raw)
        rgb = (transposed if transposed is not None else raw).convert("RGB")
        w, h = rgb.size
        crop_top = int(h * 0.17)
        crop_bottom = int(h * 0.90)
        cropped = rgb.crop((0, crop_top, w, crop_bottom))
        target_w, target_h = 228, 296
        cw, ch = cropped.size
        target_ratio = target_w / target_h
        cur_ratio = cw / ch
        if cur_ratio > target_ratio:
            nw = int(round(ch * target_ratio))
            left = (cw - nw) // 2
            cropped = cropped.crop((left, 0, left + nw, ch))
        else:
            nh = int(round(cw / target_ratio))
            top = int(round((ch - nh) * 0.42))
            cropped = cropped.crop((0, top, cw, top + nh))
        resized = cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)

    warmed = ImageEnhance.Contrast(resized).enhance(1.06)
    warmed = ImageEnhance.Color(warmed).enhance(0.88)
    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    paper = hex_to_rgb(tokens["warm_paper"])

    px = warmed.load()
    assert px is not None
    for y in range(warmed.height):
        for x in range(warmed.width):
            val = px[x, y]
            if not isinstance(val, tuple):
                continue
            r, g, b = val
            r = int(min(255, max(0, r * 0.94 + obsidian[0] * 0.04 + paper[0] * 0.02)))
            g = int(min(255, max(0, g * 0.93 + obsidian[1] * 0.05 + paper[1] * 0.01)))
            b = int(min(255, max(0, b * 0.90 + obsidian[2] * 0.07)))
            px[x, y] = (r, g, b)

    warmed.save(OUT_PORTRAIT, format="PNG", optimize=True)
    return OUT_PORTRAIT


def generate_ronaldo_card() -> tuple[Path, Path]:
    """Build the compact side-by-side editorial Ronaldo photo + quote PNG card."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    quote = content["footer"]["quote"]

    portrait = generate_ronaldo_portrait(tokens)
    uri = "data:image/png;base64," + base64.b64encode(portrait.read_bytes()).decode("ascii")

    raw_text = quote["text"].strip()
    author = html.escape(quote["author"].strip())

    # Fit editorial serif size via Pillow textbbox (no em dash, no extra quote text)
    font_size, lines, max_line_w, est_h = _fit_quote_lines(
        raw_text, max_width=TEXT_COL_W - 24, max_height=110
    )
    quote_html = "<br>".join(html.escape(ln) for ln in lines)

    doc = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  :root {{
    --obsidian: {tokens["warm_obsidian"]};
    --walnut: {tokens["charcoal_walnut"]};
    --slate: {tokens["warm_slate"]};
    --paper: {tokens["warm_paper"]};
    --stone: {tokens["muted_stone"]};
    --persimmon: {tokens["persimmon"]};
    --font-serif: "Bitstream Charter", "Caladea", "Liberation Serif", Georgia, serif;
    --font-mono: "JetBrains Mono", "Liberation Mono", monospace;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {CARD_W}px; height: {CARD_H}px; overflow: hidden;
    background: var(--obsidian); color: var(--paper);
  }}
  .sheet {{
    position: relative; width: {CARD_W}px; height: {CARD_H}px; padding: 20px 36px;
    background: var(--obsidian); border: 1px solid var(--slate);
    display: flex; align-items: center; gap: 38px;
  }}
  .crop {{ position: absolute; width: 10px; height: 10px; }}
  .tl {{ top: 8px; left: 8px; border-top: 1.5px solid var(--persimmon); border-left: 1.5px solid var(--persimmon); }}
  .tr {{ top: 8px; right: 8px; border-top: 1.5px solid var(--slate); border-right: 1.5px solid var(--slate); }}
  .bl {{ bottom: 8px; left: 8px; border-bottom: 1.5px solid var(--slate); border-left: 1.5px solid var(--slate); }}
  .br {{ bottom: 8px; right: 8px; border-bottom: 1.5px solid var(--persimmon); border-right: 1.5px solid var(--persimmon); }}
  .photo-stage {{
    position: relative; width: 118px; height: 150px; flex-shrink: 0;
  }}
  .offset {{
    position: absolute; top: 5px; left: 5px; width: 114px; height: 146px;
    background: var(--persimmon); opacity: 0.72;
  }}
  .frame {{
    position: relative; width: 114px; height: 146px;
    border: 1px solid var(--slate); background: var(--walnut); overflow: hidden;
  }}
  .frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .quote-col {{
    flex: 1; height: 146px; padding-left: 28px; padding-right: 12px;
    border-left: 2.5px solid var(--persimmon);
    display: flex; flex-direction: column; justify-content: center;
  }}
  .quote-text {{
    font-family: var(--font-serif); font-size: {font_size}px; font-style: italic;
    font-weight: 400; line-height: 1.24; letter-spacing: -0.01em;
    color: var(--paper); margin-bottom: 16px;
  }}
  .attrib {{
    font-family: var(--font-mono); font-size: 11px; letter-spacing: 0.14em;
    color: var(--stone); text-transform: uppercase;
  }}
  .attrib strong {{ color: var(--paper); font-weight: 700; }}
</style></head>
<body>
  <div class="sheet">
    <div class="crop tl"></div><div class="crop tr"></div>
    <div class="crop bl"></div><div class="crop br"></div>
    <div class="photo-stage">
      <div class="offset"></div>
      <div class="frame"><img src="{uri}" alt="Cristiano Ronaldo"></div>
    </div>
    <div class="quote-col">
      <p class="quote-text">{quote_html}</p>
      <p class="attrib"><strong>{author}</strong></p>
    </div>
  </div>
</body></html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=2)
        page = context.new_page()
        page.set_viewport_size({"width": CARD_W, "height": CARD_H})
        page.set_content(doc, wait_until="load")
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.screenshot(path=str(OUT_CARD), type="png", omit_background=False)
        browser.close()

    print(
        f"       (typography: {font_size}px, {len(lines)} line(s), max_w={max_line_w}px/{TEXT_COL_W - 24}px, est_h={est_h}px)"
    )
    return OUT_PORTRAIT, OUT_CARD


if __name__ == "__main__":
    port, card = generate_ronaldo_card()
    print(f"Generated: {port.relative_to(ROOT)} ({port.stat().st_size // 1024} KB)")
    print(f"Generated: {card.relative_to(ROOT)} ({card.stat().st_size // 1024} KB)")
