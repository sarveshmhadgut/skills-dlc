---
name: catppuccin-noir-colors
description: >-
  Catppuccin Noir color tokens for dark UIs, dashboards, and Mermaid diagrams.
  Use when styling web/Streamlit UIs or choosing dark-mode tokens.
---

# Catppuccin Noir color system

Canonical color store and semantic token guide combining the **10-color Catppuccin Noir signature set** with the full **VS Code Noir semantic palette**. See [references/palette.md](./references/palette.md) for the complete hex/alpha library, CSS custom properties, and JSON token map.

## Core signature palette (10 primary tokens)

| Token | Hex | Role |
| :--- | :--- | :--- |
| `--noir-void` | `#000000` | Pure pitch-black canvas, sidebars, and diagram containers |
| `--noir-base` | `#0C0814` | Deep midnight primary background |
| `--noir-surface` | `#221834` | Elevated plum cards, modals, and active containers |
| `--noir-text` | `#E0E8FF` | Ice-lavender primary foreground text |
| `--noir-lavender` | `#A694F5` | Primary lavender accent, highlights, and interactive focus |
| `--noir-cobalt` | `#347AFF` | High-contrast cobalt action/link blue |
| `--noir-sky` | `#7CD6FF` | Sky/cyan blue for functions, info states, and client nodes |
| `--noir-mint` | `#80FFEA` | Mint/seafoam cyan for success, verified badges, and storage |
| `--noir-peach` | `#FAB387` | Soft peach/coral for warnings, tools, and numeric accents |
| `--noir-cream` | `#FCE5AF` | Warm cream/gold for highlights, strings, and soft callouts |

## Usage rules

1. **Surface Hierarchy**: Layer `#000000` (canvas) → `#0C0814` (base) → `#221834` (elevated surface) or `#0B0B12` / `#1A1428` / `#1D1E2C` for subtle borders and hover states.
2. **Text & Contrast**: Use `#E0E8FF`, `#FFFFFF`, or `#F0F0FF` for primary copy; `#CDD6F4` / `#C7C6F5` for secondary text; `#8C8C8C` only for disabled/muted metadata (verify WCAG `≥ 4.5:1` contrast via [`ui-audit`](../ui-audit/SKILL.md)).
3. **Semantic Accents**: Reserve `#B5A3FF` / `#A694F5` / `#AF87FF` for primary brand/focus, `#347AFF` / `#7CD6FF` for actions/info, `#80FFEA` for success/additions, `#FAB387` / `#FCE5AF` / `#FFE6B0` for warnings, and `#FF8282` / `#E6738F` for errors/deletions.
4. **Full Library**: Pull exact alpha variants (`#B5A3FF22`, `#80FFEA15`, `#FF828215`) and `:root` CSS variables from [references/palette.md](./references/palette.md).

## Verification

- [ ] Only tokens from this palette (or derived alpha variants) are used in the target UI/theme
- [ ] Primary text (`#E0E8FF` / `#FFFFFF`) on dark surfaces (`#000000` / `#0C0814` / `#221834`) meets WCAG AA contrast
