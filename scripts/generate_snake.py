"""Generate a real animated Snake GIF over CH-JASWANTH-KUMAR's actual GitHub contribution chart.

Reads cached contribution data from assets/generated/contributions-data.json.
Pass `--fetch` (used by GitHub Actions) to refresh live data from GitHub first.

Output: assets/generated/contribution-snake.gif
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
OUT_GIF = ASSETS_GENERATED / "contribution-snake.gif"
DEFAULT_USER = "CH-JASWANTH-KUMAR"


def fetch_contributions(username: str) -> dict:
    """Fetch the real 52-week contribution calendar for `username` from GitHub."""
    url = f"https://github.com/users/{username}/contributions"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; profile-snake)"})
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


def build_snake_path(cols: int, rows: int, grid: list[list[int]]) -> list[tuple[int, int]]:
    """Create a smooth snake traversal that visits real active contribution cells."""
    # Serpentine sweep across the real contribution rows, keeping traversal compact and smooth
    path: list[tuple[int, int]] = []
    # Sweep across the full 52-week chart using 2-row horizontal passes so animation stays snappy (~70 frames)
    for col in range(cols):
        if col % 2 == 0:
            path.append((col, 1 if any(grid[col][r] > 0 for r in range(3)) else 2))
            path.append((col, 4 if any(grid[col][r] > 0 for r in range(3, rows)) else 3))
        else:
            path.append((col, 4 if any(grid[col][r] > 0 for r in range(3, rows)) else 3))
            path.append((col, 1 if any(grid[col][r] > 0 for r in range(3)) else 2))
    # Remove consecutive duplicates if any
    cleaned: list[tuple[int, int]] = []
    for pt in path:
        if not cleaned:
            cleaned.append(pt)
            continue
        pc, pr = cleaned[-1]
        nc, nr = pt
        # Connect Manhattan step-by-step so the snake moves smoothly cell by cell
        while pr != nr:
            pr += 1 if nr > pr else -1
            cleaned.append((pc, pr))
        while pc != nc:
            pc += 1 if nc > pc else -1
            cleaned.append((pc, pr))
    return cleaned


def generate_snake_gif(do_fetch: bool = False) -> tuple[Path, int]:
    """Render an authentic looping animated Snake GIF over the real contribution heatmap."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    username = DEFAULT_USER
    data = load_contributions(username, do_fetch=do_fetch)
    days = data["days"]

    # Map real daily contribution levels into a 53x7 Sunday-aligned matrix
    # Pad first column if needed
    first_dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
    start_offset = (first_dt.weekday() + 1) % 7  # Sun=0..Sat=6
    padded: list[int | None] = [None] * start_offset + [int(d["level"]) for d in days]
    cols = (len(padded) + 6) // 7
    rows = 7
    grid: list[list[int]] = [[0] * rows for _ in range(cols)]
    for i, val in enumerate(padded):
        c = i // 7
        r = i % 7
        grid[c][r] = val if val is not None else 0

    active_total = sum(1 for d in days if int(d["level"]) > 0)

    # Exact Risograph colors (Persimmon ramp over Warm Obsidian)
    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    walnut = hex_to_rgb(tokens["charcoal_walnut"])
    slate = hex_to_rgb(tokens["warm_slate"])
    paper = hex_to_rgb(tokens["warm_paper"])
    stone = hex_to_rgb(tokens["muted_stone"])
    persimmon = hex_to_rgb(tokens["persimmon"])
    sage = hex_to_rgb(tokens["matcha_sage"])

    level_colors = {
        0: walnut,
        1: blend(obsidian, persimmon, 0.28),
        2: blend(obsidian, persimmon, 0.50),
        3: blend(obsidian, persimmon, 0.74),
        4: persimmon,
    }

    cell = 13
    gap = 3
    pad_x = 24
    top_bar = 34
    bottom_bar = 28
    width = pad_x * 2 + cols * cell + (cols - 1) * gap
    height = top_bar + rows * cell + (rows - 1) * gap + bottom_bar

    font_hd = load_mono_font(10)
    font_sm = load_mono_font(9)

    full_path = build_snake_path(cols, rows, grid)
    # Sample every 3rd step to keep file size compact and animation fluid (~68-76 frames)
    step = 3
    frame_indices = list(range(0, len(full_path), step))
    if frame_indices[-1] != len(full_path) - 1:
        frame_indices.append(len(full_path) - 1)

    snake_len = 7
    frames: list[Image.Image] = []
    durations: list[int] = []

    for fi, head_idx in enumerate(frame_indices):
        img = Image.new("RGB", (width, height), obsidian)
        draw = ImageDraw.Draw(img)

        # Hairline outer border
        draw.rectangle((0, 0, width - 1, height - 1), outline=slate, width=1)
        # Registration corner ticks
        draw.line((8, 8, 16, 8), fill=persimmon, width=1)
        draw.line((8, 8, 8, 16), fill=persimmon, width=1)
        draw.line((width - 17, height - 9, width - 9, height - 9), fill=persimmon, width=1)
        draw.line((width - 9, height - 17, width - 9, height - 9), fill=persimmon, width=1)

        # Header metadata
        draw.text((pad_x, 12), f"05 / GITHUB CONTRIBUTIONS  ·  @{username}", fill=stone, font=font_hd)
        right_label = f"{active_total} ACTIVE DAYS"
        bbox = draw.textbbox((0, 0), right_label, font=font_sm)
        draw.text((width - pad_x - (bbox[2] - bbox[0]), 13), right_label, fill=persimmon, font=font_sm)

        # Track cells "collected" by the snake so far
        eaten = set(full_path[: head_idx + 1])

        # Draw real 52-week contribution heatmap
        for c in range(cols):
            for r in range(rows):
                x = pad_x + c * (cell + gap)
                y = top_bar + r * (cell + gap)
                lv = grid[c][r]
                if lv > 0 and (c, r) in eaten:
                    # Subtle collected trace keeps grid legible instead of erasing it
                    fill = blend(walnut, slate, 0.55)
                else:
                    fill = level_colors[lv]
                draw.rounded_rectangle((x, y, x + cell - 1, y + cell - 1), radius=2, fill=fill)

        # Draw moving animated snake body & Warm Paper head
        tail_start = max(0, head_idx - snake_len + 1)
        body = full_path[tail_start : head_idx + 1]
        for bi, (sc, sr) in enumerate(body):
            x = pad_x + sc * (cell + gap)
            y = top_bar + sr * (cell + gap)
            t = (bi + 1) / len(body)
            is_head = bi == len(body) - 1
            if is_head:
                draw.rounded_rectangle((x, y, x + cell - 1, y + cell - 1), radius=3, fill=paper)
                draw.rectangle((x + 3, y + 3, x + 5, y + 5), fill=obsidian)
                draw.rectangle((x + 8, y + 3, x + 10, y + 5), fill=obsidian)
            else:
                seg_col = blend(sage, persimmon, 0.45 + 0.55 * t)
                inset = 2 if bi < 2 else 1
                draw.rounded_rectangle(
                    (x + inset, y + inset, x + cell - 1 - inset, y + cell - 1 - inset),
                    radius=3,
                    fill=seg_col,
                )

        # Footer legend (Less -> More) + live date span
        span_txt = f"{days[0]['date']}  →  {days[-1]['date']}"
        draw.text((pad_x, height - 19), span_txt, fill=stone, font=font_sm)
        lx = width - pad_x - 5 * (10 + 3) - 34
        draw.text((lx, height - 19), "LESS", fill=stone, font=font_sm)
        lx += 30
        for lv in range(5):
            draw.rounded_rectangle((lx, height - 18, lx + 9, height - 9), radius=2, fill=level_colors[lv])
            lx += 13

        frames.append(img)
        durations.append(110 if fi < len(frame_indices) - 1 else 650)

    # Quantize consistently to preserve crisp Risograph colors & compact file size
    base_pal = frames[0].quantize(colors=24, method=Image.Quantize.MEDIANCUT)
    q_frames = [f.quantize(palette=base_pal, dither=Image.Dither.NONE) for f in frames]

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
    parser = argparse.ArgumentParser(description="Generate animated GitHub contribution snake GIF.")
    parser.add_argument("--fetch", action="store_true", help="Fetch live contribution data from GitHub first.")
    args = parser.parse_args()
    out, n_frames = generate_snake_gif(do_fetch=args.fetch)
    print(f"Generated: {out.relative_to(ROOT)} ({n_frames} frames, {out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
