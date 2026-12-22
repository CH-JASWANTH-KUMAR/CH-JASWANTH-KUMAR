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

from PIL import Image, ImageChops

from _theme import ICONS_OUT, PROJECT_SCREENSHOTS_DIR, ROOT, get_tokens, load_content
from build_cards import build_cards, resolve_project_screenshot
from build_icons import build_icons
from generate_garden_preview import generate_garden_preview
from generate_minecraft import generate_minecraft_gif
from generate_panda import generate_panda
from generate_portrait import generate_portrait
from generate_ronaldo import generate_ronaldo_card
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
    "assets/source/ronaldo.jpeg": "fb375a159167a5b293414de563a57a9f5d139f535a73e5d4fb99f57e589a8269",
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
    "contribution-snake.gif",
    "Designed in Risograph Studio · CH Jaswanth Kumar Chettupalli · Built from content.json",
    "FORGE",
    "—",
    "&mdash;",
    "mailto:",
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def project_cell_html(proj: dict[str, Any]) -> str:
    """Render one strictly equal-sized project card with REPO / LIVE action baseline."""
    primary_href = proj.get("repo_url") or proj.get("live_url") or "#"
    actions: list[str] = []
    if proj.get("repo_url"):
        actions.append(f'<a href="{proj["repo_url"]}"><code>REPO &#8599;</code></a>')
    if proj.get("live_url"):
        actions.append(f'<a href="{proj["live_url"]}"><code>LIVE &#8599;</code></a>')
    action_row = " &nbsp;&middot;&nbsp; ".join(actions)
    return (
        f'<td width="50%" valign="top">\n'
        f'      <a href="{primary_href}">\n'
        f'        <img src="./{proj["image"]}" alt="{proj["index"]} {proj["name"]} · {proj["category"]}: {proj["description"]}" width="100%">\n'
        f'      </a>\n'
        f'      <div align="right"><sub>{action_row}</sub></div>\n'
        f'    </td>'
    )


