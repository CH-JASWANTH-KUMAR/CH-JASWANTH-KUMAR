"""Generate the subtle animated Experience Timeline GIF & Selected Works index mark.

Outputs:
  - assets/generated/experience-timeline.gif
  - assets/generated/works-index.gif

Only renders complete, verified timeline entries (`show_in_timeline=True` with non-empty role).
Zero null or em-dash placeholders are ever displayed publicly.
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


def visible_timeline_entries(content: dict[str, Any]) -> list[dict[str, Any]]:
    """Return only complete experience entries approved for the public timeline."""
    return [
        entry
        for entry in content["experience"]
        if entry.get("show_in_timeline", True) and entry.get("role") and entry.get("period")
    ]


def build_timeline_html(content: dict[str, Any], active_idx: int, progress: float) -> str:
    """Render one frame of the horizontal Risograph experience timeline."""
    tokens = get_tokens(content)
    exp = visible_timeline_entries(content)
    count = max(1, len(exp))
    half_col = 50.0 / count
    span = 100.0 - (half_col * 2.0)
    track_pct = max(0.0, min(1.0, progress)) * span

    milestone_cells = []
    for i, entry in enumerate(exp):
        is_active = i == active_idx
        step_pos = i / max(1, count - 1)
        is_reached = step_pos <= progress + 0.001
        logo_rel = entry.get("logo_path")
        if logo_rel and (ROOT / logo_rel).is_file():
            uri = file_to_data_uri(ROOT / logo_rel)
            logo_html = f'<img class="co-logo" src="{uri}" alt="{html.escape(entry["organization"])}">'
        else:
            logo_html = f'<span class="co-fallback">{html.escape(entry["organization"])}</span>'

        idx_str = f"{i + 1:02d}"
        idx_color = tokens["persimmon"] if is_active else (tokens["warm_paper"] if is_reached else tokens["muted_stone"])
        card_border = "rgba(232, 93, 63, 0.42)" if is_active else "transparent"
        card_bg = tokens["charcoal_walnut"] if is_active else "transparent"
        dot_class = "node active" if is_active else ("node reached" if is_reached else "node")

        milestone_cells.append(f"""
        <div class="milestone" style="border-color: {card_border}; background: {card_bg};">
          <div class="m-index" style="color: {idx_color};">{idx_str}</div>
          <div class="node-row"><span class="{dot_class}"></span></div>
          <div class="logo-slot">{logo_html}</div>
          <div class="m-org">{html.escape(entry["organization"])}</div>
          <div class="m-role">{html.escape(entry["role"])}</div>
          <div class="m-period">{html.escape(entry["period"])}</div>
        </div>""")

    # Small accompanying leadership row (FORGE Network when approved)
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
        lead_html = f'<div class="lead-bar"><span class="bar-label">Leadership</span><div class="lead-list">{items}</div></div>'

    # Compact communities strip (secondary visual weight)
    comms = [c for c in content.get("communities", []) if c.get("show_in_strip", True)]
    comm_items = "".join(
        f"""
        <div class="comm-item">
          <span class="comm-dot"></span>
          <span class="comm-name">{html.escape(c["name"])}</span>
          <span class="comm-sep">&middot;</span>
          <span class="comm-role">{html.escape(c["role"].replace("Technical Team Member", "Tech Member").replace("Core Team Member", "Core Team"))}</span>
        </div>"""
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
    width: 960px; height: 278px; overflow: hidden;
    background: var(--obsidian); color: var(--paper); font-family: var(--font-sans);
  }}
  .sheet {{
    position: relative; width: 960px; height: 278px; padding: 17px 30px 14px;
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
    padding-bottom: 10px; border-bottom: 1px solid var(--slate);
  }}
  .h-left {{ display: flex; align-items: center; gap: 10px; }}
  .sec-num {{ font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--persimmon); letter-spacing: 0.1em; }}
  .sec-title {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--paper); text-transform: uppercase; }}
  .sec-meta {{ font-family: var(--font-mono); font-size: 9.2px; letter-spacing: 0.12em; color: var(--stone); }}
  .timeline-wrap {{
    position: relative; flex: 1; display: grid; grid-template-columns: repeat({count}, 1fr);
    gap: 14px; align-items: stretch; padding: 10px 0 9px;
  }}
  .track-bg {{
    position: absolute; left: {half_col:.2f}%; width: {span:.2f}%; top: 37px; height: 1.5px;
    background: var(--slate); z-index: 1;
  }}
  .track-fill {{
    position: absolute; left: {half_col:.2f}%; width: {track_pct:.2f}%; top: 37px; height: 1.5px;
    background: var(--persimmon); z-index: 2;
  }}
  .milestone {{
    position: relative; z-index: 3; text-align: center;
    padding: 6px 12px 7px; border: 1px solid transparent; border-radius: 2px;
    display: flex; flex-direction: column; align-items: center;
  }}
  .m-index {{
    font-family: var(--font-mono); font-size: 10px; font-weight: 700;
    letter-spacing: 0.12em; margin-bottom: 6px;
  }}
  .node-row {{ height: 14px; display: flex; align-items: center; justify-content: center; margin-bottom: 9px; }}
  .node {{
    width: 8px; height: 8px; border-radius: 50%;
    background: var(--obsidian); border: 1.5px solid var(--slate);
  }}
  .node.reached {{ border-color: var(--persimmon); background: var(--walnut); }}
  .node.active {{
    width: 11px; height: 11px; background: var(--persimmon);
    border: 2px solid var(--paper);
  }}
  .logo-slot {{
    height: 28px; display: flex; align-items: center; justify-content: center; margin-bottom: 7px;
  }}
  .co-logo {{ max-height: 25px; max-width: 118px; width: auto; height: auto; display: block; }}
  .co-fallback {{ font-family: var(--font-serif); font-size: 15px; font-weight: 700; color: var(--paper); }}
  .m-org {{
    font-family: var(--font-serif); font-size: 15px; font-weight: 700; color: var(--paper);
    line-height: 1.15; margin-bottom: 2px;
  }}
  .m-role {{
    font-family: var(--font-mono); font-size: 8.8px; letter-spacing: 0.05em;
    color: var(--paper); text-transform: uppercase; opacity: 0.9;
  }}
  .m-period {{
    font-family: var(--font-mono); font-size: 8.4px; color: var(--stone); margin-top: 2px;
  }}
  .lead-bar {{
    border-top: 1px dashed var(--slate); padding: 7px 0 8px;
    display: flex; align-items: center; gap: 14px;
  }}
  .bar-label {{
    font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.14em; color: var(--stone);
    text-transform: uppercase; padding-right: 12px; border-right: 1px solid var(--slate); white-space: nowrap;
  }}
  .lead-list {{ display: flex; align-items: center; gap: 18px; font-size: 10px; color: var(--stone); }}
  .lead-item {{ display: inline-flex; align-items: center; gap: 6px; white-space: nowrap; }}
  .lead-item strong {{ color: var(--paper); font-weight: 600; }}
  .lead-dot {{ width: 5px; height: 5px; background: var(--persimmon); display: inline-block; }}
  .lead-date {{ font-family: var(--font-mono); font-size: 8.5px; color: var(--stone); }}
  .comm-bar {{
    border-top: 1px solid var(--slate); padding-top: 9px;
    display: flex; align-items: center; gap: 14px;
  }}
  .comm-list {{ display: flex; align-items: center; justify-content: space-between; gap: 12px; flex: 1; min-width: 0; }}
  .comm-item {{ display: flex; align-items: center; gap: 5px; white-space: nowrap; }}
  .comm-dot {{ width: 5px; height: 5px; background: var(--sage); display: inline-block; flex-shrink: 0; }}
  .comm-name {{ font-size: 9px; font-weight: 700; color: var(--paper); letter-spacing: 0.01em; }}
  .comm-sep {{ color: var(--slate); }}
  .comm-role {{ font-size: 8.5px; color: var(--stone); }}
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
      <span class="sec-meta">ENGINEERING JOURNEY &middot; 01 &rarr; {count:02d}</span>
    </div>
    <div class="timeline-wrap">
      <div class="track-bg"></div>
      <div class="track-fill"></div>
      {"".join(milestone_cells)}
    </div>
    {lead_html}
    <div class="comm-bar">
      <span class="bar-label">Communities</span>
      <div class="comm-list">{comm_items}</div>
    </div>
  </div>
</body></html>"""


def generate_timeline_gif() -> Path:
    """Build smooth, subtle looping assets/generated/experience-timeline.gif."""
    ensure_dirs()
    content = load_content()
    exp = visible_timeline_entries(content)
    count = max(1, len(exp))
    out_path = ASSETS_GENERATED / "experience-timeline.gif"

    keyframes: list[tuple[int, float, int]] = []
    for i in range(count):
        pos = i / max(1, count - 1)
        keyframes.append((i, pos, 1100 if i < count - 1 else 1800))
        if i < count - 1:
            mid = (i + 0.5) / max(1, count - 1)
            keyframes.append((i, mid, 200))

    frames: list[Image.Image] = []
    durations: list[int] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=1)
        page = context.new_page()
        page.set_viewport_size({"width": 960, "height": 278})
        for active_idx, prog, ms in keyframes:
            doc = build_timeline_html(content, active_idx, prog)
            page.set_content(doc, wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            png_bytes = page.screenshot(type="png")
            img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            frames.append(img)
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
