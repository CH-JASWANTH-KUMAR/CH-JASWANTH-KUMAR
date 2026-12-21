"""Master build pipeline for the CH-JASWANTH-KUMAR Risograph Studio profile.

Usage:
    python3 scripts/build_all.py

Runs:
    1. generate_portrait.py  -> assets/generated/portrait-riso.png
    2. generate_panda.py     -> assets/generated/pixel-red-panda.gif
    3. build_cards.py        -> hero.png, experience.png, credentials.png, projects/*.png, contribution-snake.svg
    4. render_readme()       -> README.md (generated directly from content.json)
    5. validate()            -> verifies assets, links, JSON, and untouched source portraits
"""

from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path
from typing import Any

# Ensure scripts/ imports work regardless of current working directory
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _theme import ICONS_OUT, PROJECT_SCREENSHOTS_DIR, ROOT, get_tokens, load_content
from build_cards import build_cards, resolve_project_screenshot
from build_icons import build_icons
from generate_panda import generate_panda
from generate_portrait import generate_portrait
from generate_timeline import generate_timeline_gif, generate_works_index_gif
from process_logos import process_all_logos
from process_screenshots import process_all_screenshots

EXPECTED_SOURCE_HASHES = {
    "assets/source/jaswanth-photo.jpg": "40f23694837c5a4f8a692e055d0350605077139b2393b668c312a580ed3767e6",
    "assets/source/jaswanth-portrait.txt": "664acfecc436d52c6ac15b905bc2e5ecb68ae1531d9253544a731eb97463df4c",
    "assets/source/project-screenshots/AgentKavach.png": "d756ddc45841ad7aa66d967ae31e851691eb260c09b6554ed4e84df112f7590a",
    "assets/source/project-screenshots/chapterlens.png": "51d9153389c6a0d4ca7be2cc67b28e957006989dacac1d5798545e420740c6b7",
    "assets/source/project-screenshots/Clubrelay.png": "e023d1f86474ca53618222aaa670638977100ab2ef96e349b2069a6109953991",
    "assets/source/project-screenshots/gopocketfit.png": "5e0242be6eab648f9b361b3e3f72129d5d32fdf0d01c5f9b7c109a0302de763b",
    "assets/source/logos/intern-company-logos/xentro.jpeg": "fbb9e9ca623cc67f10197f057c1f52ea692221a201483d08f6e147f1ce0f41ad",
    "assets/source/logos/intern-company-logos/webbheads.jpeg": "1fffa15660983c8e579aad5caa485a5a19a076abf7ad315e8613dcb02add5b71",
    "assets/source/logos/intern-company-logos/flashin.jpeg": "06c85d0f1a78f9ce1f39583a3c03fa9a32e7b466379cf50a86349e91c72f6ef4",
    "assets/source/logos/intern-company-logos/outdbox.jpeg": "4ab7349931240324ca2aae682e702e8993ba2bb407dbb363eef4872473df911c",
}

