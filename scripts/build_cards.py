"""Render Risograph Studio editorial cards as crisp 2x PNG assets and snake SVG.

Reads all copy and design tokens strictly from content.json.
Uses local Playwright Chromium for exact print typography and SVG illustrations.
"""

from __future__ import annotations

import base64
import html
import mimetypes
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

from _theme import (
    ASSETS_GENERATED,
    PROJECT_SCREENSHOTS_DIR,
    PROJECTS_OUT,
    ROOT,
    ensure_dirs,
    load_content,
)


def file_to_data_uri(path: Path) -> str:
    """Encode a local image/SVG as a base64 data URI for reliable offline rendering."""
    mime, _ = mimetypes.guess_type(path.name)
    if not mime:
        mime = "application/octet-stream"
    if path.suffix.lower() == ".svg":
        mime = "image/svg+xml"
    raw = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{raw}"


def shared_css(tokens: dict[str, str]) -> str:
    """Core Risograph Studio CSS variables and print primitives."""
    return f"""
    :root {{
      --obsidian: {tokens["warm_obsidian"]};
      --walnut: {tokens["charcoal_walnut"]};
      --slate: {tokens["warm_slate"]};
      --paper: {tokens["warm_paper"]};
      --stone: {tokens["muted_stone"]};
      --persimmon: {tokens["persimmon"]};
      --sage: {tokens["matcha_sage"]};
      --gold: {tokens["ochre_gold"]};
      --font-serif: "Bitstream Charter", "Caladea", "Liberation Serif", Georgia, serif;
      --font-sans: "Montserrat", "Open Sans", "Liberation Sans", sans-serif;
      --font-mono: "JetBrains Mono", "Liberation Mono", monospace;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    html, body {{
      background: var(--obsidian);
      color: var(--paper);
      font-family: var(--font-sans);
      -webkit-font-smoothing: antialiased;
      overflow: hidden;
    }}
    .sheet {{
      position: relative;
      background: var(--obsidian);
      border: 1px solid var(--slate);
      overflow: hidden;
    }}
    .grain {{
      position: absolute;
      inset: 0;
      pointer-events: none;
      opacity: 0.04;
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='120' height='120' filter='url(%23n)' opacity='1'/%3E%3C/svg%3E");
      z-index: 20;
    }}
    .crop {{
      position: absolute;
      width: 10px;
      height: 10px;
      z-index: 30;
      pointer-events: none;
    }}
    .crop-tl {{ top: 8px; left: 8px; border-top: 1.5px solid var(--persimmon); border-left: 1.5px solid var(--persimmon); }}
    .crop-tr {{ top: 8px; right: 8px; border-top: 1.5px solid var(--slate); border-right: 1.5px solid var(--slate); }}
    .crop-bl {{ bottom: 8px; left: 8px; border-bottom: 1.5px solid var(--slate); border-left: 1.5px solid var(--slate); }}
    .crop-br {{ bottom: 8px; right: 8px; border-bottom: 1.5px solid var(--persimmon); border-right: 1.5px solid var(--persimmon); }}
    .mono {{ font-family: var(--font-mono); }}
    .serif {{ font-family: var(--font-serif); }}
    .dot-grid {{
      background-image: radial-gradient(var(--slate) 1px, transparent 1px);
      background-size: 10px 10px;
    }}
    """


