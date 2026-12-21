"""Generate Risograph-themed Iconoir SVG icons from vendored official sources.

Reads icon mappings and locked design tokens strictly from content.json / _theme.py.
Replaces every `currentColor` with explicit Risograph hex values so SVGs render
identically inside GitHub READMEs without relying on CSS inheritance.

Ochre Gold (#E5B869) is strictly excluded from project and social icons.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from _theme import ICONS_OUT, ICON_ROLE_TOKENS, ICON_VENDOR_DIR, ROOT, ensure_dirs, get_tokens, load_content


def colorize_icon_svg(
    raw_svg: str,
    primary_hex: str,
    accent_hex: str | None = None,
    accent_indices: tuple[int, ...] = (),
) -> str:
    """Apply explicit Risograph stroke colors to a vendored Iconoir outline SVG."""
    svg = raw_svg.strip()

    # Normalize explicit stroke attributes on child elements (path/rect/circle/line/polyline)
    shape_idx = 0

    def replace_shape(match: re.Match[str]) -> str:
        nonlocal shape_idx
        tag = match.group(0)
        color = accent_hex if (accent_hex and shape_idx in accent_indices) else primary_hex
        shape_idx += 1
        tag = re.sub(r'stroke="currentColor"', f'stroke="{color}"', tag)
        tag = re.sub(r'fill="currentColor"', f'fill="{color}"', tag)
        return tag

    svg = re.sub(r"<(?:path|rect|circle|ellipse|line|polyline|polygon)\b[^>]*>", replace_shape, svg)
    # Catch any remaining currentColor (defensive)
    svg = svg.replace("currentColor", primary_hex)
    return svg + "\n"


def resolve_role_hex(role: str, tokens: dict[str, str]) -> str:
    token_key = ICON_ROLE_TOKENS.get(role, "warm_paper")
    if token_key == "ochre_gold":
        raise ValueError("Ochre Gold is reserved exclusively for recognition and cannot be used in icons.")
    return tokens[token_key]


def build_icons() -> list[Path]:
    """Generate all project, experience, and social Risograph SVGs from Iconoir sources."""
    ensure_dirs()
    content = load_content()
    tokens = get_tokens(content)
    icon_cfg: dict[str, Any] = content.get("icons", {})

    outputs: list[Path] = []
    for group in ("projects", "experience", "social"):
        entries = icon_cfg.get(group, {})
        for icon_id, spec in entries.items():
            src_name = spec["source"]
            src_path = ICON_VENDOR_DIR / src_name
            if not src_path.is_file():
                raise FileNotFoundError(f"Missing vendored Iconoir source: {src_path}")

            primary_hex = resolve_role_hex(spec.get("primary_role", "primary"), tokens)
            accent_role = spec.get("accent_role")
            accent_hex = resolve_role_hex(accent_role, tokens) if accent_role else None
            accent_indices = tuple(spec.get("accent_shapes", ()))

            themed = colorize_icon_svg(
                src_path.read_text(encoding="utf-8"),
                primary_hex=primary_hex,
                accent_hex=accent_hex,
                accent_indices=accent_indices,
            )
            out_path = ICONS_OUT / group / f"{icon_id}.svg"
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(themed, encoding="utf-8")
            outputs.append(out_path)

    return outputs


if __name__ == "__main__":
    generated = build_icons()
    print(f"Generated {len(generated)} Risograph Iconoir SVGs:")
    for item in generated:
        print(f"  -> {item.relative_to(ROOT)}")