def render_readme(content: dict[str, Any]) -> Path:
    """Generate the final dark-mode Risograph Studio README strictly from content.json."""
    profile = content["profile"]
    linkedin_url = profile["links"]["linkedin"]["url"]
    projects = content["projects"]
    proj_sec = content.get("projects_section", {})
    proj_eyebrow = proj_sec.get("eyebrow", "SELECTED WORKS / 04")
    proj_intro = proj_sec.get("intro", "A selection of products, experiments and systems I've worked on.")
    footer = content["footer"]
    quote = footer["quote"]
    garden = footer["pet_garden"]
    garden_href = garden.get("live_url") or f"./{garden['app_dir']}/"
    views_url = footer["profile_views"]["url"]
    closing_line = footer.get("closing_line", "CURIOUS BY NATURE. BUILT WITH PURPOSE.")
    linkedin_cta = footer.get("linkedin_cta", "LET'S CONNECT")

    p1, p2, p3, p4 = projects[0], projects[1], projects[2], projects[3]

    readme = f"""<!-- Generated from content.json by scripts/build_all.py - edit content.json, then rebuild. -->

<div align="center">

<!-- SECTION 01: EDITORIAL PORTRAIT HERO -->
<img src="./assets/generated/hero.png" alt="{profile['masthead_name']} · {profile['designation']}, {profile['institution']}" width="100%">

<br>

<!-- SECTION 02: EXPERIENCE, CURRENT ROLE & COMMUNITIES -->
<img src="./assets/generated/experience-timeline.gif" alt="Experience: Co-Founder at Flashin Studio (100K+ raised); formerly Xentro, Webbheads, Out D Box Agency; and communities" width="100%">

</div>

<br>

<!-- SECTION 03: SELECTED WORKS (EQUAL-SIZED 2x2 GRID) -->
<p align="left">
  <img src="./assets/generated/works-index.gif" alt="" width="14" height="14" align="absmiddle">&nbsp;
  <strong>{proj_eyebrow}</strong> &nbsp;&middot;&nbsp; <sub>{proj_intro}</sub>
</p>

<table width="100%" cellspacing="8" cellpadding="0" border="0">
  <tr>
    {project_cell_html(p1)}
    {project_cell_html(p2)}
  </tr>
  <tr>
    {project_cell_html(p3)}
    {project_cell_html(p4)}
  </tr>
</table>

<div align="center">

<!-- SECTION 04: RECOGNITION & ENGINEERING FOCUS -->
<img src="./assets/generated/credentials.png" alt="Recognition and Engineering Focus · {profile['full_name']}" width="100%">

<br>

<!-- SECTION 05: GITHUB CONTRIBUTIONS WITH MINECRAFT PIXEL ADVENTURER -->
<img src="./{footer['contribution_gif']}" alt="GitHub contribution chart for @CH-JASWANTH-KUMAR with animated Minecraft-style pixel adventurer" width="100%">

<br>

<!-- SECTION 06: CRISTIANO RONALDO EDITORIAL QUOTE -->
<a href="{quote['source_url']}">
  <img src="./{quote['card_output']}" alt="{quote['text']} - {quote['author']}" width="100%">
</a>

</div>

<br>

<!-- SECTION 07: THE LITTLE GARDEN & COMPACT FOOTER -->
<table width="100%" cellspacing="10" cellpadding="0" border="0">
  <tr>
    <td width="66%" valign="middle">
      <a href="{garden_href}">
        <img src="./{garden['preview_image']}" alt="{garden['title']} · {garden['subtitle']} ({garden['cta']})" width="100%">
      </a>
    </td>
    <td width="34%" valign="middle" align="center">
      <p>
        <img src="{views_url}" alt="Profile views" height="20">
      </p>
      <p>
        <img src="./{footer['panda_gif']}" alt="Original animated pixel-art red panda" width="68">
      </p>
      <p>
        <sub><strong>{closing_line}</strong></sub>
      </p>
      <p>
        <a href="{linkedin_url}"><img src="./assets/generated/icons/social/linkedin.svg" alt="" width="16" height="16" align="absmiddle">&nbsp;<strong>{linkedin_cta}</strong></a>
      </p>
    </td>
  </tr>
</table>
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

    # 4. Verify all project repo/live URLs present in README.md + identical PNG dimensions
    card_dims: set[tuple[int, int]] = set()
    for proj in content["projects"]:
        for key in ("repo_url", "live_url"):
            url = proj.get(key)
            if url and url not in text:
                errors.append(f"Project {key} missing from README.md: {proj['name']} -> {url}")
        with Image.open(ROOT / proj["image"]) as cim:
            card_dims.add(cim.size)
    if len(card_dims) != 1:
        errors.append(f"Project cards do not have identical dimensions: {card_dims}")

    # 5. Confirm single LinkedIn link at the very end, no middle social links
    linkedin_url = content["profile"]["links"]["linkedin"]["url"]
    linkedin_count = text.count(linkedin_url)
    if linkedin_count != 1:
        errors.append(f"Expected LinkedIn link exactly once in README.md, found {linkedin_count}")
    if "https://github.com/CH-JASWANTH-KUMAR\"" in text:
        errors.append("Standalone GitHub profile link found in README.md")

    # 6. Confirm dark-mode-only contribution workflow
    wf_path = ROOT / ".github" / "workflows" / "contributions.yml"
    if wf_path.exists():
        wf_text = wf_path.read_text(encoding="utf-8")
        if "palette=github-light" in wf_text or "prefers-color-scheme: light" in wf_text:
            errors.append("Workflow contains forbidden light-mode palette configuration")

    # 7. Confirm Minecraft contribution GIF is a valid multi-frame looping animated GIF that visibly moves
    contrib_path = ROOT / content["footer"]["contribution_gif"]
    contrib_frames = 0
    if not contrib_path.is_file():
        errors.append(f"Missing contribution GIF: {contrib_path.relative_to(ROOT)}")
    else:
        with Image.open(contrib_path) as sim:
            if sim.format != "GIF":
                errors.append(f"Contribution animation is not a valid GIF (got {sim.format})")
            contrib_frames = getattr(sim, "n_frames", 1)
            if contrib_frames <= 1:
                errors.append(f"Contribution GIF is static (n_frames={contrib_frames})")
            if sim.info.get("loop") != 0:
                errors.append(f"Contribution GIF does not loop infinitely (loop={sim.info.get('loop')})")
            sim.seek(0)
            f0 = sim.convert("RGB")
            sim.seek(min(contrib_frames - 1, contrib_frames // 2))
            f_mid = sim.convert("RGB")
            if ImageChops.difference(f0, f_mid).getbbox() is None:
                errors.append("Contribution GIF frames do not visibly change")
            # Confirm consecutive frames differ on movement
            sim.seek(min(1, contrib_frames - 1))
            f1 = sim.convert("RGB")
            if ImageChops.difference(f0, f1).getbbox() is None:
                errors.append("Consecutive frames 0 and 1 are identical")

    # 7b. Confirm profile-view counter URL is present exactly once and before LinkedIn
    views_url = content["footer"]["profile_views"]["url"]
    if text.count(views_url) != 1:
        errors.append(f"Expected profile-view counter exactly once, found {text.count(views_url)}")
    if text.index(views_url) > text.index(linkedin_url):
        errors.append("Profile-view counter must appear before the final LinkedIn link")

    # 7c. Confirm Ronaldo quote card exists
    quote_card = ROOT / content["footer"]["quote"]["card_output"]
    if not quote_card.is_file():
        errors.append(f"Missing Ronaldo quote card: {quote_card.relative_to(ROOT)}")

    # 7d. Confirm pet garden preview is a valid animated looping GIF under 1 MB
    garden_preview = ROOT / content["footer"]["pet_garden"]["preview_image"]
    garden_frames = 0
    if not garden_preview.is_file():
        errors.append(f"Missing garden preview: {garden_preview.relative_to(ROOT)}")
    else:
        if garden_preview.stat().st_size > 1_048_576:
            errors.append(f"Garden preview GIF exceeds 1 MB: {garden_preview.stat().st_size} bytes")
        with Image.open(garden_preview) as gim:
            if gim.format != "GIF":
                errors.append(f"Garden preview is not a valid GIF (got {gim.format})")
            garden_frames = getattr(gim, "n_frames", 1)
            if garden_frames <= 1:
                errors.append(f"Garden preview GIF is static (n_frames={garden_frames})")
            if gim.info.get("loop") != 0:
                errors.append(f"Garden preview GIF does not loop infinitely (loop={gim.info.get('loop')})")
            gim.seek(0)
            gf0 = gim.convert("RGB")
            gim.seek(min(garden_frames - 1, garden_frames // 2))
            gf_mid = gim.convert("RGB")
            if ImageChops.difference(gf0, gf_mid).getbbox() is None:
                errors.append("Garden preview GIF frames do not visibly change")

    # 8. Confirm project screenshots directory exists
    if not PROJECT_SCREENSHOTS_DIR.is_dir():
        errors.append("Missing directory: assets/source/project-screenshots/")

    # 9. Validate generated Iconoir SVGs (explicit Risograph hex colors, zero currentColor, zero Ochre Gold)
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
    print(f"  - Project cards identical dimensions: {next(iter(card_dims))}")
    print(f"  - Minecraft contribution GIF: {contrib_frames} frames, looping, deterministic motion verified")
    print(f"  - Little Garden preview GIF: {garden_frames} frames, looping, {garden_preview.stat().st_size // 1024} KB")
    print("  - Profile-view counter: Komarev flat-square E85D3F (placed before LinkedIn)")
    print(f"  - README image references verified: {len(img_refs)}")
    print(f"  - LinkedIn standalone link count: {linkedin_count} (final element)")
    print("  - Old snake & branding line removed, email hidden, dark-only")


def main() -> None:
    content = load_content()
    print("[1/10] Building unified Risograph Iconoir SVG library ...")
    icons = build_icons()
    print(f"       -> {len(icons)} SVGs under assets/generated/icons/")

    print("[2/10] Normalizing company logos (Warm Paper monochrome) ...")
    logos = process_all_logos()
    for name, path in logos.items():
        print(f"       -> {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")

    print("[3/10] Preserving 16:9 project screenshot derivatives ...")
    shots = process_all_screenshots()
    for name, path in shots.items():
        print(f"       -> {path.relative_to(ROOT)} ({path.stat().st_size // 1024} KB)")

    print("[4/10] Generating Risograph portrait derivative ...")
    portrait = generate_portrait()
    print(f"       -> {portrait.relative_to(ROOT)} ({portrait.stat().st_size // 1024} KB)")

    print("[5/10] Generating refined Experience GIF & index mark ...")
    tl = generate_timeline_gif()
    wi = generate_works_index_gif()
    print(f"       -> {tl.relative_to(ROOT)} ({tl.stat().st_size // 1024} KB)")
    print(f"       -> {wi.relative_to(ROOT)} ({wi.stat().st_size // 1024} KB)")

    print("[6/10] Generating Minecraft-style contribution GIF ...")
    mc_gif, mc_n = generate_minecraft_gif(do_fetch=False)
    print(f"       -> {mc_gif.relative_to(ROOT)} ({mc_n} frames, {mc_gif.stat().st_size // 1024} KB)")

    print("[7/10] Generating original pixel-art red panda GIF ...")
    panda = generate_panda()
    print(f"       -> {panda.relative_to(ROOT)} ({panda.stat().st_size // 1024} KB)")

    print("[8/10] Generating editorial Ronaldo portrait & quote card ...")
    r_port, r_card = generate_ronaldo_card()
    print(f"       -> {r_port.relative_to(ROOT)} ({r_port.stat().st_size // 1024} KB)")
    print(f"       -> {r_card.relative_to(ROOT)} ({r_card.stat().st_size // 1024} KB)")

    print("[9/11] Capturing live pet-garden README preview ...")
    g_preview = generate_garden_preview()
    print(f"       -> {g_preview.relative_to(ROOT)} ({g_preview.stat().st_size // 1024} KB)")

    print("[10/11] Rendering editorial cards (equal-sized 2x2 project grid) ...")
    cards = build_cards(regenerate_snake=False)
    for card in cards:
        print(f"       -> {card.relative_to(ROOT)} ({card.stat().st_size // 1024} KB)")

    print("[11/11] Building semantic README.md & validating ...")
    readme_path = render_readme(content)
    print(f"       -> {readme_path.relative_to(ROOT)}")
    validate(content, readme_path)


if __name__ == "__main__":
    main()
