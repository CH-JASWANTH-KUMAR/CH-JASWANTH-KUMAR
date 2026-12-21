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

from PIL import Image, ImageEnhance, ImageOps
from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content

SRC_PHOTO = ROOT / "assets" / "source" / "ronaldo.jpeg"
OUT_PORTRAIT = ASSETS_GENERATED / "ronaldo-portrait.png"
OUT_CARD = ASSETS_GENERATED / "ronaldo-quote.png"


def generate_ronaldo_portrait(tokens: dict[str, str]) -> Path:
    """Create a tasteful, recognizable dark warm-toned derivative of assets/source/ronaldo.jpeg."""
    if not SRC_PHOTO.is_file():
        raise FileNotFoundError(f"Missing source Ronaldo photo: {SRC_PHOTO}")

    with Image.open(SRC_PHOTO) as raw:
        transposed = ImageOps.exif_transpose(raw)
        rgb = (transposed if transposed is not None else raw).convert("RGB")
        w, h = rgb.size
        # Vertical crop keeping "BELIEVE.", pointing arm, and "RONALDO 7" centered cleanly
        crop_top = int(h * 0.17)
        crop_bottom = int(h * 0.90)
        cropped = rgb.crop((0, crop_top, w, crop_bottom))
        # Resize cleanly for 2x portrait frame (224 x 288)
        target_w, target_h = 224, 288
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

    # Restrained Risograph warmth: gentle contrast & subtle Warm Obsidian lift, keeping CR7 natural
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
            # Subtle film warm shadow/highlight kiss (keeps jersey crimson & skin natural!)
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

    text = html.escape(quote["text"])
    author = html.escape(quote["author"])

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
    width: 960px; height: 184px; overflow: hidden;
    background: var(--obsidian); color: var(--paper);
  }}
  .sheet {{
    position: relative; width: 960px; height: 184px; padding: 20px 34px;
    background: var(--obsidian); border: 1px solid var(--slate);
    display: flex; align-items: center; gap: 36px;
  }}
  .crop {{ position: absolute; width: 9px; height: 9px; }}
  .tl {{ top: 7px; left: 7px; border-top: 1.5px solid var(--persimmon); border-left: 1.5px solid var(--persimmon); }}
  .tr {{ top: 7px; right: 7px; border-top: 1.5px solid var(--slate); border-right: 1.5px solid var(--slate); }}
  .bl {{ bottom: 7px; left: 7px; border-bottom: 1.5px solid var(--slate); border-left: 1.5px solid var(--slate); }}
  .br {{ bottom: 7px; right: 7px; border-bottom: 1.5px solid var(--persimmon); border-right: 1.5px solid var(--persimmon); }}
  .photo-stage {{
    position: relative; width: 112px; height: 142px; flex-shrink: 0;
  }}
  .offset {{
    position: absolute; top: 5px; left: 5px; width: 108px; height: 138px;
    background: var(--persimmon); opacity: 0.72;
  }}
  .frame {{
    position: relative; width: 108px; height: 138px;
    border: 1px solid var(--slate); background: var(--walnut); overflow: hidden;
  }}
  .frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
  .quote-col {{
    flex: 1; padding-left: 24px; border-left: 2px solid var(--persimmon);
    display: flex; flex-direction: column; justify-content: center;
  }}
  .eyebrow {{
    font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.14em;
    color: var(--stone); text-transform: uppercase; margin-bottom: 10px;
  }}
  .quote-text {{
    font-family: var(--font-serif); font-size: 21px; font-style: italic;
    line-height: 1.38; color: var(--paper); max-width: 680px; margin-bottom: 12px;
  }}
  .attrib {{
    font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.08em;
    color: var(--stone); text-transform: uppercase;
  }}
  .attrib strong {{ color: var(--paper); font-weight: 700; }}
  .attrib span {{ color: var(--persimmon); margin-right: 6px; }}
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
      <div class="eyebrow">06 / Principle</div>
      <p class="quote-text">&ldquo;{text}&rdquo;</p>
      <div class="attrib"><span>&mdash;</span><strong>{author}</strong> &nbsp;&middot;&nbsp; Vogue Portugal</div>
    </div>
  </div>
</body></html>"""

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=2)
        page = context.new_page()
        page.set_viewport_size({"width": 960, "height": 184})
        page.set_content(doc, wait_until="load")
        page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
        page.screenshot(path=str(OUT_CARD), type="png", omit_background=False)
        browser.close()

    return OUT_PORTRAIT, OUT_CARD


if __name__ == "__main__":
    port, card = generate_ronaldo_card()
    print(f"Generated: {port.relative_to(ROOT)} ({port.stat().st_size // 1024} KB)")
    print(f"Generated: {card.relative_to(ROOT)} ({card.stat().st_size // 1024} KB)")
