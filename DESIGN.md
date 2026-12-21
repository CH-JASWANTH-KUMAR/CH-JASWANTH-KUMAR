# DESIGN.md — Risograph Studio

> Design system specification for the **CH-JASWANTH-KUMAR** GitHub profile repository.
> Aesthetic direction: **Independent editorial print studio meets restrained software engineering.**

---

## 1. Philosophy

The old terminal-window profile (`output.gif`, ASCII shell prompts, blinking cursors, and dark cyan/teal dashboards) is fully retired.

**Risograph Studio** takes cues from soy-ink risograph printing and modern editorial monographs:
- Crisp grid structures, generous negative space, numbered indices (`01`, `02`, `03`, `04`), and fine hairline rules.
- Limited spot-color overprint layers with tactile paper warmth and subtle halftone grain.
- Zero neon glow, zero random gradients, zero purple/cyan AI clichés, and zero full-color clashing company logos.
- **Dark mode only:** Every embedded portfolio asset uses an explicit opaque Warm Obsidian (`#141210`) or Charcoal Walnut (`#1E1A17`) background, ensuring a cohesive dark editorial appearance regardless of the visitor's GitHub UI theme. No light-mode asset variants or `prefers-color-scheme: light` switches are maintained.

---

## 2. Color Tokens (Exact 8-Color Palette)

| Token Name | Hex | Role | Usage Ratio |
|---|---|---|---|
| **Warm Obsidian** | `#141210` | Primary canvas background, deep ink | Neutrals (85%) |
| **Charcoal Walnut** | `#1E1A17` | Card surfaces, elevated panels | Neutrals (85%) |
| **Warm Slate** | `#352E28` | Hairline rules, borders, subtle dividers | Neutrals (85%) |
| **Warm Paper** | `#F4EFE6` | Primary display ink, headlines, crisp text | Neutrals (85%) |
| **Muted Stone** | `#A39A8E` | Secondary metadata, captions, indices | Neutrals (85%) |
| **Persimmon** | `#E85D3F` | Primary spot accent, key markers, registration ticks, snake head | Accent (10%) |
| **Matcha Sage** | `#7FB685` | Functional accent (systems, safety, verification, subtle secondary ink) | Functional (5%) |
| **Ochre Gold** | `#E5B869` | **Exclusively** for recognition, honors, and achievements | Functional (5%) |

### Strict Color Rules
- **85 / 10 / 5 distribution:** Roughly 85% neutral tones (`#141210`, `#1E1A17`, `#352E28`, `#F4EFE6`, `#A39A8E`), 10% Persimmon (`#E85D3F`), 5% functional accents (`#7FB685`, `#E5B869`).
- **Ochre Gold lock:** `#E5B869` is reserved **only** for verified recognition and achievements (never used decoratively on random badges or dividers).
- **No off-palette company logos:** All external logos placed in `assets/source/logos/` must be rendered monochrome in Warm Paper (`#F4EFE6`) or Muted Stone (`#A39A8E`).
- **No gradients or neon:** Depth comes from flat spot-color planes, 3–5px risograph offset registration blocks, halftone dot fields, and subtle monochrome grain.

---

## 3. Typography

Because GitHub strips external `<link>` / `@import` font requests inside READMEs and SVGs, **all editorial typography is rasterized locally** at 2× DPI into static PNG cards using verified installed fonts:

- **Display / Editorial Masthead:** `Bitstream Charter` / `Caladea` / `Liberation Serif` (high-contrast editorial serif feel, crisp print authority).
- **Geometric Sans / UI Labels:** `Montserrat` / `Open Sans` (clean architectural proportions for headings, project names, and section headers).
- **Monospace Metadata / Indices:** `JetBrains Mono` (also retained locally in `fonts/JetBrainsMono-Bold.otf` for Pillow fallbacks) for indices (`01 / 04`), category tags, and subtle registration labels.

For Markdown text in `README.md`, keep copy minimal, semantic, and scannable so both desktop and mobile GitHub render it cleanly.

---

## 4. Layout & Section Architecture

Target profile height: **~2–2.5 desktop screens** on GitHub (`~900px` wide README content column).

1. **Section 01 — Editorial Portrait Hero (`assets/generated/hero.png`)**
   - Asymmetric two-column masthead (`62%` editorial typography / `38%` duotone halftone portrait).
   - Includes edition stamp, `JASWANTH` display wordmark, designation, concise intro, `GITAM University · CSE`, focus pillars (`Full-Stack · AI / ML · Cloud`), and verified availability badge *only* when `content.json` sets `profile.availability.verified = true` and `show = true`.
   - Clean Markdown link row directly underneath for clickable GitHub, LinkedIn, Email, (and Portfolio / Resume once configured).

