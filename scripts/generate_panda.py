"""Generate an original animated pixel-art red panda GIF in the Risograph palette.

Output: assets/generated/pixel-red-panda.gif
No external downloads — every pixel frame is authored procedurally.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from _theme import ASSETS_GENERATED, ensure_dirs, hex_to_rgb, load_content

# Pixel grid legend:
#   '.' transparent / Warm Obsidian background
#   'P' Persimmon (#E85D3F) — primary red panda coat
#   'W' Warm Paper (#F4EFE6) — snout, ear tufts, cheek stripes, tail tip
#   'D' Warm Obsidian (#141210) — deep ink eyes, nose, ear tips, paws
#   'S' Warm Slate (#352E28) — belly/legs/tail shadow bands
#   'M' Muted Stone (#A39A8E) — subtle stone ledge & highlight flecks
#   'G' Matcha Sage (#7FB685) — tiny bamboo leaf sprig
#   'C' Charcoal Walnut (#1E1A17) — grounded shadow base


def draw_frame(
    tokens: dict[str, str],
    *,
    blink: bool = False,
    bob: int = 0,
    tail_shift: int = 0,
    ear_twitch: int = 0,
    leaf_shift: int = 0,
    scale: int = 6,
) -> Image.Image:
    """Compose a single crisp 34x26 pixel frame and upscale with nearest-neighbor."""
    grid_w, grid_h = 34, 26
    canvas = [["." for _ in range(grid_w)] for _ in range(grid_h)]

    def put(x: int, y: int, ch: str) -> None:
        if 0 <= x < grid_w and 0 <= y < grid_h:
            canvas[y][x] = ch

    def rect(x: int, y: int, w: int, h: int, ch: str) -> None:
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                put(xx, yy, ch)

    # Subtle rounded editorial frame background
    bg_rgb = hex_to_rgb(tokens["warm_obsidian"])
    palette = {
        ".": bg_rgb,
        "P": hex_to_rgb(tokens["persimmon"]),
        "W": hex_to_rgb(tokens["warm_paper"]),
        "D": hex_to_rgb(tokens["warm_obsidian"]),
        "S": hex_to_rgb(tokens["warm_slate"]),
        "M": hex_to_rgb(tokens["muted_stone"]),
        "G": hex_to_rgb(tokens["matcha_sage"]),
        "C": hex_to_rgb(tokens["charcoal_walnut"]),
    }

    # --- Ground ledge (stone + shadow line) ---
    rect(2, 22, 30, 1, "S")
    rect(5, 23, 24, 1, "C")
    for x in (4, 8, 13, 18, 23, 28):
        put(x, 22, "M")

    # --- Fluffy ringed red panda tail (behind/beside body, swishes above ledge) ---
    ty = 14 + tail_shift
    tail_rows = [
        (21, ty + 0, "SSPP"),
        (22, ty + 1, "PPSSPP"),
        (22, ty + 2, "PWWPSSP"),
        (21, ty + 3, "PPSSPPWW"),
        (20, ty + 4, "SPSSPPPW"),
        (19, ty + 5, "PPSSPPW"),
        (18, ty + 6, "SPSSPP"),
    ]
    for sx, sy, pattern in tail_rows:
        if sy >= 22:
            continue
        for dx, ch in enumerate(pattern):
            put(sx + dx, sy, ch)
    # Tail tip cream tuft
    if ty + 3 < 22:
        put(29, ty + 3, "W")
    if ty + 4 < 22:
        put(28, ty + 4, "W")

    # --- Sitting body (round & cozy, breathes up/down by `bob`) ---
    by = 14 + bob
    rect(11, by + 0, 9, 1, "P")
    rect(10, by + 1, 11, 2, "P")
    rect(9, by + 3, 12, 3, "P")
    # Dark belly & flank shading (authentic red panda dark belly)
    rect(11, by + 3, 7, 3, "S")
    rect(12, by + 4, 5, 2, "S")
    # Cream chest bib
    rect(13, by + 1, 3, 2, "W")
    # Side shoulder accents
    put(10, by + 3, "P")
    put(19, by + 3, "P")

    # --- Little paws resting on ledge ---
    rect(10, 20, 3, 2, "S")
    rect(16, 20, 3, 2, "S")
    put(10, 21, "D")
    put(11, 21, "D")
    put(17, 21, "D")
    put(18, 21, "D")
    # Tiny cream toe flecks
    put(12, 21, "M")
    put(16, 21, "M")

    # --- Head (moves gently with `bob`) ---
    hy = 6 + bob

    # Ears (pointed with cream rims & dark insides, left ear twitches!)
    el = hy - 2 + ear_twitch
    er = hy - 2
    # Left ear
    put(10, el + 0, "W")
    put(11, el + 0, "W")
    put(9, el + 1, "W")
    put(10, el + 1, "S")
    put(11, el + 1, "P")
    put(12, el + 1, "P")
    put(9, el + 2, "W")
    put(10, el + 2, "D")
    put(11, el + 2, "P")
    put(12, el + 2, "P")
    # Right ear
    put(19, er + 0, "W")
    put(20, er + 0, "W")
    put(18, er + 1, "P")
    put(19, er + 1, "P")
    put(20, er + 1, "S")
    put(21, er + 1, "W")
    put(18, er + 2, "P")
    put(19, er + 2, "P")
    put(20, er + 2, "D")
    put(21, er + 2, "W")

    # Rounded head silhouette
    rect(11, hy + 1, 9, 1, "P")
    rect(9, hy + 2, 13, 1, "P")
    rect(8, hy + 3, 15, 3, "P")
    rect(9, hy + 6, 13, 2, "P")
    rect(11, hy + 8, 9, 1, "P")

    # Subtle cream eyebrow dots (classic red panda marking)
    put(12, hy + 2, "W")
    put(18, hy + 2, "W")

    # White/cream cheeks & muzzle mask
    rect(9, hy + 5, 3, 2, "W")
    rect(19, hy + 5, 3, 2, "W")
    rect(12, hy + 6, 7, 2, "W")
    rect(13, hy + 5, 5, 1, "W")

    # Dark teardrop cheek markings beneath eyes
    put(12, hy + 5, "S")
    put(18, hy + 5, "S")
    put(12, hy + 6, "S")
    put(18, hy + 6, "S")

    # Eyes (symmetric 2x2 with matching upper-left Warm Paper glints; clean blink line)
    if blink:
        put(12, hy + 4, "D")
        put(13, hy + 4, "D")
        put(17, hy + 4, "D")
        put(18, hy + 4, "D")
    else:
        put(12, hy + 3, "W")
        put(13, hy + 3, "D")
        put(12, hy + 4, "D")
        put(13, hy + 4, "D")
        put(17, hy + 3, "W")
        put(18, hy + 3, "D")
        put(17, hy + 4, "D")
        put(18, hy + 4, "D")

    # Tiny dark nose + smile hint
    put(15, hy + 5, "D")
    put(14, hy + 6, "S")
    put(16, hy + 6, "S")
    put(15, hy + 6, "D")

    # --- Minimal Matcha Sage bamboo sprig on the left ---
    bx = 5
    for y in range(14, 22):
        put(bx, y, "G")
    # Bamboo node ticks
    put(bx, 17, "W")
    put(bx, 20, "W")
    # Swaying leaves
    ly = leaf_shift
    put(bx - 1, 14 + ly, "G")
    put(bx - 2, 13 + ly, "G")
    put(bx - 3, 13 + ly, "G")
    put(bx + 1, 15 - ly, "G")
    put(bx + 2, 14 - ly, "G")

    # Subtle ambient floating ink fleck on alternate frames
    if tail_shift != 0:
        put(28, 8, "M")
    if ear_twitch != 0:
        put(6, 9, "P")

    # Render pixel grid to RGB Image
    img = Image.new("RGB", (grid_w, grid_h), bg_rgb)
    px = img.load()
    assert px is not None
    for y in range(grid_h):
        for x in range(grid_w):
            px[x, y] = palette[canvas[y][x]]

    # Subtle stamp-style outer hairline border in Warm Slate for clean dark-mode framing
    scaled = img.resize((grid_w * scale, grid_h * scale), Image.Resampling.NEAREST)
    sw, sh = scaled.size
    border_col = hex_to_rgb(tokens["warm_slate"])
    spx = scaled.load()
    assert spx is not None
    for x in range(sw):
        spx[x, 0] = border_col
        spx[x, sh - 1] = border_col
    for y in range(sh):
        spx[0, y] = border_col
        spx[sw - 1, y] = border_col
    return scaled


def generate_panda() -> Path:
    """Build looping animated assets/generated/pixel-red-panda.gif."""
    ensure_dirs()
    content = load_content()
    tokens = content["design_tokens"]
    out_path = ASSETS_GENERATED / "pixel-red-panda.gif"

    # Carefully choreographed 10-frame idle loop (tail wag, breath, blink, ear twitch)
    specs = [
        {"blink": False, "bob": 0, "tail_shift": 0, "ear_twitch": 0, "leaf_shift": 0},
        {"blink": False, "bob": 0, "tail_shift": -1, "ear_twitch": 0, "leaf_shift": 0},
        {"blink": False, "bob": 1, "tail_shift": -1, "ear_twitch": 0, "leaf_shift": 1},
        {"blink": True,  "bob": 1, "tail_shift": 0, "ear_twitch": 0, "leaf_shift": 1},
        {"blink": False, "bob": 0, "tail_shift": 0, "ear_twitch": 0, "leaf_shift": 0},
        {"blink": False, "bob": 0, "tail_shift": 1, "ear_twitch": 1, "leaf_shift": 0},
        {"blink": False, "bob": 0, "tail_shift": 1, "ear_twitch": 0, "leaf_shift": -1},
        {"blink": False, "bob": 1, "tail_shift": 0, "ear_twitch": 0, "leaf_shift": -1},
        {"blink": False, "bob": 1, "tail_shift": -1, "ear_twitch": 0, "leaf_shift": 0},
        {"blink": False, "bob": 0, "tail_shift": 0, "ear_twitch": 0, "leaf_shift": 0},
    ]
    durations = [260, 180, 220, 130, 300, 190, 220, 220, 180, 260]

    frames = [draw_frame(tokens, scale=6, **spec) for spec in specs]
    # Quantize consistently to adaptive palette preserving crisp Risograph colors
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
    result = generate_panda()
    print(f"Generated pixel red panda GIF: {result.relative_to(result.parent.parent.parent)}")