def project_illustration(project_id: str, tokens: dict[str, str], wide: bool) -> str:
    """Return bespoke flat-ink Risograph SVG artwork unique to each flagship project."""
    p = tokens["persimmon"]
    s = tokens["matcha_sage"]
    w = tokens["warm_paper"]
    st = tokens["muted_stone"]
    sl = tokens["warm_slate"]
    ob = tokens["warm_obsidian"]
    cw = tokens["charcoal_walnut"]

    vw = 210 if wide else 156
    vh = 112

    if project_id == "merchantos":
        # Commerce ledger + stepped discount bars + Persimmon revenue optimization curve
        return f"""
        <svg viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="dots-m" width="7" height="7" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" fill="{sl}" />
            </pattern>
          </defs>
          <rect x="6" y="10" width="{vw - 12}" height="{vh - 18}" fill="url(#dots-m)" opacity="0.65"/>
          <!-- Offset ledger plate (Risograph misregistration) -->
          <rect x="26" y="16" width="136" height="82" rx="2" fill="{p}" opacity="0.24"/>
          <rect x="20" y="12" width="136" height="82" rx="2" fill="{cw}" stroke="{w}" stroke-width="1.2"/>
          <!-- Ledger header ticks -->
          <line x1="30" y1="26" x2="88" y2="26" stroke="{w}" stroke-width="2"/>
          <circle cx="142" cy="26" r="3" fill="{p}"/>
          <line x1="30" y1="34" x2="146" y2="34" stroke="{sl}" stroke-width="1"/>
          <!-- Stepped bar chart -->
          <rect x="34" y="66" width="14" height="18" fill="{sl}"/>
          <rect x="54" y="57" width="14" height="27" fill="{st}" opacity="0.7"/>
          <rect x="74" y="61" width="14" height="23" fill="{sl}"/>
          <rect x="94" y="49" width="14" height="35" fill="{w}" opacity="0.85"/>
          <rect x="114" y="41" width="14" height="43" fill="{p}"/>
          <!-- Autonomous decision curve -->
          <path d="M 32 64 C 52 60, 62 48, 82 52 C 102 56, 114 38, 142 36" fill="none" stroke="{p}" stroke-width="2"/>
          <circle cx="142" cy="36" r="4" fill="{ob}" stroke="{p}" stroke-width="2"/>
          <!-- Receipt tag -->
          <rect x="166" y="34" width="32" height="50" rx="2" fill="{cw}" stroke="{sl}" stroke-width="1.2"/>
          <line x1="173" y1="46" x2="191" y2="46" stroke="{st}" stroke-width="1.4"/>
          <line x1="173" y1="54" x2="188" y2="54" stroke="{st}" stroke-width="1.4"/>
          <line x1="173" y1="62" x2="190" y2="62" stroke="{p}" stroke-width="1.6"/>
          <line x1="173" y1="74" x2="186" y2="74" stroke="{sl}" stroke-width="1.4"/>
          <!-- Registration cross -->
          <line x1="174" y1="20" x2="184" y2="20" stroke="{p}" stroke-width="1.2"/>
          <line x1="179" y1="15" x2="179" y2="25" stroke="{p}" stroke-width="1.2"/>
        </svg>"""

    if project_id == "agentkavach":
        # Concentric armored shield ("kavach") + guardrail rings + intercepted node
        cx, cy = vw // 2, vh // 2 + 2
        return f"""
        <svg viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="dots-k" width="7" height="7" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" fill="{sl}" />
            </pattern>
          </defs>
          <rect x="4" y="8" width="{vw - 8}" height="{vh - 16}" fill="url(#dots-k)" opacity="0.6"/>
          <!-- Outer radar/policy ring -->
          <circle cx="{cx}" cy="{cy}" r="43" fill="none" stroke="{sl}" stroke-width="1.2" stroke-dasharray="5 4"/>
          <circle cx="{cx}" cy="{cy}" r="33" fill="none" stroke="{s}" stroke-width="1.2" opacity="0.55"/>
          <!-- Offset shield shadow -->
          <path d="M {cx + 5} {cy - 28} L {cx + 30} {cy - 18} L {cx + 26} {cy + 12} C {cx + 22} {cy + 25} {cx + 12} {cy + 33} {cx + 5} {cy + 36} C {cx - 2} {cy + 33} {cx - 12} {cy + 25} {cx - 16} {cy + 12} L {cx - 20} {cy - 18} Z"
                fill="{s}" opacity="0.22"/>
          <!-- Main shield -->
          <path d="M {cx} {cy - 31} L {cx + 25} {cy - 21} L {cx + 21} {cy + 9} C {cx + 17} {cy + 22} {cx + 7} {cy + 30} {cx} {cy + 33} C {cx - 7} {cy + 30} {cx - 17} {cy + 22} {cx - 21} {cy + 9} L {cx - 25} {cy - 21} Z"
                fill="{cw}" stroke="{w}" stroke-width="1.5"/>
          <!-- Inner guardrail chevron & protected agent core -->
          <path d="M {cx - 11} {cy - 1} L {cx - 3} {cy + 8} L {cx + 12} {cy - 10}" fill="none" stroke="{s}" stroke-width="2.5" stroke-linecap="square"/>
          <!-- Intercept boundary nodes -->
          <line x1="12" y1="{cy}" x2="{cx - 36}" y2="{cy}" stroke="{p}" stroke-width="1.5"/>
          <circle cx="14" cy="{cy}" r="3" fill="{p}"/>
          <line x1="{cx + 36}" y1="{cy}" x2="{vw - 12}" y2="{cy}" stroke="{s}" stroke-width="1.5"/>
          <circle cx="{vw - 14}" cy="{cy}" r="3" fill="{s}"/>
          <!-- Corner ticks -->
          <rect x="{cx - 2}" y="{cy - 45}" width="4" height="6" fill="{w}"/>
          <rect x="{cx - 2}" y="{cy + 39}" width="4" height="4" fill="{s}"/>
        </svg>"""

    if project_id == "memra":
        # Open bound memory book + flowing narrative threads + privacy dot
        return f"""
        <svg viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <pattern id="dots-mr" width="7" height="7" patternUnits="userSpaceOnUse">
              <circle cx="2" cy="2" r="1" fill="{sl}" />
            </pattern>
          </defs>
          <rect x="4" y="8" width="{vw - 8}" height="{vh - 16}" fill="url(#dots-mr)" opacity="0.6"/>
          <!-- Offset book ink plate -->
          <rect x="27" y="21" width="108" height="72" rx="2" fill="{s}" opacity="0.24"/>
          <!-- Left page -->
          <path d="M 22 18 H 76 V 88 H 22 Z" fill="{cw}" stroke="{w}" stroke-width="1.3"/>
          <!-- Right page -->
          <path d="M 76 18 H 130 V 88 H 76 Z" fill="{cw}" stroke="{w}" stroke-width="1.3"/>
          <!-- Spine & bookmark ribbon -->
          <line x1="76" y1="14" x2="76" y2="94" stroke="{p}" stroke-width="1.6"/>
          <path d="M 106 18 V 52 L 112 46 L 118 52 V 18 Z" fill="{p}"/>
          <!-- Narrative thread lines -->
          <line x1="32" y1="32" x2="66" y2="32" stroke="{w}" stroke-width="1.8"/>
          <line x1="32" y1="42" x2="62" y2="42" stroke="{st}" stroke-width="1.2"/>
          <line x1="32" y1="50" x2="66" y2="50" stroke="{st}" stroke-width="1.2"/>
          <line x1="32" y1="58" x2="54" y2="58" stroke="{s}" stroke-width="1.4"/>
          <line x1="32" y1="70" x2="66" y2="70" stroke="{sl}" stroke-width="1.2"/>
          <line x1="32" y1="78" x2="60" y2="78" stroke="{sl}" stroke-width="1.2"/>
          <!-- Right page memory nodes -->
          <circle cx="91" cy="36" r="5" fill="{s}" opacity="0.85"/>
          <line x1="86" y1="62" x2="120" y2="62" stroke="{w}" stroke-width="1.3"/>
          <line x1="86" y1="70" x2="114" y2="70" stroke="{st}" stroke-width="1.2"/>
          <line x1="86" y1="78" x2="118" y2="78" stroke="{sl}" stroke-width="1.2"/>
          <!-- Zero-storage privacy ring accent -->
          <circle cx="141" cy="84" r="6" fill="{ob}" stroke="{s}" stroke-width="1.4"/>
          <circle cx="141" cy="84" r="2" fill="{s}"/>
        </svg>"""

    # ResearchLens: architectural optical lens + structured paper stack + focal reticle
    return f"""
    <svg viewBox="0 0 {vw} {vh}" width="{vw}" height="{vh}" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <pattern id="dots-rl" width="7" height="7" patternUnits="userSpaceOnUse">
          <circle cx="2" cy="2" r="1" fill="{sl}" />
        </pattern>
      </defs>
      <rect x="6" y="10" width="{vw - 12}" height="{vh - 18}" fill="url(#dots-rl)" opacity="0.65"/>
      <!-- Stacked document index cards -->
      <rect x="26" y="26" width="112" height="68" rx="2" fill="{ob}" stroke="{sl}" stroke-width="1.2"/>
      <rect x="18" y="18" width="112" height="68" rx="2" fill="{cw}" stroke="{st}" stroke-width="1.2"/>
      <!-- Lines of structured literature -->
      <line x1="30" y1="32" x2="94" y2="32" stroke="{w}" stroke-width="2"/>
      <line x1="30" y1="42" x2="116" y2="42" stroke="{sl}" stroke-width="1.4"/>
      <line x1="30" y1="50" x2="108" y2="50" stroke="{sl}" stroke-width="1.4"/>
      <line x1="30" y1="58" x2="114" y2="58" stroke="{st}" stroke-width="1.4"/>
      <line x1="30" y1="68" x2="86" y2="68" stroke="{sl}" stroke-width="1.4"/>
      <!-- Citation cross-links -->
      <line x1="130" y1="42" x2="178" y2="28" stroke="{sl}" stroke-width="1" stroke-dasharray="3 3"/>
      <rect x="176" y="20" width="22" height="16" fill="{cw}" stroke="{st}" stroke-width="1"/>
      <line x1="181" y1="28" x2="193" y2="28" stroke="{p}" stroke-width="1.5"/>
      <!-- Optical lens ring with Persimmon misregistration -->
      <circle cx="114" cy="56" r="29" fill="{p}" opacity="0.20"/>
      <circle cx="109" cy="52" r="29" fill="{ob}" fill-opacity="0.58" stroke="{w}" stroke-width="2"/>
      <circle cx="109" cy="52" r="21" fill="none" stroke="{p}" stroke-width="1.3" stroke-dasharray="4 3"/>
      <!-- Reticle crosshairs inside lens -->
      <line x1="109" y1="38" x2="109" y2="66" stroke="{w}" stroke-width="1" opacity="0.7"/>
      <line x1="95" y1="52" x2="123" y2="52" stroke="{w}" stroke-width="1" opacity="0.7"/>
      <circle cx="109" cy="52" r="3.5" fill="{p}"/>
      <!-- Magnifier handle -->
      <line x1="130" y1="73" x2="152" y2="95" stroke="{w}" stroke-width="5" stroke-linecap="square"/>
      <line x1="130" y1="73" x2="152" y2="95" stroke="{p}" stroke-width="2" stroke-linecap="square"/>
    </svg>"""