FORBIDDEN_README_PATTERNS = (
    "output.gif",
    "developer-reel.gif",
    "workbench.svg",
    "jaswanth-portrait.txt",
    "$ whoami",
    "AI-VISIBILITY-SCORE",
    "terminal.py",
    "prefers-color-scheme: light",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def render_readme(content: dict[str, Any]) -> Path:
    """Generate a semantic, GitHub-compatible 5-section README from content.json."""
    profile = content["profile"]
    links = profile["links"]
    projects = content["projects"]
    proj_sec = content.get("projects_section", {})
    proj_eyebrow = proj_sec.get("eyebrow", "SELECTED WORKS / 04")
    proj_intro = proj_sec.get("intro", "A selection of products, experiments and systems I've worked on.")
    footer = content["footer"]

    link_parts: list[str] = []
    for key in ("linkedin", "github", "email", "portfolio", "resume"):
        item = links.get(key)
        if item and item.get("url"):
            icon_rel = f"./assets/generated/icons/social/{key}.svg"
            link_parts.append(
                f'<a href="{item["url"]}">'
                f'<img src="{icon_rel}" alt="" width="18" height="18" align="absmiddle">&nbsp;'
                f'<strong>{item["label"]}</strong></a>'
            )
    links_html = " &nbsp;&nbsp;&middot;&nbsp;&nbsp; ".join(link_parts)

    p1, p2, p3, p4 = projects[0], projects[1], projects[2], projects[3]

    readme = f"""<!-- Generated from content.json by scripts/build_all.py — edit content.json, then rebuild. -->

<div align="center">

<!-- SECTION 01 — EDITORIAL PORTRAIT HERO -->
<img src="./assets/generated/hero.png" alt="{profile['masthead_name']} — {profile['designation']}, {profile['institution']}" width="100%">

<p>
  {links_html}
</p>

<!-- SECTION 02 — EXPERIENCE TIMELINE & COMMUNITIES -->
<img src="./assets/generated/experience-timeline.gif" alt="Animated experience timeline: Xentro, Webbheads, Out D Box Agency, FORGE Network leadership, and communities" width="100%">

</div>

<br>

<!-- SECTION 03 — SELECTED WORKS (COMPACT ASYMMETRIC 2x2 BENTO) -->
<p align="left">
  <img src="./assets/generated/works-index.gif" alt="" width="14" height="14" align="absmiddle">&nbsp;
  <strong>{proj_eyebrow}</strong> &nbsp;&mdash;&nbsp; <sub>{proj_intro}</sub>
</p>

<table width="100%" cellspacing="6" cellpadding="0" border="0">
  <tr>
    <td width="52%" valign="top">
      <a href="{p1['repo_url']}">
        <img src="./{p1['image']}" alt="{p1['index']} {p1['name']} — {p1['category']}: {p1['description']}" width="100%">
      </a>
    </td>
    <td width="48%" valign="top">
      <a href="{p2['repo_url']}">
        <img src="./{p2['image']}" alt="{p2['index']} {p2['name']} — {p2['category']}: {p2['description']}" width="100%">
      </a>
    </td>
  </tr>
</table>
<table width="100%" cellspacing="6" cellpadding="0" border="0">
  <tr>
    <td width="48%" valign="top">
      <a href="{p3['repo_url']}">
        <img src="./{p3['image']}" alt="{p3['index']} {p3['name']} — {p3['category']}: {p3['description']}" width="100%">
      </a>
    </td>
    <td width="52%" valign="top">
      <a href="{p4['repo_url']}">
        <img src="./{p4['image']}" alt="{p4['index']} {p4['name']} — {p4['category']}: {p4['description']}" width="100%">
      </a>
    </td>
  </tr>
</table>

<div align="center">

<!-- SECTION 04 — RECOGNITION & ENGINEERING FOCUS -->
<img src="./assets/generated/credentials.png" alt="Recognition and Engineering Focus — {profile['full_name']}" width="100%">

<br>

<!-- SECTION 05 — LIVING FOOTER -->
<img src="./{footer['snake_svg']}" alt="GitHub contribution snake in Risograph Studio palette" width="100%">

<p>
  <img src="./{footer['panda_gif']}" alt="Original animated pixel-art red panda" width="128">
</p>

<p>
  <em>{footer['closing_statement']}</em>
</p>

<sub>{footer['attribution']}</sub>

</div>
"""
    readme_path = ROOT / "README.md"
    readme_path.write_text(readme, encoding="utf-8")
    return readme_path


def validate(content: dict[str, Any], readme_path: Path) -> None:
    """Verify source asset integrity, README references, and zero terminal leftovers."""
    errors: list[str] = []

    # 1. Verify original portrait source files remain untouched
    for rel, expected_hash in EXPECTED_SOURCE_HASHES.items():
        fpath = ROOT / rel
        if not fpath.exists():
            errors.append(f"Missing preserved source asset: {rel}")
        else:
            actual = sha256_file(fpath)
            if actual != expected_hash:
                errors.append(f"Source asset modified! {rel}: expected {expected_hash}, got {actual}")

    # 2. Check README content & forbidden terminal artifacts
    text = readme_path.read_text(encoding="utf-8")
    for pattern in FORBIDDEN_README_PATTERNS:
        if pattern in text:
            errors.append(f"Forbidden retired pattern found in README.md: {pattern}")

    # 3. Verify every local img src exists on disk
    img_refs = re.findall(r'src="\./([^"]+)"', text)
    if not img_refs:
        errors.append("No image references found in README.md")
    for ref in img_refs:
        target = ROOT / ref
        if not target.exists():
            errors.append(f"Broken README image reference: {ref}")

    # 4. Verify all four project links exist in README.md
    for proj in content["projects"]:
        url = proj.get("repo_url", "")
        if not url or url not in text:
            errors.append(f"Project link missing from README.md: {proj['name']} -> {url}")

    # 5. Confirm no Google Fonts imports or JS in SVG outputs
    snake_svg = ROOT / content["footer"]["snake_svg"]
    if snake_svg.exists():
        svg_text = snake_svg.read_text(encoding="utf-8")
        if "fonts.googleapis.com" in svg_text or "<script" in svg_text.lower():
            errors.append("SVG contains external font import or JavaScript")

    # 6. Confirm dark-mode-only contribution workflow
    wf_path = ROOT / ".github" / "workflows" / "contributions.yml"
    if wf_path.exists():
        wf_text = wf_path.read_text(encoding="utf-8")
        if "palette=github-light" in wf_text or "prefers-color-scheme: light" in wf_text:
            errors.append("Workflow contains forbidden light-mode palette configuration")

    # 7. Confirm project screenshots directory exists
    if not PROJECT_SCREENSHOTS_DIR.is_dir():
        errors.append("Missing directory: assets/source/project-screenshots/")

    # 8. Validate generated Iconoir SVGs (explicit Risograph hex colors, zero currentColor, zero Ochre Gold)
    tokens = get_tokens(content)
    allowed_hex = {v.upper() for v in tokens.values()}
    gold_hex = tokens["ochre_gold"].upper()
    icon_svgs = sorted(ICONS_OUT.rglob("*.svg"))
    if not icon_svgs:
        errors.append("No generated Iconoir SVGs found under assets/generated/icons/")
    for svg_file in icon_svgs:
        body = svg_file.read_text(encoding="utf-8")
        if "currentColor" in body:
            errors.append(f"Icon still contains currentColor: {svg_file.relative_to(ROOT)}")
        found_hex = {h.upper() for h in re.findall(r"#[0-9A-Fa-f]{6}", body)}
        if gold_hex in found_hex:
            errors.append(f"Forbidden Ochre Gold in icon: {svg_file.relative_to(ROOT)}")
        disallowed = found_hex - allowed_hex
        if disallowed:
            errors.append(f"Off-palette color(s) {disallowed} in {svg_file.relative_to(ROOT)}")

    detected_shots = sum(1 for p in content["projects"] if resolve_project_screenshot(p) is not None)

    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    print("Validation passed:")
    print(f"  - Preserved source assets intact: {len(EXPECTED_SOURCE_HASHES)}/{len(EXPECTED_SOURCE_HASHES)}")
    print(f"  - Generated Iconoir SVGs validated: {len(icon_svgs)} (explicit palette, 0 currentColor, 0 Ochre Gold)")
    print(f"  - README image references verified: {len(img_refs)}")
    print(f"  - Project links verified: {len(content['projects'])}/4")
    print(f"  - Project screenshots preserved & detected: {detected_shots}/{len(content['projects'])}")
    print("  - Theme mode: dark-only (zero light-mode switches)")
    print("  - Zero retired terminal references")


def main() -> None:
    content = load_content()
    print("[1/8] Building unified Risograph Iconoir SVG library ...")
    icons = build_icons()
    print(f"      -> {len(icons)} SVGs under assets/generated/icons/")

    print("[2/8] Normalizing company logos (Warm Paper monochrome) ...")
    logos = process_all_logos()
    for name, path in logos.items():
        print(f"      -> {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")

    print("[3/8] Preserving 16:9 project screenshot derivatives ...")
    shots = process_all_screenshots()
    for name, path in shots.items():
        print(f"      -> {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")

    print("[4/8] Generating Risograph portrait derivative ...")
    portrait = generate_portrait()
    print(f"      -> {portrait.relative_to(ROOT)} ({portrait.stat().st_size // 1024} KB)")

    print("[5/8] Generating animated Experience Timeline GIF & index mark ...")
    tl = generate_timeline_gif()
    wi = generate_works_index_gif()
    print(f"      -> {tl.relative_to(ROOT)} ({tl.stat().st_size // 1024} KB)")
    print(f"      -> {wi.relative_to(ROOT)} ({wi.stat().st_size // 1024} KB)")

    print("[6/8] Generating original pixel-art red panda GIF ...")
    panda = generate_panda()
    print(f"      -> {panda.relative_to(ROOT)} ({panda.stat().st_size // 1024} KB)")

    print("[7/8] Rendering editorial cards & preview snake SVG ...")
    cards = build_cards(regenerate_snake=True)
    for card in cards:
        print(f"      -> {card.relative_to(ROOT)} ({card.stat().st_size // 1024} KB)")

    print("[8/8] Building semantic README.md & validating ...")
    readme_path = render_readme(content)
    print(f"      -> {readme_path.relative_to(ROOT)}")
    validate(content, readme_path)


if __name__ == "__main__":
    main()
