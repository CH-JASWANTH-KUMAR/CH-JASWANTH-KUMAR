"""Generate an animated Minecraft-inspired pixel adventurer GIF over the real GitHub contribution heatmap.

Uses deterministic waypoints and the real 52-week x 7-day GitHub contribution matrix
cached in assets/generated/contributions-data.json (refresh via `--fetch`).

Strict Risograph palette only (zero bright Minecraft greens or neon colors).
Preserves the exact underlying contribution intensity of every cell.

Output: assets/generated/contribution-minecraft.gif
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from _theme import ASSETS_GENERATED, ROOT, ensure_dirs, get_tokens, hex_to_rgb, load_content

DATA_PATH = ASSETS_GENERATED / "contributions-data.json"
OUT_GIF = ASSETS_GENERATED / "contribution-minecraft.gif"
DEFAULT_USER = "CH-JASWANTH-KUMAR"


def fetch_contributions(username: str) -> dict:
    """Fetch the real 52-week contribution calendar for `username` from GitHub."""
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; profile-contributions)"})
    html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="replace")
    pairs = re.findall(r'data-date="(\d{4}-\d{2}-\d{2})".*?data-level="(\d)"', html, re.S)
    if not pairs:
        raise RuntimeError(f"Could not parse contribution cells for user '{username}'")
    pairs = sorted(pairs, key=lambda x: x[0])
    data = {
        "username": username,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "days": [{"date": d, "level": int(lv)} for d, lv in pairs],
    }
    ensure_dirs()
    DATA_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def load_contributions(username: str, do_fetch: bool = False) -> dict:
    if do_fetch or not DATA_PATH.is_file():
        return fetch_contributions(username)
    return json.loads(DATA_PATH.read_text(encoding="utf-8"))


def blend(bg: tuple[int, int, int], fg: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return (
        int(round(bg[0] + (fg[0] - bg[0]) * t)),
        int(round(bg[1] + (fg[1] - bg[1]) * t)),
        int(round(bg[2] + (fg[2] - bg[2]) * t)),
    )


def load_mono_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        ROOT / "fonts" / "JetBrainsMono-Bold.otf",
        Path("/usr/share/fonts/jetbrains-mono-fonts/JetBrainsMono-Regular.otf"),
        Path("/usr/share/fonts/liberation-mono-fonts/LiberationMono-Regular.ttf"),
    ]
    for p in candidates:
        if p.is_file():
            try:
                return ImageFont.truetype(str(p), size)
            except OSError:
                continue
    return ImageFont.load_default()


def draw_adventurer(
    draw: ImageDraw.ImageDraw,
    base_x: int,
    base_y: int,
    colors: dict[str, tuple[int, int, int]],
    *,
    pose: str = "walk_a",
    scale: int = 2,
) -> None:
    """Draw a recognizable Minecraft-style blocky adventurer anchored at bottom-center (base_x, base_y).

    poses:
      - 'walk_a': stride left forward, pickaxe resting forward
      - 'walk_b': stride right forward, pickaxe dipping slightly
      - 'idle':   standing squarely
      - 'windup': pickaxe raised overhead preparing to strike
      - 'strike': pickaxe swung down forward hitting the tile
      - 'jump':   tucked celebratory hop with arms lifted
    """
    ob = colors["obsidian"]
    cw = colors["walnut"]
    sl = colors["slate"]
    st = colors["stone"]
    pa = colors["paper"]
    pe = colors["persimmon"]
    sg = colors["sage"]

    def px(gx: int, gy: int, w: int, h: int, col: tuple[int, int, int]) -> None:
        x0 = base_x + gx * scale
        y0 = base_y + gy * scale
        draw.rectangle((x0, y0, x0 + w * scale - 1, y0 + h * scale - 1), fill=col)

    # Soft ground contact shadow beneath boots (skipped on jump peak)
    if pose != "jump":
        px(-4, 0, 9, 1, ob)

    # --- 1. Blocky Square Head (6x6 logical pixels) ---
    # Hair cap
    px(-3, -15, 6, 2, ob)
    px(-3, -13, 1, 1, ob)
    px(2, -13, 1, 1, ob)
    # Face (Warm Paper skin tone)
    px(-2, -13, 4, 4, pa)
    px(-3, -12, 1, 3, pa)
    px(2, -12, 1, 3, pa)
    # Subtle side hair / jawline
    px(-3, -13, 1, 2, sl)
    # Eyes (facing right!)
    px(0, -12, 1, 1, ob)
    px(2, -12, 1, 1, ob)
    # Mouth hint
    px(0, -10, 2, 1, st)

    # --- 2. Compact Blocky Torso (Persimmon tunic, 5x4) ---
    px(-2, -9, 5, 4, pe)
    # Subtle neckline & belt accent
    px(0, -9, 2, 1, pa)
    px(-2, -6, 5, 1, sl)

    # --- 3. Two Blocky Legs (Muted Stone pants + Charcoal Walnut boots) ---
    if pose == "walk_a":
        # Back leg back-left, front leg forward-right
        px(-3, -5, 2, 3, sl)
        px(-3, -2, 2, 2, cw)
        px(1, -5, 2, 3, st)
        px(1, -2, 2, 2, cw)
    elif pose == "walk_b":
        # Opposite stride
        px(-1, -5, 2, 3, sl)
        px(-1, -2, 2, 2, cw)
        px(2, -5, 2, 3, st)
        px(2, -2, 2, 2, cw)
    elif pose == "jump":
        # Tucked hop legs
        px(-2, -5, 2, 2, sl)
        px(-2, -3, 2, 1, cw)
        px(1, -5, 2, 2, st)
        px(1, -3, 2, 1, cw)
    else:
        # Standing / mining stance
        px(-2, -5, 2, 3, sl)
        px(-2, -2, 2, 2, cw)
        px(1, -5, 2, 3, st)
        px(1, -2, 2, 2, cw)

    # --- 4. Back Arm (subtle depth) ---
    if pose == "jump":
        px(-4, -11, 2, 3, pe)
        px(-4, -12, 2, 1, pa)
    else:
        px(-4, -9, 2, 3, sl)
        px(-4, -6, 2, 1, st)

    # --- 5. Front Arm + Pixelated Pickaxe ---
    if pose == "windup":
        # Arm raised high behind/above head
        px(2, -11, 2, 3, pe)
        px(2, -13, 2, 2, pa)
        # Pickaxe shaft angled straight up-right
        px(3, -15, 1, 2, st)
        px(4, -16, 1, 2, st)
        px(5, -17, 1, 2, st)
        # Pickaxe head (Matcha Sage blade + Warm Paper glint)
        px(3, -18, 3, 1, sg)
        px(6, -16, 1, 3, sg)
        px(5, -17, 1, 1, pa)
    elif pose == "strike":
        # Arm swung down forward hitting tile
        px(3, -8, 2, 2, pe)
        px(5, -7, 2, 2, pa)
        # Pickaxe shaft diagonal downward-right
        px(6, -6, 1, 1, st)
        px(7, -5, 1, 1, st)
        px(8, -4, 1, 1, st)
        # Pickaxe blade striking ground/edge
        px(8, -6, 1, 2, sg)
        px(9, -3, 1, 2, sg)
        px(7, -2, 2, 1, sg)
        px(9, -4, 1, 1, pa)
    elif pose == "jump":
        px(3, -11, 2, 3, pe)
        px(3, -12, 2, 1, pa)
        # Pickaxe held triumphantly
        px(4, -14, 1, 2, st)
        px(5, -16, 1, 2, st)
        px(3, -17, 3, 1, sg)
        px(6, -16, 1, 2, sg)
    else:
        # Walking / idle hold (pickaxe resting forward)
        arm_dy = 0 if pose != "walk_b" else 1
        px(3, -9 + arm_dy, 2, 3, pe)
        px(3, -6 + arm_dy, 2, 1, pa)
        # Shaft angled forward-up
        px(5, -7 + arm_dy, 1, 1, st)
        px(6, -8 + arm_dy, 1, 1, st)
        px(7, -9 + arm_dy, 1, 1, st)
        # Pickaxe head
        px(6, -10 + arm_dy, 2, 1, sg)
        px(8, -8 + arm_dy, 1, 2, sg)
        px(7, -9 + arm_dy, 1, 1, pa)


def draw_gem(draw: ImageDraw.ImageDraw, cx: int, cy: int, colors: dict[str, tuple[int, int, int]], scale: int = 2) -> None:
    """Draw a tiny collectible pixel diamond/ore gem in Matcha Sage + Warm Paper."""
    sg = colors["sage"]
    pa = colors["paper"]
    ob = colors["obsidian"]

    def px(gx: int, gy: int, w: int, h: int, col: tuple[int, int, int]) -> None:
        draw.rectangle(
            (cx + gx * scale, cy + gy * scale, cx + (gx + w) * scale - 1, cy + (gy + h) * scale - 1),
            fill=col,
        )

    px(-1, -3, 3, 1, ob)
    px(-2, -2, 1, 1, ob)
    px(2, -2, 1, 1, ob)
    px(-1, -2, 3, 1, sg)
    px(-2, -1, 5, 2, sg)
    px(-1, 1, 3, 1, sg)
    px(0, 2, 1, 1, sg)
    # Crisp glint pixel
    px(-1, -1, 1, 1, pa)


def draw_particles(
    draw: ImageDraw.ImageDraw,
    ox: int,
    oy: int,
    step: int,
    colors: dict[str, tuple[int, int, int]],
    scale: int = 2,
) -> None:
    """Draw deterministic pixel mining sparks/chips bursting on pickaxe strike."""
    pe = colors["persimmon"]
    pa = colors["paper"]
    st = colors["stone"]
    sg = colors["sage"]

    offsets = [
        [(0, -2, pe), (2, -4, pa), (-1, -1, st), (3, -1, sg)],
        [(1, -5, pe), (4, -6, pa), (-2, -4, st), (5, -2, sg)],
        [(2, -7, pe), (6, -5, pa), (-3, -5, st), (6, 0, sg)],
    ]
    pts = offsets[min(step, len(offsets) - 1)]
    for dx, dy, col in pts:
        x0 = ox + dx * scale
        y0 = oy + dy * scale
        draw.rectangle((x0, y0, x0 + scale - 1, y0 + scale - 1), fill=col)


def build_sequence(total_cols: int, cell_pitch: int, pad_x: int, waypoints: list[int]) -> list[dict]:
    """Build a 100% deterministic frame choreography: walk -> mine -> particles -> gem -> jump."""
    seq: list[dict] = []
    cur_x = pad_x + 2 * cell_pitch

    def add_walk(target_x: int, stride_px: int = 12) -> None:
        nonlocal cur_x
        toggle = False
        while cur_x + stride_px < target_x:
            cur_x += stride_px
            seq.append({"x": cur_x, "dy": 0, "pose": "walk_a" if toggle else "walk_b", "ms": 115})
            toggle = not toggle
        cur_x = target_x
        seq.append({"x": cur_x, "dy": 0, "pose": "idle", "ms": 150})

    for wp_col in waypoints:
        target_x = pad_x + wp_col * cell_pitch - 14
        add_walk(target_x, stride_px=11)

        # Two deliberate pickaxe swings at the contribution site
        for swing in range(2):
            seq.append({"x": cur_x, "dy": 0, "pose": "windup", "ms": 170})
            seq.append({"x": cur_x, "dy": 0, "pose": "strike", "ms": 140, "particles": swing})
            if swing == 1:
                seq.append({"x": cur_x, "dy": 0, "pose": "strike", "ms": 130, "particles": 2, "gem_dy": -4})

        # Collectible pixel gem rises and is collected
        seq.append({"x": cur_x, "dy": 0, "pose": "idle", "ms": 130, "gem_dy": -12})
        seq.append({"x": cur_x, "dy": 0, "pose": "idle", "ms": 130, "gem_dy": -18})
        # Short celebratory jump collecting the gem
        seq.append({"x": cur_x + 2, "dy": -10, "pose": "jump", "ms": 160, "gem_dy": -22})
        seq.append({"x": cur_x + 4, "dy": -14, "pose": "jump", "ms": 170})
        seq.append({"x": cur_x + 6, "dy": -6, "pose": "walk_a", "ms": 120})
        cur_x += 6
        seq.append({"x": cur_x, "dy": 0, "pose": "idle", "ms": 220})

    # Walk cleanly to the right edge before looping
    end_x = pad_x + (total_cols - 2) * cell_pitch
    add_walk(end_x, stride_px=12)
    seq.append({"x": cur_x, "dy": 0, "pose": "idle", "ms": 380})
    return seq


def generate_minecraft_gif(do_fetch: bool = False) -> tuple[Path, int]:
    """Render looping Minecraft-style pixel adventurer GIF over the real GitHub contribution chart."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    data = load_contributions(DEFAULT_USER, do_fetch=do_fetch)
    days = data["days"]

    first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
    start_offset = (first_dt.weekday() + 1) % 7
    padded: list[int | None] = [None] * start_offset + [int(d["level"]) for d in days]
    cols = (len(padded) + 6) // 7
    rows = 7
    grid: list[list[int]] = [[0] * rows for _ in range(cols)]
    for i, val in enumerate(padded):
        grid[i // 7][i % 7] = val if val is not None else 0

    active_total = sum(1 for d in days if int(d["level"]) > 0)

    # Exact Risograph colors only
    colors = {
        "obsidian": hex_to_rgb(tokens["warm_obsidian"]),
        "walnut": hex_to_rgb(tokens["charcoal_walnut"]),
        "slate": hex_to_rgb(tokens["warm_slate"]),
        "paper": hex_to_rgb(tokens["warm_paper"]),
        "stone": hex_to_rgb(tokens["muted_stone"]),
        "persimmon": hex_to_rgb(tokens["persimmon"]),
        "sage": hex_to_rgb(tokens["matcha_sage"]),
    }

    level_colors = {
        0: colors["walnut"],
        1: blend(colors["obsidian"], colors["persimmon"], 0.28),
        2: blend(colors["obsidian"], colors["persimmon"], 0.50),
        3: blend(colors["obsidian"], colors["persimmon"], 0.74),
        4: colors["persimmon"],
    }

    cell = 13
    gap = 3
    pitch = cell + gap
    pad_x = 24
    top_bar = 34
    grid_h = rows * cell + (rows - 1) * gap
    # Dedicated compact ground runway right beneath the untouched 52-week heatmap
    track_y = top_bar + grid_h + 36
    bottom_bar = 26
    width = pad_x * 2 + cols * cell + (cols - 1) * gap
    height = track_y + bottom_bar

    font_hd = load_mono_font(10)
    font_sm = load_mono_font(9)

    # Pre-render static untouched real contribution chart once (never altered by the character!)
    base_chart = Image.new("RGB", (width, height), colors["obsidian"])
    bd = ImageDraw.Draw(base_chart)
    bd.rectangle((0, 0, width - 1, height - 1), outline=colors["slate"], width=1)
    # Corner registration ticks
    bd.line((8, 8, 16, 8), fill=colors["persimmon"], width=1)
    bd.line((8, 8, 8, 16), fill=colors["persimmon"], width=1)
    bd.line((width - 17, height - 9, width - 9, height - 9), fill=colors["persimmon"], width=1)
    bd.line((width - 9, height - 17, width - 9, height - 9), fill=colors["persimmon"], width=1)

    bd.text((pad_x, 12), f"05 / GITHUB CONTRIBUTIONS  ·  @{DEFAULT_USER}", fill=colors["stone"], font=font_hd)
    right_label = f"{active_total} ACTIVE DAYS"
    rb = bd.textbbox((0, 0), right_label, font=font_sm)
    bd.text((width - pad_x - (rb[2] - rb[0]), 13), right_label, fill=colors["persimmon"], font=font_sm)

    # Exact 52-week x 7-day heatmap
    for c in range(cols):
        for r in range(rows):
            x = pad_x + c * pitch
            y = top_bar + r * pitch
            bd.rounded_rectangle((x, y, x + cell - 1, y + cell - 1), radius=2, fill=level_colors[grid[c][r]])

    # Subtle pixel ground ledge beneath heatmap for the adventurer to walk across
    bd.line((pad_x, track_y, width - pad_x, track_y), fill=colors["slate"], width=1)
    for tx in range(pad_x + 4, width - pad_x, 16):
        bd.rectangle((tx, track_y, tx + 3, track_y + 1), fill=colors["walnut"])

    # Footer legend
    span_txt = f"{days[0]['date']}  →  {days[-1]['date']}"
    bd.text((pad_x, height - 18), span_txt, fill=colors["stone"], font=font_sm)
    lx = width - pad_x - 5 * 13 - 34
    bd.text((lx, height - 18), "LESS", fill=colors["stone"], font=font_sm)
    lx += 30
    for lv in range(5):
        bd.rounded_rectangle((lx, height - 17, lx + 9, height - 8), radius=2, fill=level_colors[lv])
        lx += 13

    # Choose two real high-activity columns as mining waypoints (deterministic)
    col_scores = [sum(grid[c]) for c in range(cols)]
    left_zone = max(range(10, 25), key=lambda c: col_scores[c])
    right_zone = max(range(32, min(cols - 5, 48)), key=lambda c: col_scores[c])
    waypoints = [left_zone, right_zone]

    seq = build_sequence(cols, pitch, pad_x, waypoints)
    frames: list[Image.Image] = []
    durations: list[int] = []

    # Track which waypoints have been mined (ore disappears once collected!)
    mined_at: list[int] = []
    for wi, wc in enumerate(waypoints):
        wx_trigger = pad_x + wc * pitch - 14
        # Mark mined right after the 2nd strike inside seq
        mined_idx = next(
            (i for i, st in enumerate(seq) if st["x"] >= wx_trigger and "gem_dy" in st),
            len(seq),
        )
        mined_at.append(mined_idx)

    for fi, step in enumerate(seq):
        frame = base_chart.copy()
        d = ImageDraw.Draw(frame)

        # Draw intact ore block on each waypoint until mined by the adventurer
        for wi, wc in enumerate(waypoints):
            if fi < mined_at[wi]:
                wx = pad_x + wc * pitch + 2
                d.rectangle((wx, track_y - 8, wx + 9, track_y - 1), fill=colors["slate"], outline=colors["obsidian"])
                d.rectangle((wx + 2, track_y - 6, wx + 5, track_y - 3), fill=colors["sage"])
                d.rectangle((wx + 3, track_y - 5, wx + 3, track_y - 5), fill=colors["paper"])

        cx = int(step["x"])
        cy = track_y + int(step["dy"])
        draw_adventurer(d, cx, cy, colors, pose=step["pose"], scale=2)

        if "particles" in step:
            draw_particles(d, cx + 18, track_y - 6, int(step["particles"]), colors, scale=2)

        if "gem_dy" in step:
            draw_gem(d, cx + 22, track_y + int(step["gem_dy"]), colors, scale=2)

        frames.append(frame)
        durations.append(int(step["ms"]))

    # Build an EXACT locked palette so tiny Matcha Sage pickaxe/gem pixels NEVER get dropped by MEDIANCUT
    exact_colors: list[tuple[int, int, int]] = [
        colors["obsidian"],
        colors["walnut"],
        colors["slate"],
        colors["stone"],
        colors["paper"],
        colors["persimmon"],
        colors["sage"],
        level_colors[1],
        level_colors[2],
        level_colors[3],
    ]
    pal_img = Image.new("P", (1, 1))
    flat_pal: list[int] = []
    for c in exact_colors:
        flat_pal.extend(c)
    flat_pal.extend([0, 0, 0] * (256 - len(exact_colors)))
    pal_img.putpalette(flat_pal)

    q_frames = [f.quantize(palette=pal_img, dither=Image.Dither.NONE) for f in frames]

    q_frames[0].save(
        OUT_GIF,
        format="GIF",
        save_all=True,
        append_images=q_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )
    return OUT_GIF, len(q_frames)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate animated Minecraft contribution GIF.")
    parser.add_argument("--fetch", action="store_true", help="Fetch live contribution data from GitHub first.")
    args = parser.parse_args()
    out, n_frames = generate_minecraft_gif(do_fetch=args.fetch)
    print(f"Generated: {out.relative_to(ROOT)} ({n_frames} frames, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