def build_hero_html(content: dict[str, Any], portrait_uri: str) -> str:
    tokens = content["design_tokens"]
    profile = content["profile"]
    masthead = html.escape(profile["masthead_name"])
    full_name = html.escape(profile["full_name"])
    edition = html.escape(profile["edition_label"])
    designation = html.escape(profile["designation"])
    intro = html.escape(profile["intro"])
    inst = html.escape(profile["institution"])
    dept = html.escape(profile["department"])
    pillars = "".join(
        f'<span class="pillar">{html.escape(item)}</span>'
        for item in profile["focus_pillars"]
    )
    avail = profile.get("availability", {})
    avail_html = ""
    if avail.get("verified") and avail.get("show") and avail.get("label"):
        avail_html = (
            f'<span class="avail"><span class="avail-dot"></span>'
            f'{html.escape(avail["label"])}</span>'
        )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{shared_css(tokens)}
body {{ width: 960px; height: 392px; }}
.sheet {{ width: 960px; height: 392px; padding: 26px 34px 24px; display: flex; flex-direction: column; }}
.top-bar {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 12px; border-bottom: 1px solid var(--slate);
  font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.14em; color: var(--stone);
}}
.top-right {{ display: flex; align-items: center; gap: 8px; }}
.spot-dot {{ width: 7px; height: 7px; border-radius: 50%; background: var(--persimmon); display: inline-block; }}
.main {{
  flex: 1; display: grid; grid-template-columns: 1.52fr 1fr; gap: 36px; align-items: center; padding-top: 14px;
}}
.eyebrow {{
  font-family: var(--font-mono); font-size: 10.5px; letter-spacing: 0.14em;
  color: var(--persimmon); text-transform: uppercase; margin-bottom: 8px;
  display: flex; align-items: center; gap: 10px;
}}
.eyebrow::before {{
  content: ""; width: 22px; height: 2px; background: var(--persimmon); display: inline-block;
}}
.wordmark-wrap {{ position: relative; margin-bottom: 8px; line-height: 0.94; }}
.wordmark-echo {{
  position: absolute; top: 3px; left: 4px;
  font-family: var(--font-serif); font-size: 68px; font-weight: 700;
  letter-spacing: -0.02em; color: var(--persimmon); opacity: 0.40;
}}
.wordmark {{
  position: relative;
  font-family: var(--font-serif); font-size: 68px; font-weight: 700;
  letter-spacing: -0.02em; color: var(--paper);
}}
.designation {{
  font-size: 16px; font-weight: 600; color: var(--paper); letter-spacing: 0.01em; margin-bottom: 10px;
}}
.intro {{
  font-size: 13px; line-height: 1.6; color: var(--stone); max-width: 470px; margin-bottom: 20px;
}}
.meta-row {{
  display: flex; align-items: center; flex-wrap: wrap; gap: 8px; padding-top: 14px; border-top: 1px solid var(--slate);
}}
.pillar {{
  font-family: var(--font-mono); font-size: 10px; letter-spacing: 0.09em; text-transform: uppercase;
  padding: 5px 10px; border: 1px solid var(--slate); background: var(--walnut); color: var(--paper);
}}
.avail {{
  margin-left: auto; display: inline-flex; align-items: center; gap: 6px;
  font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.08em; text-transform: uppercase;
  padding: 5px 10px; border: 1px solid var(--sage); color: var(--sage);
}}
.avail-dot {{ width: 6px; height: 6px; border-radius: 50%; background: var(--sage); }}
.fullname {{
  font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.1em; color: var(--stone);
  margin-left: auto; text-transform: uppercase;
}}
.portrait-col {{ display: flex; flex-direction: column; align-items: flex-end; justify-content: center; }}
.portrait-stage {{ position: relative; width: 256px; height: 274px; }}
.plate-offset {{
  position: absolute; top: 9px; left: 9px; width: 247px; height: 265px;
  background: var(--persimmon);
}}
.halftone-strip {{
  position: absolute; top: -8px; left: -16px; width: 52px; height: 52px; opacity: 0.7;
}}
.portrait-frame {{
  position: relative; width: 247px; height: 265px;
  border: 1.5px solid var(--paper); overflow: hidden; background: var(--obsidian);
}}
.portrait-frame img {{ width: 100%; height: 100%; object-fit: cover; display: block; }}
.caption {{
  width: 256px; margin-top: 12px; display: flex; justify-content: space-between; align-items: center;
  font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.12em; color: var(--stone);
}}
.reg-bars {{ display: flex; gap: 3px; }}
.reg-bars i {{ display: block; width: 10px; height: 4px; }}
</style></head>
<body>
  <div class="sheet">
    <div class="grain"></div>
    <div class="crop crop-tl"></div><div class="crop crop-tr"></div>
    <div class="crop crop-bl"></div><div class="crop crop-br"></div>
    <div class="top-bar">
      <span>{edition}</span>
      <span class="top-right"><span class="spot-dot"></span>RISOGRAPH STUDIO · 01 / 05</span>
    </div>
    <div class="main">
      <div>
        <div class="eyebrow">{inst} · {dept}</div>
        <div class="wordmark-wrap">
          <div class="wordmark-echo" aria-hidden="true">{masthead}</div>
          <div class="wordmark">{masthead}</div>
        </div>
        <div class="designation">{designation}</div>
        <p class="intro">{intro}</p>
        <div class="meta-row">
          {pillars}
          {avail_html if avail_html else f'<span class="fullname">{full_name}</span>'}
        </div>
      </div>
      <div class="portrait-col">
        <div class="portrait-stage">
          <div class="halftone-strip dot-grid"></div>
          <div class="plate-offset"></div>
          <div class="portrait-frame">
            <img src="{portrait_uri}" alt="Risograph portrait of {full_name}">
          </div>
        </div>
        <div class="caption">
          <span>FIG. 01 · PORTRAIT</span>
          <span class="reg-bars">
            <i style="background: var(--paper)"></i>
            <i style="background: var(--persimmon)"></i>
            <i style="background: var(--sage)"></i>
          </span>
        </div>
      </div>
    </div>
  </div>