2. **Section 02 — Experience & Communities (`assets/generated/experience.png`)**
   - Compact 4-column monochrome experience strip: **Xentro**, **Toji Labs**, **Webbheads**, **AWS Student Internship**.
   - Shows typographic wordmarks until original monochrome SVG/PNG logos are uploaded to `assets/source/logos/`.
   - Subtle horizontal divider rule followed by a 2-column communities footer: **GDG GITAM** and **AWS Cloud Club**.
   - No invented dates or durations.

3. **Section 03 — Selected Projects (`assets/generated/projects/*.png`)**
   - Asymmetric 2×2 bento layout using a clean GitHub-safe HTML `<table>` so every card is **independently clickable** to its repository URL.
   - Cards:
     - `01` **MerchantOS** — Commerce Platform (custom receipt/curve/ledger risograph illustration)
     - `02` **AgentKavach** — AI Guardrails (custom concentric shield/node/gate risograph illustration)
     - `03` **Memra** — Intelligent Memory (custom bound-book/thread/spark risograph illustration)
     - `04` **ResearchLens** — Research Engine (custom optical lens/grid/index risograph illustration)
   - Each card includes project number, category, custom editorial illustration, project name, concise one-line description, 2–3 technology/domain labels, and subtle arrow cue.

4. **Section 04 — Recognition & Engineering Focus (`assets/generated/credentials.png`)**
   - Balanced two-column print spread:
     - **Left (Ochre Gold accent markers):** JPMorgan Chase Code for Good 2026, IdeaSprint 3.0, AWS Student Builder Group.
     - **Right (Warm Paper + Matcha Sage markers):** Full-Stack Engineering, AI / ML, Backend Engineering, Cloud & Infrastructure.

5. **Section 05 — Living Footer**
   - Custom **GitHub Contribution Snake** (`assets/generated/contribution-snake.svg`) colored in Warm Slate/Obsidian neutrals with a Persimmon (`#E85D3F`) active path. Automatically regenerated on schedule by `.github/workflows/contributions.yml`.
   - Original animated **pixel-art red panda** (`assets/generated/pixel-red-panda.gif`) generated procedurally by `scripts/generate_panda.py` on a transparent-friendly Warm Obsidian badge.
   - Short editorial closing line and attribution in semantic Markdown.

---

## 5. Portrait & Source Asset Policy

| Source File | Role | Mutation Policy |
|---|---|---|
| `assets/source/jaswanth-photo.jpg` | Original photograph | **Read-only.** Never edit, overwrite, or delete. |
| `assets/source/jaswanth-portrait.txt` | Original 80×51 ASCII portrait | **Read-only.** Never display raw in README; reserved for future halftone/pixel-art experiments. |
| `assets/source/logos/*` | Future user-supplied monochrome company logos | Stored here untouched; transformed monochrome during build. |
| `assets/source/project-screenshots/*` | Future user-supplied project screenshots (`merchantos`, `agentkavach`, `memra`, `researchlens`) | Stored here untouched; auto-detected and framed inside dark Risograph cards during build. |

All treated imagery (such as `assets/generated/portrait-riso.png`) is written solely to `assets/generated/`.

---

## 6. Single Source of Truth & Build Pipeline

All content originates from `content.json`. After editing `content.json` or adding logos:

```bash
python3 scripts/build_all.py
```

Pipeline stages:
1. `scripts/generate_portrait.py` — Derives the Warm Obsidian + Warm Paper + Persimmon halftone/duotone portrait from `assets/source/jaswanth-photo.jpg`.
2. `scripts/generate_panda.py` — Renders the looping pixel-art red panda GIF (`assets/generated/pixel-red-panda.gif`).
3. `scripts/build_cards.py` — Renders `hero.png`, `experience.png`, `credentials.png`, all four `projects/*.png` cards, and a fallback/preview `contribution-snake.svg` (if not yet generated by GitHub Actions).
4. `scripts/build_all.py` — Runs the pipeline, regenerates the deterministic `README.md` structure, and validates JSON integrity, source-file preservation, project links, and image asset references.

---

## 7. GitHub Compatibility Checklist

- [x] Zero JavaScript in `README.md`
- [x] Zero external CSS dependencies
- [x] Zero Google Fonts `@import` inside SVGs
- [x] Zero external image hosts required for core visual assets
- [x] Static PNGs for typography-heavy cards (rendered at 2× DPI)
- [x] GIF for looping pixel-art animation
- [x] Dark-mode only — explicit opaque `#141210` / `#1E1A17` backgrounds on every generated asset
- [x] Zero `prefers-color-scheme: light` asset switching or light-mode variants
- [x] Semantic Markdown + accessible `alt` text on every image
