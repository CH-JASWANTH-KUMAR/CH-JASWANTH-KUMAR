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


def _balanced_wrap(text: str, max_width: int, font_size: int) -> tuple[list[str], int, int]:
    """Use Pillow textbbox to choose balanced 2-3 lines with zero clipping or orphan words."""
    quoted = f"\u201c{text}\u201d"
    probe = Image.new("RGB", (CARD_W, CARD_H))
    draw = ImageDraw.Draw(probe)
    font = _find_serif_font(font_size)

    def width_of(line: str) -> int:
        box = draw.textbbox((0, 0), line, font=font)
        return int(box[2] - box[0])

    words = quoted.split()
    # Try explicit balanced 3-line and 2-line splits first to avoid orphan words
    best_lines: list[str] | None = None
    best_score = 10**9

    for target_lines in (2, 3):
        if target_lines == 2:
            for i in range(2, len(words) - 2):
                lines = [" ".join(words[:i]), " ".join(words[i:])]
                widths = [width_of(ln) for ln in lines]
                if max(widths) <= max_width:
                    imbalance = max(widths) - min(widths)
                    if imbalance < best_score:
                        best_score = imbalance
                        best_lines = lines
        else:
            for i in range(2, len(words) - 4):
                for j in range(i + 2, len(words) - 2):
                    lines = [" ".join(words[:i]), " ".join(words[i:j]), " ".join(words[j:])]
                    widths = [width_of(ln) for ln in lines]
                    if max(widths) <= max_width:
                        imbalance = max(widths) - min(widths)
                        if imbalance < best_score:
                            best_score = imbalance
                            best_lines = lines
        if best_lines is not None:
            break

    if best_lines is None:
        best_lines = [quoted]

    line_widths = [width_of(ln) for ln in best_lines]
    box_h = draw.textbbox((0, 0), "Ag\u201c\u201d", font=font)
    line_h = int(box_h[3] - box_h[1])
    return best_lines, max(line_widths), line_h * len(best_lines)


def _pick_typography(text: str, max_width: int, max_height: int) -> tuple[int, list[str], int, int]:
    """Select the largest crisp serif size (26..34px) that fits comfortably in 2-3 balanced lines."""
    for size in range(32, 21, -1):
        lines, max_w, total_h = _balanced_wrap(text, max_width, size)
        if 2 <= len(lines) <= 3 and max_w <= max_width and total_h <= max_height:
            return size, lines, max_w, total_h
    lines, max_w, total_h = _balanced_wrap(text, max_width, 22)
    return 22, lines, max_w, total_h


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

    author = html.escape(quote["author"])
    attribution = html.escape((quote.get("attribution") or "").strip())
    attrib_suffix = f" &nbsp;&middot;&nbsp; {attribution}" if attribution else ""

    # Measure with Pillow textbbox and choose balanced 2-3 line break + optimal font size
    font_size, lines, max_line_w, est_h = _pick_typography(
        quote["text"], max_width=TEXT_COL_W - 24, max_height=116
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
    flex: 1; height: 146px; padding-left: 28px; padding-right: 10px;
    border-left: 2.5px solid var(--persimmon);
    display: flex; flex-direction: column; justify-content: center;
  }}
  .quote-text {{
    font-family: var(--font-serif); font-size: {font_size}px; font-style: italic;
    font-weight: 400; line-height: 1.28; letter-spacing: -0.005em;
    color: var(--paper); margin-bottom: 14px;
  }}
  .attrib {{
    font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.12em;
    color: var(--stone); text-transform: uppercase;
    display: flex; align-items: center; gap: 8px;
  }}
  .attrib .mark {{
    display: inline-block; width: 14px; height: 2px; background: var(--persimmon);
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
      <div class="attrib"><span class="mark"></span><strong>{author}</strong>{attrib_suffix}</div>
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
        f"       (typography: {font_size}px, {len(lines)} lines, max_w={max_line_w}px/{TEXT_COL_W - 24}px, est_h={est_h}px)"
    )
    return OUT_PORTRAIT, OUT_CARD


if __name__ == "__main__":
    port, card = generate_ronaldo_card()
    print(f"Generated: {port.relative_to(ROOT)} ({port.stat().st_size // 1024} KB)")
    print(f"Generated: {card.relative_to(ROOT)} ({card.stat().st_size // 1024} KB)")