</body></html>"""


def render_logo_or_wordmark(entry: dict[str, Any], name_key: str = "organization") -> str:
    """Use uploaded monochrome logo if available, else crisp editorial typographic wordmark."""
    logo_rel = entry.get("logo_path")
    if logo_rel:
        logo_file = ROOT / logo_rel
        if logo_file.exists():
            uri = file_to_data_uri(logo_file)
            return f'<img class="mono-logo" src="{uri}" alt="{html.escape(entry[name_key])}">'
    label = html.escape(entry[name_key])
    return f'<span class="wordmark-org">{label}</span>'


def build_experience_html(content: dict[str, Any]) -> str:
    tokens = content["design_tokens"]
    exp_items = []
    for entry in content["experience"]:
        sub = f'<div class="exp-sub">{html.escape(entry["subtitle"])}</div>' if entry.get("subtitle") else ""
        period = html.escape(entry["period"]) if entry.get("period") else ""
        period_html = f'<span class="exp-idx">{period}</span>' if period else f'<span class="exp-idx">{html.escape(entry["index"])}</span>'
        exp_items.append(f"""
        <div class="exp-cell">
          <div class="exp-top">
            {period_html}
            <span class="exp-role">{html.escape(entry["role"])}</span>
          </div>
          <div class="org-box">{render_logo_or_wordmark(entry, "organization")}</div>
          {sub}
          <p class="exp-desc">{html.escape(entry["summary"])}</p>
        </div>""")

    comm_items = []
    for comm in content["communities"]:
        comm_items.append(f"""
        <div class="comm-item">
          <span class="comm-dot"></span>
          <span class="comm-name">{render_logo_or_wordmark(comm, "name")}</span>
          <span class="comm-sep">·</span>
          <span class="comm-role">{html.escape(comm["role"])}</span>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{shared_css(tokens)}
