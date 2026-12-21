"""Generate optimized 16:9 project screenshot derivatives.

IMPORTANT: Never modifies or overwrites files in assets/source/project-screenshots/.
Saves crisp 16:9 derivatives to assets/generated/projects/<id>-shot.png.
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

from _theme import (
    PROJECT_SCREENSHOTS_DIR,
    PROJECTS_OUT,
    ROOT,
    ensure_dirs,
    hex_to_rgb,
    load_content,
)

OUT_W, OUT_H = 768, 432  # Exact 16:9


def crop_to_16_9(img: Image.Image, top_bias: float = 0.0) -> Image.Image:
    """Crop an image to 16:9 preserving the primary top/hero interface area."""
    w, h = img.size
    target_ratio = OUT_W / OUT_H
    cur_ratio = w / h

    if cur_ratio > target_ratio:
        new_w = int(round(h * target_ratio))
        left = (w - new_w) // 2
        box = (left, 0, left + new_w, h)
    else:
        new_h = int(round(w / target_ratio))
        max_top = max(0, h - new_h)
        top = int(round(max_top * top_bias))
        box = (0, top, w, top + new_h)

    return img.crop(box).resize((OUT_W, OUT_H), Image.Resampling.LANCZOS)


def frame_agentkavach_sidepanel(img: Image.Image, tokens: dict[str, str]) -> Image.Image:
    """Isolate the AgentKavach Chrome side panel so no blank tab/personal bookmarks appear.

    Composes the actual extension UI cleanly centered on a Charcoal Walnut 16:9 stage.
    """
    w, h = img.size
    # Side panel occupies the right edge of the 1920x1046 browser window
    panel = img.crop((int(w * 0.805), int(h * 0.073), w, h))

    stage_bg = hex_to_rgb(tokens["warm_obsidian"])
    card_bg = hex_to_rgb(tokens["charcoal_walnut"])
    border = hex_to_rgb(tokens["warm_slate"])
    persimmon = hex_to_rgb(tokens["persimmon"])

    canvas = Image.new("RGB", (OUT_W, OUT_H), stage_bg)
    draw = ImageDraw.Draw(canvas)

    # Subtle dot grid texture on stage background
    for yy in range(18, OUT_H, 18):
        for xx in range(18, OUT_W, 18):
            draw.point((xx, yy), fill=border)

    # Scale panel neatly to show the header, shield hero, and action buttons clearly
    # Crop just the primary upper-middle UI section (header + hero + action list)
    pw, ph = panel.size
    focused = panel.crop((0, 0, pw, int(ph * 0.80)))
    target_h = OUT_H - 28
    scale = target_h / focused.height
    target_w = int(round(focused.width * scale))
    resized = focused.resize((target_w, target_h), Image.Resampling.LANCZOS)

    # Center horizontally with subtle offset framing plate
    px = (OUT_W - target_w) // 2
    py = 14
    draw.rectangle((px + 6, py + 6, px + target_w + 6, py + target_h + 6), fill=card_bg, outline=persimmon, width=1)
    canvas.paste(resized, (px, py))
    draw.rectangle((px, py, px + target_w, py + target_h), outline=border, width=2)

    # Subtle editorial side ticks
    draw.line((28, OUT_H // 2, px - 28, OUT_H // 2), fill=border, width=1)
    draw.line((px + target_w + 28, OUT_H // 2, OUT_W - 28, OUT_H // 2), fill=border, width=1)
    draw.rectangle((24, OUT_H // 2 - 2, 28, OUT_H // 2 + 2), fill=persimmon)
    draw.rectangle((OUT_W - 28, OUT_H // 2 - 2, OUT_W - 24, OUT_H // 2 + 2), fill=persimmon)

    return canvas


def process_all_screenshots() -> dict[str, Path]:
    """Build 16:9 optimized PNG derivatives for all uploaded project screenshots."""
    ensure_dirs()
    content = load_content()
    tokens = content["design_tokens"]

    specs: list[tuple[str, str, str]] = [
        ("agentkavach", "AgentKavach.png", "sidepanel"),
        ("chapterlens", "chapterlens.png", "crop"),
        ("clubrelay", "Clubrelay.png", "crop"),
        ("pocketfit", "gopocketfit.png", "crop"),
    ]

    outputs: dict[str, Path] = {}
    for proj_id, filename, mode in specs:
        src = PROJECT_SCREENSHOTS_DIR / filename
        if not src.is_file():
            continue
        with Image.open(src) as raw:
            rgb = raw.convert("RGB")
            if mode == "sidepanel":
                out_img = frame_agentkavach_sidepanel(rgb, tokens)
            else:
                out_img = crop_to_16_9(rgb, top_bias=0.0)
        out = PROJECTS_OUT / f"{proj_id}-shot.png"
        out_img.save(out, format="PNG", optimize=True)
        outputs[proj_id] = out
    return outputs


if __name__ == "__main__":
    results = process_all_screenshots()
    for name, path in results.items():
        with Image.open(path) as im:
            print(f"{name}: {path.relative_to(ROOT)} ({im.width}x{im.height}, {path.stat().st_size // 1024} KB)")
