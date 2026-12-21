"""Generate the refined editorial Experience GIF & Selected Works registration mark.

Layout (two-tier executive editorial composition):
  - Top spotlight: Current role (Flashin Studio — Co-Founder · May 2026 – Present · 100K+ raised)
  - Connecting horizontal hairline with subtle sequential Persimmon reveal
  - 3-column band: Former Internships (Xentro, Webbheads, Out D Box Agency)
  - Compact Leadership line (FORGE Network) & Communities strip

All text, logos, dates, and highlights come strictly from content.json.
Every logo, name, role, and date remains 100% legible in every frame.
"""

from __future__ import annotations

import base64
import html
import io
import mimetypes
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content


def file_to_data_uri(path: Path) -> str:
    mime, _ = mimetypes.guess_type(path.name)
    if not mime:
        mime = "image/png"
    raw = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{raw}"


def logo_img_html(entry: dict[str, Any], cls: str = "co-logo") -> str:
    logo_rel = entry.get("logo_path")
    if logo_rel and (ROOT / logo_rel).is_file():
        return f'<img class="{cls}" src="{file_to_data_uri(ROOT / logo_rel)}" alt="{html.escape(entry["organization"])}">'
    return f'<span class="co-fallback">{html.escape(entry["organization"])}</span>'


def build_experience_html(content: dict[str, Any], stage: int) -> str:
    """Render one frame of the refined two-tier Experience editorial card.

    stage 0: Former internships hairline draws to col 1 (Xentro)
    stage 1: Hairline reaches col 2 (Webbheads)
    stage 2: Hairline reaches col 3 (Out D Box Agency)
    stage 3: Hairline & subtle accent settle on Flashin Studio (Current)
    stage 4: Calm complete composition (long hold)
    """
    tokens = get_tokens(content)
    exp = [e for e in content["experience"] if e.get("show_in_timeline", True)]
    current_items = [e for e in exp if e.get("status") == "current"]
    former_items = [e for e in exp if e.get("status") != "current"]

    current = current_items[0] if current_items else None
    cur_active = stage >= 3
    cur_border = tokens["persimmon"] if stage == 3 else (tokens["warm_slate"] if stage == 4 else tokens["warm_slate"])
    cur_rule_w = "100%" if cur_active else "0%"

    current_html = ""
    if current:
        hl = current.get("highlight")
        hl_html = f'<span class="hl-pill">{html.escape(hl)}</span>' if hl else ""
        current_html = f"""
        <div class="current-card" style="border-color: {cur_border};">
          <div class="cur-top-rule" style="width: {cur_rule_w};"></div>
          <div class="cur-left">
            <div class="cur-logo-box">{logo_img_html(current, "cur-logo")}</div>
            <div class="cur-text">
              <div class="cur-name-row">
                <span class="cur-org">{html.escape(current["organization"])}</span>
                <span class="cur-badge"><span class="live-dot"></span>CURRENT</span>
              </div>
              <div class="cur-role">{html.escape(current["role"])} <span class="sep">&middot;</span> {html.escape(current["period"])}</div>
            </div>
          </div>
          <div class="cur-right">{hl_html}</div>
        </div>"""

    # Progress line width across former 3-column strip (0%, 33%, 66%, 100%)
    prog_map = {0: 16.7, 1: 50.0, 2: 83.3, 3: 100.0, 4: 100.0}
    prog_pct = prog_map.get(stage, 100.0)

    former_cells = []
    for i, entry in enumerate(former_items):
        is_lit = stage == i
        is_reached = stage >= i
        accent_top = tokens["persimmon"] if is_lit else (tokens["warm_slate"] if not is_reached else "rgba(232, 93, 63, 0.45)")
        dot_bg = tokens["persimmon"] if is_lit else (tokens["charcoal_walnut"] if is_reached else tokens["warm_obsidian"])
        dot_ring = tokens["warm_paper"] if is_lit else (tokens["persimmon"] if is_reached else tokens["warm_slate"])
        lbl = html.escape(entry.get("label", "Former Intern"))
        former_cells.append(f"""
        <div class="former-cell" style="border-top-color: {accent_top};">
          <span class="cell-dot" style="background: {dot_bg}; border-color: {dot_ring};"></span>
          <div class="former-head">
            <div class="former-logo">{logo_img_html(entry, "f-logo")}</div>
            <div class="former-title">
              <div class="f-org">{html.escape(entry["organization"])}</div>
              <div class="f-lbl">{lbl}</div>
            </div>
          </div>
          <div class="f-role">{html.escape(entry["role"])}</div>
          <div class="f-period">{html.escape(entry["period"])}</div>
        </div>""")

    highlight_rows = [
        e for e in content.get("additional_experience", [])
        if e.get("show_in_highlight_row") and e.get("role") and e.get("period")
    ]
    lead_html = ""
    if highlight_rows:
        items = "".join(
            f'<span class="lead-item"><span class="lead-dot"></span>'
            f'<strong>{html.escape(r["organization"])}</strong>'
            f' &middot; {html.escape(r["role"])}'
            f' <span class="lead-date">({html.escape(r["period"])})</span></span>'
            for r in highlight_rows
        )
        lead_html = f'<div class="meta-bar"><span class="bar-label">Leadership</span><div class="bar-list">{items}</div></div>'

    comms = [c for c in content.get("communities", []) if c.get("show_in_strip", True)]
    comm_items = "".join(
        f'<span class="comm-item"><span class="comm-dot"></span>'
        f'<span class="comm-name">{html.escape(c["name"])}</span>'
        f'<span class="comm-sep">&middot;</span>'
        f'<span class="comm-role">{html.escape(c["role"].replace("Technical Team Member", "Tech Member").replace("Core Team Member", "Core Team"))}</span></span>'
        for c in comms
    )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  :root {{
    --obsidian: {tokens["warm_obsidian"]};
    --walnut: {tokens["charcoal_walnut"]};
    --slate: {tokens["warm_slate"]};
    --paper: {tokens["warm_paper"]};
    --stone: {tokens["muted_stone"]};
    --persimmon: {tokens["persimmon"]};
    --sage: {tokens["matcha_sage"]};
    --font-serif: "Bitstream Charter", "Caladea", "Liberation Serif", Georgia, serif;
    --font-sans: "Montserrat", "Open Sans", "Liberation Sans", sans-serif;
    --font-mono: "JetBrains Mono", "Liberation Mono", monospace;
  }}
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
    width: 960px; height: 282px; overflow: hidden;
    background: var(--obsidian); color: var(--paper); font-family: var(--font-sans);
  }}
  .sheet {{
    position: relative; width: 960px; height: 282px; padding: 17px 28px 14px;
    background: var(--obsidian); border: 1px solid var(--slate);
    display: flex; flex-direction: column;
  }}
  .crop {{ position: absolute; width: 9px; height: 9px; }}
  .tl {{ top: 7px; left: 7px; border-top: 1.5px solid var(--persimmon); border-left: 1.5px solid var(--persimmon); }}
  .tr {{ top: 7px; right: 7px; border-top: 1.5px solid var(--slate); border-right: 1.5px solid var(--slate); }}
  .bl {{ bottom: 7px; left: 7px; border-bottom: 1.5px solid var(--slate); border-left: 1.5px solid var(--slate); }}
  .br {{ bottom: 7px; right: 7px; border-bottom: 1.5px solid var(--persimmon); border-right: 1.5px solid var(--persimmon); }}
  .header {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 10px; border-bottom: 1px solid var(--slate); margin-bottom: 12px;
  }}
  .h-left {{ display: flex; align-items: center; gap: 10px; }}
  .sec-num {{ font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--persimmon); letter-spacing: 0.1em; }}
  .sec-title {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--paper); text-transform: uppercase; }}
  .sec-meta {{ font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.12em; color: var(--stone); }}

  /* Current Spotlight: Flashin Studio */
  .current-card {{
    position: relative; overflow: hidden;
    display: flex; align-items: center; justify-content: space-between;
    background: var(--walnut); border: 1px solid var(--slate);
    padding: 13px 20px; margin-bottom: 14px;
  }}
  .cur-top-rule {{
    position: absolute; top: 0; left: 0; height: 2px; background: var(--persimmon);
  }}
  .cur-left {{ display: flex; align-items: center; gap: 18px; }}
  .cur-logo-box {{
    width: 82px; height: 34px; display: flex; align-items: center; justify-content: center;
    padding-right: 16px; border-right: 1px solid var(--slate);
  }}
  .cur-logo {{ max-height: 30px; max-width: 66px; width: auto; height: auto; display: block; }}
  .cur-name-row {{ display: flex; align-items: center; gap: 10px; margin-bottom: 3px; }}
  .cur-org {{ font-family: var(--font-serif); font-size: 20px; font-weight: 700; color: var(--paper); line-height: 1; }}
  .cur-badge {{
    display: inline-flex; align-items: center; gap: 5px;
    font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.12em; font-weight: 700;
    color: var(--sage); border: 1px solid var(--sage); padding: 2px 7px;
  }}
  .live-dot {{ width: 5px; height: 5px; border-radius: 50%; background: var(--sage); }}
  .cur-role {{ font-family: var(--font-mono); font-size: 9.8px; color: var(--stone); letter-spacing: 0.04em; }}
  .sep {{ color: var(--slate); margin: 0 3px; }}
  .hl-pill {{
    font-family: var(--font-mono); font-size: 11px; font-weight: 700; letter-spacing: 0.08em;
    text-transform: uppercase; color: var(--obsidian); background: var(--persimmon);
    padding: 6px 12px;
  }}

  /* Former Internships 3-column band */
  .former-wrap {{ position: relative; margin-bottom: 10px; }}
  .prog-bg {{
    position: absolute; top: 0; left: 0; right: 0; height: 2px; background: var(--slate); z-index: 1;
  }}
  .prog-fill {{
    position: absolute; top: 0; left: 0; width: {prog_pct:.1f}%; height: 2px; background: var(--persimmon); z-index: 2;
  }}
  .former-grid {{
    display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;
  }}
  .former-cell {{
    position: relative; padding: 13px 14px 11px;
    background: var(--obsidian); border: 1px solid var(--slate); border-top: 2px solid var(--slate);
    z-index: 3;
  }}
  .cell-dot {{
    position: absolute; top: -5px; left: 14px; width: 8px; height: 8px;
    border-radius: 50%; border: 1.5px solid var(--slate);
  }}
  .former-head {{ display: flex; align-items: center; gap: 11px; margin-bottom: 7px; }}
  .former-logo {{
    width: 34px; height: 24px; display: flex; align-items: center; justify-content: center; flex-shrink: 0;
  }}
  .f-logo {{ max-height: 22px; max-width: 34px; width: auto; height: auto; display: block; }}
  .f-org {{ font-family: var(--font-serif); font-size: 15px; font-weight: 700; color: var(--paper); line-height: 1.1; }}
  .f-lbl {{ font-family: var(--font-mono); font-size: 7.8px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--stone); margin-top: 1px; }}
  .f-role {{ font-family: var(--font-mono); font-size: 9px; color: var(--paper); opacity: 0.9; margin-bottom: 2px; }}
  .f-period {{ font-family: var(--font-mono); font-size: 8.2px; color: var(--stone); }}

  /* Leadership & Communities compact strips */
  .meta-bar {{
    border-top: 1px dashed var(--slate); padding: 7px 0;
    display: flex; align-items: center; gap: 14px;
  }}
  .comm-bar {{
    border-top: 1px solid var(--slate); padding-top: 8px;
    display: flex; align-items: center; gap: 14px; margin-top: auto;
  }}
  .bar-label {{
    font-family: var(--font-mono); font-size: 8.2px; letter-spacing: 0.14em; color: var(--stone);
    text-transform: uppercase; width: 88px; flex-shrink: 0;
    padding-right: 10px; border-right: 1px solid var(--slate);
  }}
  .bar-list {{ display: flex; align-items: center; gap: 18px; font-size: 9.8px; color: var(--stone); }}
  .lead-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }}
  .lead-item strong {{ color: var(--paper); font-weight: 600; }}
  .lead-dot {{ width: 5px; height: 5px; background: var(--persimmon); display: inline-block; }}
  .lead-date {{ font-family: var(--font-mono); font-size: 8.4px; color: var(--stone); }}
  .comm-list {{ display: flex; align-items: center; justify-content: space-between; gap: 10px; flex: 1; }}
  .comm-item {{ display: flex; align-items: center; gap: 5px; white-space: nowrap; }}
  .comm-dot {{ width: 5px; height: 5px; background: var(--sage); display: inline-block; flex-shrink: 0; }}
  .comm-name {{ font-size: 8.8px; font-weight: 700; color: var(--paper); }}
  .comm-sep {{ color: var(--slate); }}
  .comm-role {{ font-size: 8.3px; color: var(--stone); }}