body {{ width: 960px; height: 248px; }}
.sheet {{ width: 960px; height: 248px; padding: 20px 30px 18px; display: flex; flex-direction: column; }}
.header {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 12px; border-bottom: 1px solid var(--slate);
}}
.header-left {{ display: flex; align-items: center; gap: 10px; }}
.sec-num {{ font-family: var(--font-mono); font-size: 11px; color: var(--persimmon); font-weight: 700; letter-spacing: 0.1em; }}
.sec-title {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--paper); text-transform: uppercase; }}
.sec-meta {{ font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.12em; color: var(--stone); }}
.exp-grid {{
  display: grid; grid-template-columns: repeat(4, 1fr); flex: 1; padding: 14px 0 12px;
}}
.exp-cell {{
  padding: 0 16px; border-right: 1px solid var(--slate); display: flex; flex-direction: column;
}}
.exp-cell:first-child {{ padding-left: 0; }}
.exp-cell:last-child {{ padding-right: 0; border-right: none; }}
.exp-top {{
  display: flex; align-items: center; gap: 7px; margin-bottom: 8px;
}}
.exp-idx {{ font-family: var(--font-mono); font-size: 9.5px; color: var(--persimmon); }}
.exp-role {{
  font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.06em; text-transform: uppercase;
  color: var(--stone);
}}
.org-box {{ min-height: 26px; display: flex; align-items: center; margin-bottom: 2px; }}
.wordmark-org {{
  font-family: var(--font-serif); font-size: 18px; font-weight: 700; color: var(--paper); letter-spacing: -0.01em;
  line-height: 1.1;
}}
.mono-logo {{ max-height: 22px; max-width: 140px; filter: grayscale(1) brightness(0) invert(0.95); }}
.exp-sub {{
  font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.06em; color: var(--sage);
  margin-bottom: 5px;
}}
.exp-desc {{ font-size: 10.5px; line-height: 1.48; color: var(--stone); margin-top: 4px; }}
.comm-bar {{
  border-top: 1px solid var(--slate); padding-top: 12px;
  display: flex; align-items: center; gap: 18px;
}}
.comm-label {{
  font-family: var(--font-mono); font-size: 9.5px; letter-spacing: 0.14em; color: var(--stone);
  text-transform: uppercase; padding-right: 14px; border-right: 1px solid var(--slate); white-space: nowrap;
}}
.comm-list {{ display: flex; align-items: center; gap: 26px; flex: 1; }}
.comm-item {{ display: flex; align-items: center; gap: 8px; white-space: nowrap; }}
.comm-dot {{ width: 6px; height: 6px; background: var(--sage); display: inline-block; flex-shrink: 0; }}
.comm-name {{ display: inline-flex; align-items: center; white-space: nowrap; }}
.comm-name .wordmark-org {{ font-family: var(--font-sans); font-size: 11.5px; font-weight: 700; letter-spacing: 0.04em; white-space: nowrap; }}
.comm-sep {{ color: var(--slate); }}
.comm-role {{ font-size: 10px; color: var(--stone); white-space: nowrap; }}
</style></head>
<body>
  <div class="sheet">
    <div class="grain"></div>
    <div class="crop crop-tl"></div><div class="crop crop-tr"></div>
    <div class="crop crop-bl"></div><div class="crop crop-br"></div>
    <div class="header">
      <div class="header-left">
        <span class="sec-num">02</span>
        <span class="sec-title">Experience &amp; Communities</span>
      </div>
      <span class="sec-meta">SELECTED ROLES &amp; STUDENT COMMUNITIES</span>
    </div>
    <div class="exp-grid">
      {"".join(exp_items)}
    </div>
    <div class="comm-bar">
      <span class="comm-label">Communities</span>
      <div class="comm-list">{"".join(comm_items)}</div>
    </div>
  </div>
