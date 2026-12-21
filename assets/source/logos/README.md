# Monochrome Company & Community Logos

Place original monochrome logo files here when ready. Do **not** commit full-color logos that clash with the Risograph Studio palette.

Expected filenames (referenced from `content.json`):
- `xentro.svg` (or `.png`)
- `toji-labs.svg` (or `.png`)
- `webbheads.svg` (or `.png`)
- `aws.svg` (or `.png`)
- `gdg-gitam.svg` (or `.png`)
- `aws-cloud-club.svg` (or `.png`)

After adding a file:
1. Update the matching `logo_path` (e.g. `"assets/source/logos/xentro.svg"`) and set `logo_status` to `"ready"` in `content.json`.
2. Run `python3 scripts/build_all.py`.

`scripts/build_cards.py` will automatically apply a monochrome Warm Paper (`#F4EFE6`) treatment when rendering `assets/generated/experience.png`.
