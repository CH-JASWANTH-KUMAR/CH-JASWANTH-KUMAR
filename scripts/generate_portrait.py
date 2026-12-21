"""Generate a Risograph duotone + halftone portrait derivative.

IMPORTANT: Never modifies or overwrites assets/source/jaswanth-photo.jpg
or assets/source/jaswanth-portrait.txt.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from _theme import ROOT, ensure_dirs, hex_to_rgb, load_content


def crop_portrait(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """Crop source photo focusing cleanly on the subject's face and shoulders."""
    src_w, src_h = img.size
    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        crop_h = src_h
        crop_w = int(crop_h * target_ratio)
        # Bias slightly right/center where the portrait face sits cleanly
        left = int((src_w - crop_w) * 0.65)
        top = 0
    else:
        crop_w = src_w
        crop_h = int(crop_w / target_ratio)
        left = 0
        # Bias slightly toward the upper portion to frame head & smile
        top = int((src_h - crop_h) * 0.10)

    cropped = img.crop((left, top, left + crop_w, top + crop_h))
    return cropped.resize((target_w, target_h), Image.Resampling.LANCZOS)


def apply_risograph_duotone(
    gray: Image.Image,
    tokens: dict[str, str],
) -> Image.Image:
    """Map grayscale luminance onto a tactile Warm Obsidian -> Warm Paper ramp
    with a subtle offset Persimmon halftone ink pass."""
    w, h = gray.size
    obsidian = hex_to_rgb(tokens["warm_obsidian"])
    slate = hex_to_rgb(tokens["warm_slate"])
    stone = hex_to_rgb(tokens["muted_stone"])
    paper = hex_to_rgb(tokens["warm_paper"])
    persimmon = hex_to_rgb(tokens["persimmon"])

    def lerp_color(c1: tuple[int, int, int], c2: tuple[int, int, int], t: float) -> tuple[int, int, int]:
        t = max(0.0, min(1.0, t))
        return (
            int(c1[0] + (c2[0] - c1[0]) * t),
            int(c1[1] + (c2[1] - c1[1]) * t),
            int(c1[2] + (c2[2] - c1[2]) * t),
        )

    # Smooth editorial tonal curve preserving facial detail and smile highlights
    src_px = gray.load()
    base = Image.new("RGB", (w, h))
    dst_px = base.load()
    assert src_px is not None
    assert dst_px is not None

    def gray_norm(x: int, y: int) -> float:
        raw_val = src_px[x, y]
        if isinstance(raw_val, tuple):
            return float(raw_val[0]) / 255.0
        return float(raw_val) / 255.0

    rng = random.Random(42)
    for y in range(h):
        for x in range(w):
            v = gray_norm(x, y)
            # Gentle S-curve for print punch without crushing dark hair
            v = max(0.0, min(1.0, (v - 0.5) * 1.18 + 0.52))
            grain = (rng.random() - 0.5) * 0.045
            v = max(0.0, min(1.0, v + grain))

            if v < 0.34:
                col = lerp_color(obsidian, slate, v / 0.34)
            elif v < 0.70:
                col = lerp_color(slate, stone, (v - 0.34) / 0.36)
            else:
                col = lerp_color(stone, paper, (v - 0.70) / 0.30)
            dst_px[x, y] = col

    # Second ink pass: subtle Persimmon halftone dots in dark-midtones
    # Drawn at 2x resolution for crisp circular dot edges, then downsampled
    ss = 2
    ink_layer = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    draw = ImageDraw.Draw(ink_layer)
    cell = 6
    offset_x, offset_y = 3, 2
    angle = math.radians(18)
    cos_a, sin_a = math.cos(angle), math.sin(angle)

    for gy in range(-h, h * 2, cell):
        for gx in range(-w, w * 2, cell):
            rx = int(gx * cos_a - gy * sin_a)
            ry = int(gx * sin_a + gy * cos_a)
            if not (0 <= rx < w and 0 <= ry < h):
                continue
            lum = gray_norm(rx, ry)
            # Concentrate subtle Persimmon ink in upper-shadows / midtones (0.20..0.68)
            weight = max(0.0, 1.0 - abs(lum - 0.42) / 0.32)
            if weight <= 0.12:
                continue
            radius = weight * (cell * 0.36) * ss
            cx = (rx + offset_x) * ss
            cy = (ry + offset_y) * ss
            alpha = int(weight * 92)
            draw.ellipse(
                (cx - radius, cy - radius, cx + radius, cy + radius),
                fill=(persimmon[0], persimmon[1], persimmon[2], alpha),
            )

    halftone = ink_layer.resize((w, h), Image.Resampling.LANCZOS)
    composed = Image.alpha_composite(base.convert("RGBA"), halftone).convert("RGB")

    # Crisp subtle matte vignette at outer corners (neutral Warm Obsidian only)
    vignette = Image.new("L", (w, h), 0)
    vdraw = ImageDraw.Draw(vignette)
    pad = int(min(w, h) * 0.03)
    vdraw.rectangle((pad, pad, w - pad, h - pad), fill=255)
    vignette = vignette.filter(ImageFilter.GaussianBlur(radius=18))
    bg = Image.new("RGB", (w, h), obsidian)
    return Image.composite(composed, bg, vignette)


def generate_portrait() -> Path:
    """Build assets/generated/portrait-riso.png from original source photo."""
    ensure_dirs()
    content = load_content()
    tokens = content["design_tokens"]
    portrait_cfg = content["profile"]["portrait"]

    src_path = ROOT / portrait_cfg["source_photo"]
    out_path = ROOT / portrait_cfg["derivative_output"]

    if not src_path.exists():
        raise FileNotFoundError(f"Original portrait not found: {src_path}")

    with Image.open(src_path) as raw:
        transposed = ImageOps.exif_transpose(raw)
        rgb = (transposed if transposed is not None else raw).convert("RGB")
        # 2x resolution for crisp rendering inside the hero card
        framed = crop_portrait(rgb, 560, 680)
        gray = ImageOps.grayscale(framed)
        gray = ImageOps.autocontrast(gray, cutoff=1.5)
        gray = ImageEnhance.Contrast(gray).enhance(1.08)
        gray = ImageEnhance.Sharpness(gray).enhance(1.25)

    riso = apply_risograph_duotone(gray, tokens)
    riso.save(out_path, format="PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    result = generate_portrait()
    print(f"Generated risograph portrait: {result.relative_to(ROOT)}")
