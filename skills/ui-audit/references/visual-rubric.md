# Visual Design and Layout Audit Rubric

Production reference thresholds for `ui-visual-audit`.

## 1. Spacing and Grid Scale (`4px` / `8px` System)

| Token Step | Value | Typical Use |
| :--- | :--- | :--- |
| `xs` | `4px` | Icon-to-badge gap, tight inline separation |
| `sm` | `8px` | Icon-to-label gap, compact control padding |
| `md` | `12px` – `16px` | Form field padding, list item gap, tight card padding |
| `lg` | `20px` – `24px` | Standard card padding, grid gutters, section inner gaps |
| `xl` | `32px` – `48px` | Section-to-section rhythm, page header spacing |
| `2xl` | `64px+` | Hero/page-level breathing room |

**Rule of proximity**: Internal element padding must be `≤` the external gap
between sibling cards/sections so grouped items read as a unit.

## 2. Sizing, Measure and Hit Targets

- **Touch / Click Targets**: `≥ 44×44px` (WCAG 2.5.5 / Apple HIG / Material) for
  primary mobile/touch actions; `≥ 24×24px` minimum (WCAG 2.5.8 AA) for dense
  desktop toolbars.
- **Line Length (Measure)**: `60ch – 75ch` (`~550px – 720px`) for readable prose;
  never let paragraphs span `1200px+` uncontained.
- **Control Heights**: Align paired inputs and buttons in the same row to an
  identical height (e.g., `36px` compact, `40px` default, `44px` touch).
- **Concentric Border Radius**: When nesting a rounded element inside a padded
  container, set `R_outer = R_inner + padding` (e.g., `8px` inner button +
  `8px` card padding = `16px` outer card radius).

## 3. Typography and Alignment

- **Type Scale**: Maintain clear step ratios (`≥ 1.2×` between adjacent levels:
  e.g., `12px` caption, `14px` body/UI, `16px` lead, `20px` card/section
  heading, `24–32px` page title).
- **Line Height**: `1.1–1.25` for headings (`letter-spacing: -0.01em` to
  `-0.02em` on large display), `1.45–1.6` for body text, `1.0–1.2` for single-line
  buttons/badges.
- **Numeric Alignment**: Always set `font-variant-numeric: tabular-nums` on
  tables, prices, timestamps, progress counters, and KPI cards.
- **Optical Centering**: Triangular/asymmetric icons (play, chevron, send)
  frequently need `1–2px` optical offset inside circular or square containers.

## 4. Common Visual Anti-Patterns to Flag

- **Magic-number spacing**: Mixing `11px`, `15px`, `17px`, `22px` across sibling
  components instead of design tokens.
- **Orphaned alignment**: Card titles or action footers at different vertical
  positions in a multi-column grid (fix with `display: flex; flex-direction: column`
  and `margin-top: auto` on the footer).
- **Competing primary buttons**: Multiple solid primary-colored CTAs in the same
  viewport/modal; demote secondary actions to outline or ghost variants.
- **Unconstrained flex children**: Missing `min-width: 0` on flex items
  containing `text-overflow: ellipsis`, causing layouts to blow past container
  bounds.
