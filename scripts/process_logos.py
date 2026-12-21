"""Process original uploaded company logos into Warm Paper monochrome PNGs.

IMPORTANT: Never modifies or overwrites files in assets/source/logos/.
Outputs clean transparent monochrome derivatives to assets/generated/logos/.
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageOps

from _theme import ASSETS_GENERATED, LOGOS_DIR, ROOT, ensure_dirs, hex_to_rgb, load_content

LOGOS_OUT = ASSETS_GENERATED / "logos"


def trim_transparent(img: Image.Image, pad: int = 4) -> Image.Image:
    """Crop excess transparent padding around the non-zero alpha bounding box."""
    bbox = img.getbbox()
    if not bbox:
        return img
    left = max(0, bbox[0] - pad)
    top = max(0, bbox[1] - pad)
    right = min(img.width, bbox[2] + pad)
    bottom = min(img.height, bbox[3] + pad)
    return img.crop((left, top, right, bottom))


def make_monochrome_alpha(
    alpha: Image.Image,
    target_rgb: tuple[int, int, int],
    max_height: int = 128,
) -> Image.Image:
    """Apply a solid target RGB color using the provided alpha mask and trim cleanly."""
    solid = Image.new("RGBA", alpha.size, (*target_rgb, 255))
    solid.putalpha(alpha)
    trimmed = trim_transparent(solid, pad=4)
    if trimmed.height > max_height:
        scale = max_height / trimmed.height
        new_w = max(1, int(round(trimmed.width * scale)))
        trimmed = trimmed.resize((new_w, max_height), Image.Resampling.LANCZOS)
    return trimmed


def extract_from_dark_bg(src: Path, target_rgb: tuple[int, int, int], threshold: int = 26) -> Image.Image:
    """Extract crisp light artwork from a near-black background."""
    with Image.open(src) as raw:
        gray = ImageOps.grayscale(raw.convert("RGB"))
    w, h = gray.size
    alpha = Image.new("L", (w, h), 0)
    gpx = gray.load()
    apx = alpha.load()
    assert gpx is not None and apx is not None
    denom = max(1, 220 - threshold)
    for y in range(h):
        for x in range(w):
            v = gpx[x, y]
            lum = float(v[0]) if isinstance(v, tuple) else float(v)
            if lum <= threshold:
                a = 0
            else:
                a = int(min(255, ((lum - threshold) / denom) * 255))
            apx[x, y] = a
    return make_monochrome_alpha(alpha, target_rgb)


def extract_by_bg_distance(
    src: Path,
    target_rgb: tuple[int, int, int],
    low: float = 28.0,
    high: float = 95.0,
) -> Image.Image:
    """Extract foreground logo pixels by Euclidean RGB distance from the corner background."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    assert px is not None
    # Sample average corner color as background reference
    corners = [px[4, 4], px[w - 5, 4], px[4, h - 5], px[w - 5, h - 5]]
    bg_r = sum(c[0] for c in corners if isinstance(c, tuple)) / 4.0
    bg_g = sum(c[1] for c in corners if isinstance(c, tuple)) / 4.0
    bg_b = sum(c[2] for c in corners if isinstance(c, tuple)) / 4.0

    alpha = Image.new("L", (w, h), 0)
    apx = alpha.load()
    assert apx is not None
    span = max(1.0, high - low)
    for y in range(h):
        for x in range(w):
            c = px[x, y]
            if not isinstance(c, tuple):
                continue
            dist = math.sqrt((c[0] - bg_r) ** 2 + (c[1] - bg_g) ** 2 + (c[2] - bg_b) ** 2)
            if dist <= low:
                a = 0
            elif dist >= high:
                a = 255
            else:
                a = int(((dist - low) / span) * 255)
            apx[x, y] = a
    return make_monochrome_alpha(alpha, target_rgb)


def extract_xentro_mark(src: Path, target_rgb: tuple[int, int, int]) -> Image.Image:
    """Isolate the light X chevron mark sitting inside Xentro's blue rounded square."""
    with Image.open(src) as raw:
        rgb = raw.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    assert px is not None
    alpha = Image.new("L", (w, h), 0)
    apx = alpha.load()
    assert apx is not None
    # Keep pixels inside the blue icon square where blue dominance is low (i.e. the light chevron)
    for y in range(int(h * 0.10), int(h * 0.90)):
        for x in range(int(w * 0.10), int(w * 0.90)):
            c = px[x, y]
            if not isinstance(c, tuple):
                continue
            r, g, b = c
            # Outer white canvas has high r,g,b near corners; inside square blue dominates background
            # Chevron is near-white (high r & g), surrounded by blue (low r & g, high b)
            sat_diff = b - r
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            # Exclude outer white border outside the rounded square
            in_core = (x > int(w * 0.16) and x < int(w * 0.84) and y > int(h * 0.12) and y < int(h * 0.88))
            if in_core and lum > 175 and sat_diff < 55:
                apx[x, y] = 255
            elif in_core and lum > 140 and sat_diff < 110:
                t = max(0.0, min(1.0, (110 - sat_diff) / 55.0))
                apx[x, y] = int(t * 255)
    return make_monochrome_alpha(alpha, target_rgb)


def process_all_logos() -> dict[str, Path]:
    """Generate Warm Paper monochrome logos in assets/generated/logos/."""
    ensure_dirs()
    LOGOS_OUT.mkdir(parents=True, exist_ok=True)
    content = load_content()
    paper = hex_to_rgb(content["design_tokens"]["warm_paper"])

    intern_dir = LOGOS_DIR / "intern-company-logos"
    specs: list[tuple[str, Path, str]] = [
        ("xentro", intern_dir / "xentro.jpeg", "xentro"),
        ("webbheads", intern_dir / "webbheads.jpeg", "dark"),
        ("flashin", intern_dir / "flashin.jpeg", "dark"),
        ("outdbox", intern_dir / "outdbox.jpeg", "distance"),
    ]

    outputs: dict[str, Path] = {}
    for logo_id, src, mode in specs:
        if not src.is_file():
            continue
        if mode == "xentro":
            img = extract_xentro_mark(src, paper)
        elif mode == "distance":
            img = extract_by_bg_distance(src, paper)
        else:
            img = extract_from_dark_bg(src, paper)
        out = LOGOS_OUT / f"{logo_id}.png"
        img.save(out, format="PNG", optimize=True)
        outputs[logo_id] = out
    return outputs


if __name__ == "__main__":
    results = process_all_logos()
    for name, path in results.items():
        with Image.open(path) as im:
            print(f"{name}: {path.relative_to(ROOT)} ({im.width}x{im.height}, {path.stat().st_size // 1024} KB)")
