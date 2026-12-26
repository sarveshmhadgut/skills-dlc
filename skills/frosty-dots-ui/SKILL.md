---
name: frosty-dots-ui
description: >-
  Dark frosted-glass and halftone-dot UI system (oklab glass tokens, WebGL2
  halftones, cqi cards, popovers, CSP). Use when styling Frosty Dots web UIs.
---

# Frosty Dots UI design system

A dark frosted-glass and halftone-dot design system for AI control consoles, dashboards, and developer tools using `in oklab` color interpolation, scoped CSS custom properties, progressive `backdrop-filter` layers, and GPU-accelerated halftone shaders.

## When to use

- Building or styling dark frosted-glass or halftone-dot web UIs
- Implementing `oklab` glass elevation tokens, WebGL2 halftone shaders, or `cqi` metric cards
- Auditing custom UI components for forced-colors, reduced-motion, and CSP compliance

## Core elevation hierarchy

| Tier | Token | Hex | Role |
| :--- | :--- | :--- | :--- |
| **Tier 0** | `--bg-deep` | `#050505` | Deep charcoal canvas & inverted hover foreground |
| **Tier 1** | `--bg-panel` | `#0c0c0c` | Frosted glass panel base (`--glass-blur`) |
| **Tier 2** | `--bg-surface` | `#151515` | Cards, inputs, dropzones, headers |
| **Tier 2 Hover** | `--bg-surface-hover` | `#1c1c1c` | Subtle lifted neutral |
| **Tier 3** | `--bg-surface-elevated` | `#1c1c1c` | Elevated controls, pills, tooltips, badges |
| **Tier 3 Hover** | `--bg-surface-elevated-hover` | `#252525` | Elevated hover surface |

### Accent, glass, and typography tokens

- **UI Chrome & Mocha:** `--mocha-white: #F8F6FC` (rest interactive controls, buttons, dropzone, doc badges, config labels/sliders), `--mocha-lavender: #afa5ff` (panel headers, header gradients, unhovered `.panel-halftone`, default hover fill, solid slider fill), `--mocha-lavender-dark: #9688ff` (query textarea accent), `--mocha-lavender-light: #d2d2ff`, `--mocha-lavender-obsidian: #231f3e` (dark dot tint on inverted lavender hover/click halftones), `--mocha-mauve: #C084FC`, `--mocha-teal: #91ffed`, `--mocha-sapphire: #7dd6ff`.
- **Functional Y-O-G-B-P Semantic Palette:** `[Y]` Ambiguous `--color-y: #fff3ba`, `[O]` Stepper/Reindex `--color-o: #ffe2c6`, `[G]` Hit/Featured Response `--color-g: #91ffed`, `[B]` Web Search/Telemetry `--color-b: #9ad8ff`, `[P]` Brand Accent `--color-p: #B5A3FF`, `[Alert]` Miss/Reset/Delete/Cancel `--miss: #F69597`.
- **Glass & fonts:** `--glass-blur: blur(28px) saturate(175%) brightness(1.06)`, `--glass-blur-sm: blur(16px) saturate(155%) brightness(1.04)`, `--glass-rim: #d2d2ff16`, `--glass-highlight: #d2d2ff29`, `--glass-sheen: #d2d2ff11`; `'Space Grotesk'` (headings), `'Outfit'` (body), `'Product Sans' / 'Fira Code'` (mono + `tabular-nums`).
- Always interpolate gradients and `color-mix()` **`in oklab`** using the `--in-oklab` `@supports` preamble (never `in oklch` with neutrals, avoiding Chromium's powerless-hue pink tint shift).

## Detailed recipes

- Visual effects (6-layer header blur, WebGL2 halftone flow, `2.5px`/`5px` halftones, compositor guardrails) and component patterns (metric cards, sliders, accordions, popovers, directional fade headers, stepper bar, safe Markdown bubbles): [references/component-recipes.md](./references/component-recipes.md).
- Copy-pasteable CSS tokens, keyframes, header blur layers, and WebGL2 shader: [references/tokens-and-recipes.md](./references/tokens-and-recipes.md).

## Accessibility, security, and verification

1. **Forced Colors (`@media (forced-colors: active)`):** Add `1px solid CanvasText` borders to panels, cards, badges, inputs, buttons, and `.confirm-popover`; hide `.canvas-halftone`, `.panel-halftone`, `.btn-halftone`, and `.metric-card::before`.
2. **Reduced Motion (`@media (prefers-reduced-motion: reduce)`):** Disable pulse/spinner/ripple animations and collapse transitions to `0.01ms`.
3. **Focus & CSP:** Keep `outline: none` on `:focus-visible` without bright solid rings; zero inline `style=` attributes (`style-src 'self'`); load external scripts with SRI + per-request CSP `nonce`; sanitize Markdown via `Element.prototype.setHTML` + DOMPurify fallback.

- [ ] `oklab` glass tokens and progressive `backdrop-filter` layers applied without inline `style=` attributes
- [ ] `@media (forced-colors: active)` and `@media (prefers-reduced-motion: reduce)` rules verified
- [ ] External scripts loaded with SRI + CSP `nonce` and Markdown sanitized via `setHTML` / DOMPurify
- [ ] Halftone canvas/ripple effects and independent accordion hovers tested in the browser

## Related skills

- [`catppuccin-noir-colors`](../catppuccin-noir-colors/SKILL.md): shared dark-mode palette tokens.
- [`ui-audit`](../ui-audit/SKILL.md): verify WCAG 2.2 AA contrast, focus states, and CSP.