</body></html>"""


def resolve_project_screenshot(project: dict[str, Any]) -> Path | None:
    """Return an uploaded project screenshot path if configured or auto-detected.

    Checks explicit `screenshot_path` in content.json first, then scans
    assets/source/project-screenshots/<project_id>.{png,jpg,jpeg,webp}.
    """
    explicit = project.get("screenshot_path")
    if explicit:
        candidate = ROOT / explicit
        if candidate.is_file():
            return candidate

    proj_id = project.get("id", "")
    if proj_id and PROJECT_SCREENSHOTS_DIR.is_dir():
        for ext in (".png", ".jpg", ".jpeg", ".webp"):
            candidate = PROJECT_SCREENSHOTS_DIR / f"{proj_id}{ext}"
            if candidate.is_file():
                return candidate
    return None


def build_project_html(project: dict[str, Any], tokens: dict[str, str], width: int, height: int) -> str:
    """Render a compact icon-led Risograph project bento card using vendored Iconoir SVGs.

    Contains strictly:
      1. Small editorial category number + Persimmon marker + link indicator
      2. One crisp 40x40 Iconoir outline icon beside the project title
      3. Concise description (<= 14 words)
      4. 2-3 Matcha Sage technology/domain labels
    """
    icon_rel = project.get("icon_path")
    if icon_rel and (ROOT / icon_rel).is_file():
        icon_markup = (ROOT / icon_rel).read_text(encoding="utf-8")
    else:
        icon_markup = ""

    link_label = html.escape(project.get("link_label", "REPO"))
    tags = "".join(
        f'<span class="tag">{html.escape(t)}</span>'
        for t in project.get("tech", [])[:3]
    )

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{shared_css(tokens)}
body {{ width: {width}px; height: {height}px; background: var(--obsidian); }}
.sheet {{
  width: {width}px; height: {height}px; padding: 18px 20px 17px;
  display: flex; flex-direction: column; justify-content: space-between;
  background: var(--walnut); border: 1px solid var(--slate);
}}
.card-head {{
  display: flex; justify-content: space-between; align-items: center;
  padding-bottom: 10px; border-bottom: 1px solid var(--slate);
  font-family: var(--font-mono); font-size: 9px; letter-spacing: 0.12em; text-transform: uppercase;
}}
.head-meta {{ display: flex; align-items: center; gap: 6px; }}
.cat-dot {{ width: 5px; height: 5px; background: var(--persimmon); display: inline-block; }}
.idx {{ color: var(--persimmon); font-weight: 700; }}
.cat {{ color: var(--stone); }}
.arrow {{
  font-family: var(--font-mono); font-size: 8.5px; color: var(--paper); letter-spacing: 0.08em;
  padding: 2px 6px; border: 1px solid var(--slate); background: var(--obsidian);
}}
.title-row {{
  display: flex; align-items: center; gap: 14px; margin: 14px 0 10px;
}}
.icon-slot {{
  width: 40px; height: 40px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
}}
.icon-slot svg {{ width: 38px; height: 38px; display: block; }}
.proj-name {{
  font-family: var(--font-serif); font-size: 24px; font-weight: 700;
  color: var(--paper); letter-spacing: -0.01em; line-height: 1.08;
}}
.proj-desc {{
  font-size: 11.8px; line-height: 1.48; color: var(--stone); margin-bottom: 12px;
  max-width: 96%;
}}
.tags {{ display: flex; flex-wrap: nowrap; gap: 6px; }}
.tag {{
  font-family: var(--font-mono); font-size: 8.8px; letter-spacing: 0.05em; white-space: nowrap;
  padding: 3.5px 8px; border: 1px solid var(--slate); background: var(--obsidian); color: var(--sage);
}}
</style></head>
<body>
  <div class="sheet">
    <div>
      <div class="card-head">
        <span class="head-meta">
          <span class="cat-dot"></span>
          <span class="idx">{html.escape(project["index"])}</span>
          <span class="cat">/ {html.escape(project["category"])}</span>
        </span>
        <span class="arrow">{link_label} ↗</span>
      </div>
      <div class="title-row">
        <div class="icon-slot">{icon_markup}</div>
        <h2 class="proj-name">{html.escape(project["name"])}</h2>
      </div>
      <p class="proj-desc">{html.escape(project["description"])}</p>
    </div>
    <div class="tags">{tags}</div>
  </div>
</body></html>"""


