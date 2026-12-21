"""Shared Risograph Studio theme tokens, paths, icon config, and content loader."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CONTENT_PATH = ROOT / "content.json"
ASSETS_SOURCE = ROOT / "assets" / "source"
LOGOS_DIR = ASSETS_SOURCE / "logos"
PROJECT_SCREENSHOTS_DIR = ASSETS_SOURCE / "project-screenshots"
ICON_VENDOR_DIR = ASSETS_SOURCE / "icons" / "vendor"
ASSETS_GENERATED = ROOT / "assets" / "generated"
PROJECTS_OUT = ASSETS_GENERATED / "projects"
ICONS_OUT = ASSETS_GENERATED / "icons"

# Exact 8 Risograph Studio design tokens (overridden dynamically from content.json)
DEFAULT_TOKENS = {
    "warm_obsidian": "#141210",
    "charcoal_walnut": "#1E1A17",
    "warm_slate": "#352E28",
    "warm_paper": "#F4EFE6",
    "muted_stone": "#A39A8E",
    "persimmon": "#E85D3F",
    "matcha_sage": "#7FB685",
    "ochre_gold": "#E5B869",
}

# Semantic icon role -> token name mapping (Ochre Gold is NEVER used here)
ICON_ROLE_TOKENS = {
    "primary": "warm_paper",
    "secondary": "muted_stone",
    "accent": "persimmon",
    "functional": "matcha_sage",
}


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    """Convert '#RRGGBB' to an (R, G, B) integer tuple."""
    h = value.lstrip("#")
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {value}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def load_content() -> dict[str, Any]:
    """Load and minimally validate content.json as the single source of truth."""
    if not CONTENT_PATH.exists():
        raise FileNotFoundError(f"Missing content source: {CONTENT_PATH}")
    with CONTENT_PATH.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    required_keys = (
        "design_tokens",
        "profile",
        "experience",
        "communities",
        "projects",
        "recognition",
        "engineering_focus",
        "footer",
    )
    for key in required_keys:
        if key not in data:
            raise KeyError(f"content.json missing required top-level key: '{key}'")
    return data


def get_tokens(content: dict[str, Any] | None = None) -> dict[str, str]:
    """Return the locked 8 Risograph Studio tokens from content.json."""
    if content is None:
        content = load_content()
    return {**DEFAULT_TOKENS, **content.get("design_tokens", {})}


def ensure_dirs() -> None:
    """Ensure generated asset directories exist."""
    ASSETS_GENERATED.mkdir(parents=True, exist_ok=True)
    PROJECTS_OUT.mkdir(parents=True, exist_ok=True)
    (ICONS_OUT / "projects").mkdir(parents=True, exist_ok=True)
    (ICONS_OUT / "experience").mkdir(parents=True, exist_ok=True)
    (ICONS_OUT / "social").mkdir(parents=True, exist_ok=True)
