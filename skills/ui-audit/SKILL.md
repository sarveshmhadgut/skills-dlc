---
name: ui-audit
description: >-
  Audits web and app UI flows, WCAG 2.2 AA accessibility, Core Web Vitals,
  responsive layouts, error/empty/loading states, CSP, grid alignment, and
  typography. Use when reviewing or refining frontend UI before release.
---

# UI Functionality & Visual Production Audit

Systematic, evidence-based audit protocol for verifying that every user-facing UI flow works reliably and looks visually polished across browsers, viewports, assistive technologies, and failure states.

## When to Use

- Auditing a web app, dashboard, or component library before release
- Verifying interactive flows (forms, modals, filters, pagination, auth/session UI)
- Checking WCAG 2.2 AA accessibility, Core Web Vitals, or responsive layout regressions
- Refining visual alignment, sizing, `4px`/`8px` spacing rhythm, typography hierarchy, or aesthetic polish

## Audit Protocol

### 1. Live Runtime, Screenshot & Console/Network Check

Inspect the running UI (via browser subagent, Playwright, or DevTools) at `375px`, `768px`, and `1440px` before reading code in isolation:

- Verify **zero** uncaught `console.error`, unhandled promise rejections, or unexpected `4xx`/`5xx` network responses across primary flows.
- Test every interactive control (buttons, links, dropdowns, tabs, modals, forms) to confirm no dead handlers, stubbed `TODO` callbacks, or broken navigation.
- Inspect actual rendered bounds, paddings, and computed styles across default and content-heavy states.

### 2. State Matrix & Edge-Case Verification

Verify every view handles all five UI states cleanly:

- **Loading**: Skeletons/spinners reserve layout height (zero CLS jump).
- **Empty**: Clear empty-state message and primary action (no blank screens).
- **Error**: Actionable, human-readable error banner with retry/recovery path (no raw stack traces).
- **Success / Partial**: Optimistic or confirmed feedback (`toast`/inline status) without duplicate submissions on double-click.
- **Boundary Inputs**: Long strings, `0`/negative numbers, special characters, and rapid repeated clicks.

### 3. Accessibility (WCAG 2.2 AA), Performance & Security

Consult [the detailed UI audit checklist](./references/ui-checklist.md) and verify:

1. **Keyboard & Screen Reader**: Full `Tab`/`Shift+Tab`/`Enter`/`Esc` flow, visible `:focus-visible` rings, semantic landmarks, and `aria-*` labels/live regions.
2. **Core Web Vitals**: `LCP ≤ 2.5s`, `INP ≤ 200ms`, `CLS ≤ 0.1` (run Lighthouse or Playwright performance checks where available).
3. **Responsive & Contrast**: Zero horizontal overflow from `375px` mobile to `1440px+` desktop; `≥ 4.5:1` text contrast (`≥ 3:1` large text/UI icons).
4. **Client Security**: No unsanitized `innerHTML` / `dangerouslySetInnerHTML`, strict CSP compatibility, and no secrets/PII exposed in `localStorage` or DOM attributes.

### 4. Visual Alignment, Sizing & Aesthetic Polish

Consult [the visual design rubric](./references/visual-rubric.md) and verify:

1. **Grid, Alignment & Spacing Rhythm**: Spacing snaps to a `4px`/`8px` scale (no magic numbers like `13px`/`19px`); sibling cards share equal heights, gutters, and vertical/horizontal rails; icons align optically with labels.
2. **Sizing, Proportions & Hit Targets**: Primary touch targets `≥ 44×44px` (`≥ 24×24px` compact desktop); body prose stays within `60–75ch`; paired inputs/buttons share identical heights; media preserves aspect ratio.
3. **Typography & Hierarchy**: Clear modular scale, role-appropriate line-height (`1.1–1.25` headings, `1.45–1.6` body), `font-variant-numeric: tabular-nums` on metrics/tables, and intentional overflow (`truncate` / `line-clamp`).
4. **Surfaces, Radii & Restraint**: Concentric radii (`R_outer = R_inner + padding`), restrained elevation/borders, and one clear primary CTA per viewport.

### 5. Severity-Ranked Report

Report every finding with exact `file:line` (or route/selector), viewport, and a concrete fix:

- **Critical**: Broken core flow, data loss/double-submit, XSS, keyboard trap, or overlapping/clipped controls hiding content.
- **High**: Dead control, unhandled `5xx`, WCAG AA contrast/label failure, mobile breakage, misaligned rails, or `< 24px` hit targets.
- **Medium**: Missing loading/empty state, `CLS > 0.1` / `INP > 200ms`, magic-number spacing, missing `tabular-nums`, or mismatched nested radii.
- **Low**: Minor optical centering or subtle whitespace refinements.

If any fixable findings are identified, **never end the turn with findings alone or ask if the user wants fixes**—immediately invoke `ask_question` (`is_multi_select: true`) in the **same turn** listing each proposed fix as a selectable option (no "Skip" option, zero trailing prompt text).

## Verification

- [ ] Primary interactive flows and visual layout verified at `375px`, `768px`, and `1440px`
- [ ] Zero uncaught console errors, failed API calls, clipped text, or horizontal overflow
- [ ] Keyboard-only navigation (`Tab` / `Enter` / `Esc`), `4px`/`8px` spacing, and `≥ 44×44px` touch targets verified
- [ ] Accessibility (`axe` / Lighthouse) and unit/E2E UI tests pass after final edits