def build_credentials_html(content: dict[str, Any]) -> str:
    tokens = content["design_tokens"]
    rec_rows = []
    for item in content["recognition"]:
        date_badge = f'<span class="rec-date">{html.escape(item["date"])}</span>' if item.get("date") else ""
        rec_rows.append(f"""
        <div class="rec-item">
          <span class="rec-diamond"></span>
          <div class="rec-body">
            <div class="rec-title-row">
              <span class="rec-title">{html.escape(item["title"])}</span>
              {date_badge}
            </div>
            <div class="rec-detail">{html.escape(item["detail"])}</div>
          </div>
        </div>""")

    focus_rows = []
    for grp in content["engineering_focus"]:
        pills = "".join(
            f'<span class="skill">{html.escape(sk)}</span>' for sk in grp["skills"]
        )
        focus_rows.append(f"""
        <div class="focus-row">
          <div class="focus-head">
            <span class="focus-code">{html.escape(grp["code"])}</span>
            <span class="focus-name">{html.escape(grp["domain"])}</span>
          </div>
          <div class="skill-list">{pills}</div>
        </div>""")

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{shared_css(tokens)}
body {{ width: 960px; height: 320px; }}
.sheet {{ width: 960px; height: 320px; padding: 20px 30px; display: flex; flex-direction: column; }}
.spread {{
  flex: 1; display: grid; grid-template-columns: 0.88fr 1.28fr; gap: 0;
}}
.col-left {{ padding-right: 28px; border-right: 1px solid var(--slate); display: flex; flex-direction: column; }}
.col-right {{ padding-left: 28px; display: flex; flex-direction: column; }}
.col-head {{
  display: flex; align-items: center; justify-content: space-between;
  padding-bottom: 12px; border-bottom: 1px solid var(--slate); margin-bottom: 14px;
}}
.head-left {{ display: flex; align-items: center; gap: 9px; }}
.sec-num {{ font-family: var(--font-mono); font-size: 11px; font-weight: 700; color: var(--persimmon); letter-spacing: 0.1em; }}
.sec-title {{ font-size: 11.5px; font-weight: 700; letter-spacing: 0.14em; color: var(--paper); text-transform: uppercase; }}
.gold-tag {{
  font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.12em;
  color: var(--gold); border: 1px solid var(--gold); padding: 2px 6px; text-transform: uppercase;
}}
.sage-tag {{
  font-family: var(--font-mono); font-size: 8.5px; letter-spacing: 0.12em;
  color: var(--sage); border: 1px solid var(--sage); padding: 2px 6px; text-transform: uppercase;
}}
.rec-list {{ display: flex; flex-direction: column; gap: 15px; flex: 1; justify-content: center; }}
.rec-item {{ display: flex; align-items: flex-start; gap: 12px; }}
.rec-diamond {{
  width: 8px; height: 8px; background: var(--gold); transform: rotate(45deg);
  margin-top: 5px; flex-shrink: 0;
}}
.rec-body {{ flex: 1; }}
.rec-title-row {{ display: flex; align-items: baseline; justify-content: space-between; gap: 10px; }}
.rec-title {{ font-family: var(--font-serif); font-size: 16px; font-weight: 700; color: var(--paper); line-height: 1.2; }}
.rec-date {{ font-family: var(--font-mono); font-size: 10px; color: var(--gold); flex-shrink: 0; }}
.rec-detail {{ font-size: 11px; color: var(--stone); margin-top: 3px; line-height: 1.4; }}
.focus-list {{ display: flex; flex-direction: column; gap: 11px; flex: 1; justify-content: center; }}
.focus-row {{
  display: grid; grid-template-columns: 174px 1fr; align-items: center; gap: 10px;
  padding-bottom: 9px; border-bottom: 1px dashed var(--slate);
}}
.focus-row:last-child {{ border-bottom: none; padding-bottom: 0; }}
.focus-head {{ display: flex; align-items: center; gap: 8px; white-space: nowrap; }}
.focus-code {{
  font-family: var(--font-mono); font-size: 9px; font-weight: 700; color: var(--obsidian);
  background: var(--sage); padding: 3px 5px; letter-spacing: 0.06em;
}}
.focus-name {{ font-size: 10.6px; font-weight: 600; color: var(--paper); }}
.skill-list {{ display: flex; flex-wrap: wrap; gap: 5px; align-items: center; }}
.skill {{
  font-family: var(--font-mono); font-size: 8.4px; letter-spacing: 0.02em; white-space: nowrap;
  padding: 3px 6px; border: 1px solid var(--slate); background: var(--walnut); color: var(--paper);
}}
</style></head>
<body>
  <div class="sheet">
    <div class="grain"></div>
    <div class="crop crop-tl"></div><div class="crop crop-tr"></div>
    <div class="crop crop-bl"></div><div class="crop crop-br"></div>
    <div class="spread">
      <div class="col-left">
        <div class="col-head">
          <div class="head-left">
            <span class="sec-num">04</span>
            <span class="sec-title">Recognition</span>
          </div>
          <span class="gold-tag">Honors</span>
        </div>
        <div class="rec-list">{"".join(rec_rows)}</div>
      </div>
      <div class="col-right">
        <div class="col-head">
          <div class="head-left">
            <span class="sec-num" style="color: var(--sage);">//</span>
            <span class="sec-title">Engineering Focus</span>
          </div>
          <span class="sage-tag">Stack</span>
        </div>
        <div class="focus-list">{"".join(focus_rows)}</div>
      </div>
    </div>
  </div>
