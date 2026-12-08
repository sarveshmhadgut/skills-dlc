---
name: frosty-dots-ui
description: >-
  Dark frosted-glass and halftone-dot UI system (oklab glass tokens, WebGL2
  halftones, cqi cards, popovers, CSP). Use when styling Frosty Dots web UIs.
---

# Frosty Dots UI Design System

A production-grade dark frosted-glass and halftone-dot design system engineered for AI control consoles, dashboards, and developer tools. Built on `in oklab` color interpolation, CSS custom-property scoping, progressive `backdrop-filter` layering, and GPU-accelerated halftone shaders.

## When to Use

- Building or styling dark frosted-glass or halftone-dot web UIs
- Implementing `oklab` glass elevation tokens, WebGL2 halftone shaders, or `cqi` metric cards
- Auditing custom UI components for forced-colors, reduced-motion, and CSP compliance

---

## 1. Core Aesthetic & Elevation Hierarchy

| Tier | Token | Hex | Role |
| :--- | :--- | :--- | :--- |
| **Tier 0** | `--bg-deep` | `#050505` | Deep charcoal canvas & inverted hover foreground |
| **Tier 1** | `--bg-panel` | `#0c0c0c` | Frosted glass panel base (`--glass-blur`) |
| **Tier 2** | `--bg-surface` | `#151515` | Cards, inputs, dropzones, headers |
| **Tier 2 Hover** | `--bg-surface-hover` | `#1c1c1c` | Subtle lifted neutral |
| **Tier 3** | `--bg-surface-elevated` | `#1c1c1c` | Elevated controls, pills, tooltips, badges |
| **Tier 3 Hover** | `--bg-surface-elevated-hover` | `#252525` | Elevated hover surface |

### Accent & Semantic Palette

- **UI Chrome & Mocha Accents**:
  - `--mocha-white: #F8F6FC` (rest state for interactive controls, buttons, dropzone, doc badges, config labels/sliders)
  - `--mocha-lavender: #afa5ff` (panel headers, header gradients, unhovered `.panel-halftone`, default button/dropzone hover fill, solid slider fill)
  - `--mocha-lavender-dark: #9688ff` (query textarea accent)
  - `--mocha-lavender-light: #d2d2ff`
  - `--mocha-lavender-obsidian: #231f3e` (dark dot tint for inverted lavender hover/click halftones)
  - `--mocha-mauve: #C084FC`, `--mocha-teal: #91ffed`, `--mocha-sapphire: #7dd6ff`
- **Functional Y-O-G-B-P Semantic Palette**:
  - `[Y]` Ambiguous: `--color-y: #fff3ba`
  - `[O]` Stepper / Reindex: `--color-o: #ffe2c6`
  - `[G]` Hit / Featured Response: `--color-g: #91ffed`
  - `[B]` Web Search / Telemetry: `--color-b: #9ad8ff`
  - `[P]` Brand Accent: `--color-p: #B5A3FF`
  - `[Alert]` Miss / Reset / Delete / Cancel: `--miss: #F69597`