</style></head>
<body>
  <div class="sheet">
    <div class="crop tl"></div><div class="crop tr"></div>
    <div class="crop bl"></div><div class="crop br"></div>
    <div class="header">
      <div class="h-left">
        <span class="sec-num">02</span>
        <span class="sec-title">Experience &amp; Communities</span>
      </div>
      <span class="sec-meta">CURRENT ROLE &middot; FORMER INTERNSHIPS</span>
    </div>
    {current_html}
    <div class="former-wrap">
      <div class="prog-bg"></div>
      <div class="prog-fill"></div>
      <div class="former-grid">{"".join(former_cells)}</div>
    </div>
    {lead_html}
    <div class="comm-bar">
      <span class="bar-label">Communities</span>
      <div class="comm-list">{comm_items}</div>
    </div>
  </div>
</body></html>"""


def generate_timeline_gif() -> Path:
    """Build smooth, understated sequential-reveal Experience GIF."""
    ensure_dirs()
    content = load_content()
    out_path = ASSETS_GENERATED / "experience-timeline.gif"

    # Subtle sequential sweep: Xentro -> Webbheads -> Out D Box -> Flashin Studio spotlight -> long calm hold
    stages = [(0, 950), (1, 950), (2, 950), (3, 1200), (4, 3400)]

    frames: list[Image.Image] = []
    durations: list[int] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=1)
        page = context.new_page()
        page.set_viewport_size({"width": 960, "height": 282})
        for stage, ms in stages:
            doc = build_experience_html(content, stage)
            page.set_content(doc, wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            png_bytes = page.screenshot(type="png")
            frames.append(Image.open(io.BytesIO(png_bytes)).convert("RGB"))
            durations.append(ms)
        browser.close()

    base_pal = frames[-1].quantize(colors=48, method=Image.Quantize.MEDIANCUT)
    q_frames = [f.quantize(palette=base_pal, dither=Image.Dither.NONE) for f in frames]

    q_frames[0].save(
        out_path,
        format="GIF",
        save_all=True,
        append_images=q_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return out_path


def generate_works_index_gif() -> Path:
    """Build a subtle editorial registration-mark GIF for the Selected Works header."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    out_path = ASSETS_GENERATED / "works-index.gif"

    bg = hex_to_rgb(tokens["warm_obsidian"])
    slate = hex_to_rgb(tokens["warm_slate"])
    persimmon = hex_to_rgb(tokens["persimmon"])
    paper = hex_to_rgb(tokens["warm_paper"])

    size = 18
    frames: list[Image.Image] = []
    durations = [650, 260, 650, 260]
    for state in range(4):
        im = Image.new("RGB", (size, size), bg)
        d = ImageDraw.Draw(im)
        d.line((size // 2, 1, size // 2, 4), fill=slate, width=1)
        d.line((size // 2, size - 5, size // 2, size - 2), fill=slate, width=1)
        d.line((1, size // 2, 4, size // 2), fill=slate, width=1)
        d.line((size - 5, size // 2, size - 2, size // 2), fill=slate, width=1)
        if state == 0:
            d.ellipse((6, 6, 12, 12), fill=persimmon)
        elif state in (1, 3):
            d.ellipse((5, 5, 13, 13), outline=persimmon, width=1)
            d.ellipse((7, 7, 11, 11), fill=persimmon)
        else:
            d.ellipse((6, 6, 12, 12), fill=paper)
        frames.append(im)

    base_pal = frames[0].quantize(colors=16, method=Image.Quantize.MEDIANCUT)
    q_frames = [f.quantize(palette=base_pal, dither=Image.Dither.NONE) for f in frames]
    q_frames[0].save(
        out_path,
        format="GIF",
        save_all=True,
        append_images=q_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return out_path


if __name__ == "__main__":
    tl = generate_timeline_gif()
    wi = generate_works_index_gif()
    print(f"Generated: {tl.relative_to(ROOT)} ({tl.stat().st_size // 1024} KB)")
    print(f"Generated: {wi.relative_to(ROOT)} ({wi.stat().st_size // 1024} KB)")