</body></html>"""


def write_preview_snake_svg(content: dict[str, Any]) -> Path:
    """Write a self-contained Risograph-themed contribution snake SVG placeholder.

    GitHub Actions (.github/workflows/contributions.yml) overwrites this with
    live contribution data using Platane/snk while preserving the exact palette.
    """
    tokens = content["design_tokens"]
    palette = content["footer"]["snake_palette"]
    dots = palette["color_dots"]
    snake = palette["color_snake"]
    out_path = ROOT / content["footer"]["snake_svg"]

    cols, rows = 44, 7
    cell, gap = 14, 4
    pad_x, pad_y = 22, 26
    width = pad_x * 2 + cols * cell + (cols - 1) * gap
    height = pad_y + rows * cell + (rows - 1) * gap + 26

    # Organic seeded preview intensity pattern (avoids mechanical diagonal stripes)
    import random
    rng = random.Random(2026)
    rects = []
    for r in range(rows):
        for c in range(cols):
            x = pad_x + c * (cell + gap)
            y = pad_y + r * (cell + gap)
            # Quiet/active week rhythm
            week_activity = 0.55 if (c // 3) % 4 == 1 else (0.9 if (c % 9) in (2, 3, 4) else 0.72)
            roll = rng.random() * week_activity
            if roll < 0.34:
                fill = dots[0]
            elif roll < 0.52:
                fill = dots[1]
            elif roll < 0.66:
                fill = dots[2]
            elif roll < 0.78:
                fill = dots[3]
            else:
                fill = dots[4]
            rects.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2.5" fill="{fill}"/>')

    # Connected Risograph snake gliding smoothly across the grid
    snake_cells = [
        (9, 4), (10, 4), (11, 4), (12, 4), (13, 4),
        (13, 3), (13, 2), (14, 2), (15, 2), (16, 2), (17, 2),
        (17, 3), (17, 4), (17, 5), (18, 5), (19, 5), (20, 5), (21, 5),
        (21, 4), (21, 3), (22, 3), (23, 3), (24, 3), (25, 3),
    ]
    pts = [
        f"{pad_x + sc * (cell + gap) + cell / 2:.1f},{pad_y + sr * (cell + gap) + cell / 2:.1f}"
        for sc, sr in snake_cells
    ]
    trail = [
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{tokens["warm_obsidian"]}" stroke-width="13" stroke-linecap="round" stroke-linejoin="round" opacity="0.88"/>',
        f'<polyline points="{" ".join(pts)}" fill="none" stroke="{snake}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
    ]
    # Snake head cap + Warm Paper eyes
    hx = pad_x + snake_cells[-1][0] * (cell + gap)
    hy = pad_y + snake_cells[-1][1] * (cell + gap)
    trail.append(f'<circle cx="{hx + cell / 2:.1f}" cy="{hy + cell / 2:.1f}" r="6" fill="{snake}" stroke="{tokens["warm_paper"]}" stroke-width="1"/>')
    trail.append(f'<circle cx="{hx + 9.2}" cy="{hy + 5.0}" r="1.4" fill="{tokens["warm_paper"]}"/>')
    trail.append(f'<circle cx="{hx + 9.2}" cy="{hy + 9.0}" r="1.4" fill="{tokens["warm_paper"]}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="Risograph contribution snake preview">
  <rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="4" fill="{tokens['warm_obsidian']}" stroke="{tokens['warm_slate']}" stroke-width="1"/>
  <text x="{pad_x}" y="17" font-family="monospace" font-size="9" letter-spacing="1.4" fill="{tokens['muted_stone']}">05 / CONTRIBUTION ACTIVITY · RISOGRAPH PALETTE</text>
  <text x="{width - pad_x}" y="17" text-anchor="end" font-family="monospace" font-size="8.5" letter-spacing="1" fill="{tokens['persimmon']}">AUTO-SYNCED VIA GITHUB ACTIONS</text>
  {"".join(rects)}
  {"".join(trail)}
  <text x="{pad_x}" y="{height - 9}" font-family="monospace" font-size="8" letter-spacing="0.8" fill="{tokens['muted_stone']}">Preview grid — live data populates on GitHub Actions run (.github/workflows/contributions.yml)</text>
</svg>
"""
    out_path.write_text(svg, encoding="utf-8")
    return out_path


def build_cards(regenerate_snake: bool = False) -> list[Path]:
    """Render all editorial card PNGs and ensure contribution-snake.svg exists."""
    ensure_dirs()
    content = load_content()
    tokens = content["design_tokens"]
    portrait_path = ROOT / content["profile"]["portrait"]["derivative_output"]
    if not portrait_path.exists():
        raise FileNotFoundError(
            f"Derived portrait not found at {portrait_path}. Run generate_portrait.py first."
        )
    portrait_uri = file_to_data_uri(portrait_path)

    jobs: list[tuple[Path, int, int, str]] = [
        (ASSETS_GENERATED / "hero.png", 960, 392, build_hero_html(content, portrait_uri)),
        (ASSETS_GENERATED / "credentials.png", 960, 320, build_credentials_html(content)),
    ]

    # Compact balanced 2x2 asymmetric Iconoir project bento (53%/47% row 1, 47%/53% row 2)
    dims = {
        "agentkavach": (504, 207),
        "chapterlens": (446, 198),
        "clubrelay": (446, 198),
        "pocketfit": (504, 207),
    }
    for proj in content["projects"]:
        pw, ph = dims.get(proj["id"], (474, 198))
        out = ROOT / proj["image"]
        jobs.append((out, pw, ph, build_project_html(proj, tokens, pw, ph)))

    outputs: list[Path] = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        context = browser.new_context(device_scale_factor=2)
        page = context.new_page()
        for out_path, w, h, html_doc in jobs:
            page.set_viewport_size({"width": w, "height": h})
            page.set_content(html_doc, wait_until="load")
            page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=str(out_path), type="png", omit_background=False)
            outputs.append(out_path)
        browser.close()

    snake_path = ROOT / content["footer"]["snake_svg"]
    if regenerate_snake or not snake_path.exists():
        outputs.append(write_preview_snake_svg(content))

    return outputs


if __name__ == "__main__":
    generated = build_cards(regenerate_snake=True)
    for item in generated:
        print(f"Rendered: {item.relative_to(ROOT)}")