- **Glass & Typography Tokens**:
  - `--glass-blur: blur(28px) saturate(175%) brightness(1.06)` (panels, dialogs)
  - `--glass-blur-sm: blur(16px) saturate(155%) brightness(1.04)` (headers, buttons, inputs, badges, metric cards)
  - `--glass-rim: #d2d2ff16`, `--glass-highlight: #d2d2ff29`, `--glass-sheen: #d2d2ff11`
  - Fonts: `'Space Grotesk'` (headings), `'Outfit'` (body), `'Product Sans' / 'Fira Code'` (mono with `font-variant-numeric: tabular-nums` for metrics/timers/scores)
  - Always interpolate gradients and `color-mix()` **`in oklab`** using the `--in-oklab` `@supports` preamble (never `in oklch` with neutrals, avoiding Chromium's powerless-hue pink tint shift).

---

## 2. Signature Visual Effects

### A. 6-Layer Cumulative Progressive Header Blur

Never use bell-curve (`transparent -> black -> transparent`) masks or stack `saturate()` across blur layers, and never clip `header` with `overflow: hidden` (which creates a hard horizontal cut line).

1. Set `header` to `position: fixed; top: 0; inset-inline: 0; overflow: visible; align-items: center;`.
2. Extend both `header::before` (smooth monotonic `in oklab` `--bg-deep` scrim fading to same-hue `color-mix(in oklab, var(--bg-deep) 0%, transparent)` to avoid muddy midpoints) and `.header-blur` `24px–32px` past the bottom edge (`inset: 0 0 -32px 0;`).
3. Stack 6 `<span>` elements inside `.header-blur`, each with uniform overlapping `linear-gradient(to top, transparent A%, black B%)` masks (no `-webkit-mask-image`, per Baseline Widely Available):
   - `1px` (`0% -> 30%`), `2px` (`15% -> 45%`), `4px` (`30% -> 60%`), `8px` (`45% -> 75%`), `16px` (`60% -> 88%`), `32px` (`72% -> 100%`).
4. **Clearance & Full-Viewport Grid Shells**: Use universal `box-sizing: border-box` on `*, *::before, *::after`, set `grid-template-rows: minmax(0, 1fr)` and `min-block-size: 0` / `min-inline-size: 0` on flex/grid children, and apply `--header-clearance` to `.sidebar` and `.messages-list` (not `.app-shell`) so scrolled messages pass smoothly behind `.header-blur` instead of clipping at a hard line.
5. **State-Aware Status Dot**: `.system-status::before` is steady `--accent` when idle, and shifts to `--color-o` with `pulse 1.2s infinite` via `body:has(#status-stepper:not(.is-hidden))`.

### B. Top-Anchored WebGL2 Expressive Halftone Flow

- Fixed full-viewport `#gemini-halftone-canvas` (`z-index: 0`, `mix-blend-mode: screen`), fading in (`opacity: 0 -> 0.92`) via `body:has(#status-stepper:not(.is-hidden)) .canvas-halftone` so it refracts behind the frosted `header`.
- Quantizes fragment coordinates to `--canvas-halftone-cell` (`2.5px * dpr`), anchors waves to the top edge (`float topDist = 1.0 - uv.y;`), doubles `waveHeight` (`2.0 * (0.14 + 0.22 * waterCrest + 0.05 * warp)`), applies 2-octave `fluidNoise` + caustic shimmer (`0.80 + 0.24 * smoothstep(0.25, 0.85, caustic)`), cycles a `smoothstep`-blended 5-stop Gemini palette (`Blue -> Violet -> Coral -> Amber -> Cyan`), renders anti-aliased `sqrt(intensity) * 0.90` dots, and outputs premultiplied alpha (`vec4(col * alpha, alpha)`).

### C. Panel Halftone (`2.5px`)

- `.panel-halftone` renders a `2.5px` (`--halftone-cell: 2.5px`) dot-matrix background (`contrast(7)`, `mix-blend-mode: screen`, `opacity: 0.38`) tinted via `::after` (`--mocha-lavender`).
- **Wide-Panel Symmetry Rule**: Never use percentage radial-gradient radii (`60% 60%`) on wide `1fr` panels (it stretches horizontally). Override wide panels like `.panel--query .panel-inner` with fixed pixel radii (`ellipse 205px 240px` rest, `ellipse 170px 195px` hover).

### D. Inverted `5px` Hover & Click Halftones (`.btn-halftone` & `.btn-ripple`)

- `.btn-halftone` and `.btn-ripple` set `--halftone-cell: 5px;` (background stays `2.5px`).
- `@property --ripple-r`, `--ripple-w`, `--ripple-l` animate a concentric halftone water-ripple wave (`2400ms linear` for wide/pill controls, or compact `ripple-wave-round` `0px -> 64px` over `450ms ease-out` for circular `32px–48px` icon buttons) from pointer coordinates (`--btn-x`, `--btn-y`, `--ripple-x`, `--ripple-y`).
- **Compositor & Repaint Guardrails**: Set `visibility: hidden` on inactive `:is(.btn-halftone, .btn-ripple)` (`visibility: visible` only on `:hover:not(.is-hover-suppressed)`, `:focus-within`, `.is-rippling`, or inverted rest states), promote `backdrop-filter` siblings with `transform: translateZ(0)` (avoiding `contain: paint`), and exclude `background` from transitions that switch between `background-image: none` and `linear-gradient(...)` to prevent macOS Chromium/WebKit grey artifacts while typing.
  - **No Nested Panel Blur, Redundant `.panel-halftone`, or Clipped Shadows**: Buttons/list items/headers inside frosted panels (`.sidebar-inner`, which already applies `--glass-blur-sm`) must omit `backdrop-filter` (`backdrop-filter: none; -webkit-backdrop-filter: none;`) to avoid redundant nested blur layers. On smooth dark frosted containers like `.sidebar-inner` that use the AI-message-bubble glass surface, hide `.panel-halftone` (`display: none`) so a sharp dot grid doesn't sit over the blurred canvas, and avoid `overflow: hidden` on parent wrappers (`.conversations-section`) that would clip header shadows. Whenever `backdrop-filter` is used, always declare `-webkit-backdrop-filter` followed by standard `backdrop-filter`.
  - **Preserving Blur on `:disabled` Controls**: Never set `opacity < 1` directly on a `:disabled` frosted control (e.g., `.model-toggle-pill:disabled`), which attenuates its `backdrop-filter` and lets scrolled content bleed through unblurred; keep the container at `opacity: 1` with `backdrop-filter: var(--glass-blur)` + deeper `--bg-deep` backing and dim only `.btn-label`.
  - **Post-Click Hover Suppression & `:has()` Specificity**: Add `.is-hover-suppressed` on pointer clicks (`e.detail > 0`), clear it only when `pointermove` changes `(clientX, clientY)` or on `pointerleave`, and gate `:hover` + `.btn-halftone` rules with `:not(.is-hover-suppressed)`. Lower `:has()` active-state specificity using `:where(...)` (e.g., `.conversation-item:has(:where(.conversation-btn.active))`) so hover, ripple, active, and delete-hover/focus (`:has(.conv-del-btn:hover, .conv-del-btn:focus-visible)`) states always override the active surface.
- **Inverted Polarity (Dark Dots on Bright Accent Fill)**:
  - Rest: Tier 3 glass (`border: 1px solid color-mix(in oklab, var(--glass-rim) 115%, rgba(255, 255, 255, 0.04))`, `box-shadow: 0 4px 14px rgba(0, 0, 0, 0.38), inset 0 1px 0 var(--glass-highlight)`, `background: color-mix(in oklab, var(--panel-accent) 10%, color-mix(in oklab, var(--bg-deep) 68%, transparent))`, `color: var(--mocha-white)`).
  - Hover / Ripple / Active (`:not(:disabled, .is-hover-suppressed)`):
    - Container fill becomes `color-mix(in oklab, var(--panel-accent-hover) 92%, var(--bg-panel))` with `160deg` top sheen; text/icon flips to `var(--bg-deep)` (`≥ 4.5:1` WCAG contrast).
    - `:is(.btn-halftone, .btn-ripple)` switches to `mix-blend-mode: multiply` (`opacity: 0.68` on hover), `::before` adds `invert(1)` after `contrast(7)`, and `::after` tints dots via `mix-blend-mode: screen` (`var(--mocha-lavender-obsidian)` for lavender, `color-mix(in oklab, var(--miss) 16%, var(--bg-deep))` for danger/reset/cancel/delete, `color-mix(in oklab, var(--color-o) 16%, var(--bg-deep))` for reindex).
- **Per-Control Accent Map**:
  - Primary / Secondary / Expand buttons: `--mocha-white` → `--mocha-lavender`
  - Reset, Cancel, Doc-Badge / Conversation Delete: `--mocha-white` / `--miss` → `--miss` (`.doc-badge` and `.conversation-item` fade the label out and reveal centered `.doc-badge-actions` / `.doc-del-btn` / `.conv-del-btn` via `position: absolute; inset: 0; z-index: 2;`, keeping `background: transparent` on the overlay delete button so the parent's `z-index: 0` halftone/ripple shows through)
  - Reindex: `--mocha-white` → `--color-o`
  - Dropzone: `--mocha-white` rest → `--mocha-lavender` hover + inverted dark `.upload-crosshair` (`rotate(90deg) scale(1.15)`); `.upload-zone.is-ready:not(:hover, :focus-visible, .dragover)` uses inverted `--mocha-white` (`92%`) bg, `var(--bg-deep)` text/crosshair, and `.btn-halftone` (`opacity: 0.68`, `::after { background: var(--bg-deep); }`) for black dots on white while preserving lavender hover.
  - Query Textarea (`.query-input-wrap` inside `.composer-dock` / `.chat-composer`): scopes `--panel-accent: var(--mocha-lavender-dark)` and `--panel-accent-hover: var(--mocha-lavender)`, uses `5% --mocha-lavender-dark` over `100% --bg-deep` rest background (`var(--glass-blur-sm)`, `var(--shadow-surface)`), and renders `<span class="panel-halftone" aria-hidden="true"></span>` at `opacity: 0.22` (no `.btn-halftone` or ripple listeners). Hover (`:hover:not(.is-hover-suppressed)`) lifts to `13% --mocha-white` over `56% --bg-deep` and `:focus-within` to `15% --mocha-white` over `54% --bg-deep` with `--panel-accent-hover` tinted borders. `.query-textarea` uses `field-sizing: content` (`max-block-size: 10lh`, `line-height: 1.5`), `38% --mocha-lavender` `::selection`, and `color-mix(in oklab, var(--panel-accent) 45%, var(--muted))` `::placeholder`.

---

## 3. Component Patterns

- **Accented Glass Metric Cards (`.metric-card`)**:
  - `container-type: inline-size` with `clamp()` + `cqi` padding/gap/typography (`max <= 2.5 * min` for WCAG 1.4.4 200% zoom).
  - Uniform `90deg` horizontal `in oklab` background gradient (`8%` accent -> `24%` `--panel-bg`, `14%` on hover), `border-left: 2px solid var(--panel-accent)`, and masked `1px` `90deg` `::before` bevel (`mask-composite: exclude`).
- **Frosted Telemetry Badges (`.badge`)**:
  - Parameterized via `--badge-accent` (`9%` accent on `44%` `--bg-surface`, `var(--glass-blur-sm)`, `1px solid` `18%` tinted rim, `inset 0 1px 0 var(--glass-highlight)`).
- **Solid Glass Sliders (`input[type=range]`)**:
  - Translucent dark glass track groove (`1px` `--glass-rim` + recessed shadow), solid `--mocha-lavender` scorebar fill (`0% -> var(--slider-progress)`), and `--mocha-white` (`--mocha-lavender` hover) frosted orb thumb.
- **Independent Accordions (`.accordion-section`)**:
  - Decouple header and panel hover: never change `.accordion-section-inner` on `:hover`. Style `.accordion-trigger:hover::before` (with inverted halftone + `currentColor` glyphs) independently from `.accordion-panel:hover`.
  - Smooth expand/collapse via `block-size: 0 -> auto`, `@starting-style`, `content-visibility: hidden`, and `hidden="until-found"`.
- **Anchored Popovers (`.confirm-popover`, `[popover].model-menu`)**:
  - Native `popover="auto"` anchored via `position-anchor` / `position-area` (`block-end span-inline-end` or `block-start span-inline-start`), `.dialog-inner`/`.panel-inner` frosted surface, and Tier 3 inverted buttons/options (or `grid` + `subgrid` rows with borderless frosted label pills `.model-node-label-pill` and sliding `1fr 1fr` `.model-node-toggle` switches).
  - **Sliding Segmented Toggles & Mixed State**: Use a `grid-template-columns: 1fr 1fr` track with a `::before` white frosted pill thumb (`color-mix(in oklab, var(--mocha-white) 14%, ...)`), animated via `transform: translateX(0)` ↔ `translateX(100%)` (`cubic-bezier(0.22, 1, 0.36, 1)`), and `opacity: 0` when `:not(:has([aria-pressed="true"]))` (e.g., a bottom `All Nodes` bulk-override row in `Mixed` state, keeping per-node controls primary). Keep toggle buttons free of pointer halftone/ripple handlers when using a sliding thumb, size interactive label pills (`.model-node-label-pill`) to `min-block-size: 2.35rem` with `display: grid; place-items: center; line-height: 1`, and version `localStorage` keys (e.g., `app_model_modes_v2`) when changing default selections so stale cached values don't override new defaults.
  - **Popover Tooltips & Inline SVGs**: Use `overflow: visible` on `[popover].model-menu` so `::after` tooltips on label pills aren't clipped, promote hovered/focused triggers (`z-index: 20`) above sibling `backdrop-filter` stacking contexts with an opaque backdrop (`color-mix(in oklab, var(--bg-deep) 92%, var(--mocha-lavender))`), and give each inline Gemini `<svg>` unique `<defs>` IDs (`clipPath`/`radialGradient`) so multi-color meshes render inside popovers.
  - Animate entry/exit using `@starting-style`, `transition-property: opacity, transform, display, overlay`, and a separate `transition-behavior: allow-discrete` declaration (never inside `transition` shorthand), gating transforms inside `@media (prefers-reduced-motion: no-preference)`. Pair CSS `:where(:not([data-closing]))` with a `canTransitionDisplay()` probe + `data-closing` `getAnimations()` settle fallback before `hidePopover()`/`close()` for Firefox/Safari exits.
- **Directional Fade Headers & Sidebar Collapse Clearance**:
  - When a header uses a directional translucent-to-transparent gradient (`--panel-header-bg`), move the background, `inset 0 1px 0 var(--glass-highlight)`, and `border-bottom` onto `::before` with `mask-image: linear-gradient(to right, black 0%, black 45%, transparent 100%)` and `filter: drop-shadow(0 0 10px rgba(0, 0, 0, 0.45))` so the shadow and edges fade seamlessly without fading text.
  - When a floating `.sidebar-reopen` button (`3rem` at `1.25rem`) is visible (desktop `.sidebar-collapsed` or mobile closed), transition `.messages-list` `padding-inline-start` to `5.25rem` for `1rem` clearance.
- **Halftone-Masked Stepper Bar (`.stepper-bar` / `progress.stepper-progress`)**:
  - 3-layer frosted glass bar with `.panel-halftone` (`opacity: 0.22`), full-bleed `<progress class="stepper-progress">` masked with `radial-gradient` `2.5px` dots (`mask-size: var(--halftone-cell) var(--halftone-cell)`), indeterminate `linear-gradient(90deg in oklab, ...)` swipe (`translate: -100% -> 100cqi` over `1.3s`), and `tabular-nums` `.stepper-clock` (`ELAPSED: 0.0s`).
- **Safe Colorized AI Markdown Output & Frosted Chat Bubbles**:
  - Render headings (`var(--font-heading)`), blockquotes, tables, code block headers, and Catppuccin Mocha syntax tokens (`.tok-kw` `--mocha-mauve`, `.tok-str` `--mocha-teal`, `.tok-num` `--color-o`, `.tok-cmt` `--muted`) via pure DOM-node construction (`createElement` + `textContent`, zero `innerHTML` or external CDN scripts).
  - Style `.md-table thead` (never per-cell `th`, which restarts gradients) with a uniform frosted lavender-tinted surface, `white-space: nowrap; overflow-wrap: normal` on `th`, and subtle alternating row backgrounds on `tbody tr:nth-child(even) td`.
  - Match `.message-row.user .message-bubble` corner radius (`var(--radius-bubble)`) to assistant bubbles with a borderless frosted lavender surface (`38%` → `30%` `--mocha-lavender` over `45%`–`48%` `--bg-deep`, `var(--glass-blur-sm)`, `var(--mocha-white)` text). When making controls/bubbles borderless, also omit `inset 0 0 0 1px ...` from `box-shadow` (keeping only `inset 0 1px 0 var(--glass-highlight)` for top bevel).

---

## 4. Accessibility, Security & Implementation Checklist

1. **Forced Colors (`@media (forced-colors: active)`)**: Add `1px solid CanvasText` borders to panels, cards, badges, inputs, buttons, `.confirm-popover`; hide `.canvas-halftone`, `.panel-halftone`, `.btn-halftone`, and `.metric-card::before`.
2. **Reduced Motion (`@media (prefers-reduced-motion: reduce)`)**: Disable pulse/spinner/ripple animations and collapse transition durations to `0.01ms`.
3. **Frosted Focus States**: Keep `outline: none` on `:focus-visible` controls; do not add solid `var(--accent)` outlines or bright `--accent` `box-shadow` rings unless explicitly requested (rely on `@media (forced-colors: active)` for high-contrast system focus borders).
4. **CSP & Sanitization**: Load external scripts with SRI + per-request CSP `nonce`, keep zero inline `style=` attributes (`style-src 'self'`), and sanitize rendered Markdown with native `Element.prototype.setHTML` + DOMPurify fallback.

For copy-pasteable CSS tokens, keyframes, header blur layers, and the WebGL2 shader, see [references/tokens-and-recipes.md](./references/tokens-and-recipes.md).

---

## 5. Verification

- [ ] `oklab` glass elevation tokens and progressive `backdrop-filter` layers applied without inline `style=` attributes
- [ ] `@media (forced-colors: active)` and `@media (prefers-reduced-motion: reduce)` rules verified
- [ ] External scripts loaded with SRI + CSP `nonce` and Markdown sanitized via `setHTML` / DOMPurify
- [ ] Halftone canvas/ripple effects and independent accordion hovers tested in the browser
