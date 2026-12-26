# Production UI Audit Checklist

Deep reference aligned with **WCAG 2.2 AA**, **Core Web Vitals**, **OWASP Client-Side Security**, and **Responsive Web Standards**.

---

## 1. Functional and Interactive Flows

- [ ] Every button, link, tab, accordion, and menu item triggers its intended action or navigation.
- [ ] Forms validate client-side and server-side errors clearly, preserve user input on failure, and disable/debounce submit buttons during in-flight requests.
- [ ] Modals, drawers, and popovers trap focus cleanly (or use native `<dialog>` / `popover`), close on `Esc` and backdrop click, and restore focus to the trigger element on close.
- [ ] Browser Back/Forward buttons and direct URL reloads preserve expected route, filter, and pagination state.

## 2. Accessibility (WCAG 2.2 AA)

- [ ] Semantic HTML elements (`<button>`, `<a href>`, `<nav>`, `<main>`, `<label for>`) are used instead of clickable `<div>`/`<span>` elements.
- [ ] Every form input has a visible `<label>` or `aria-label`; icon-only buttons have accessible names.
- [ ] Color contrast meets `≥ 4.5:1` for normal text and `≥ 3:1` for large text, icons, and focus indicators.
- [ ] Dynamic status updates (toasts, validation errors, loading completion) use `aria-live="polite"` or `role="alert"`.
- [ ] Animations respect `@media (prefers-reduced-motion: reduce)`.

## 3. Core Web Vitals and Asset Hygiene

- [ ] **LCP (`≤ 2.5s`)**: Hero images/fonts are preloaded or prioritized (`fetchpriority="high"`); no render-blocking third-party scripts.
- [ ] **INP (`≤ 200ms`)**: Heavy work is offloaded or debounced; no synchronous main-thread stalls on click/input.
- [ ] **CLS (`≤ 0.1`)**: Images/embeds declare `width`/`height` or `aspect-ratio`; skeletons match final component dimensions.
- [ ] Zero broken images (`naturalWidth > 0`), missing favicons, or `404` static assets.

## 4. Responsive and Cross-Viewport Resilience

- [ ] Tested at `375×812` (mobile), `768×1024` (tablet), and `1440×900` (desktop) with zero unintended horizontal scroll (`scrollWidth <= innerWidth`).
- [ ] Touch targets are at least `24×24px` (WCAG 2.2), with `44×44px` recommended on mobile.
- [ ] Long user-generated strings wrap or truncate cleanly (`overflow-wrap: anywhere` / `text-overflow: ellipsis`) without breaking cards or tables.

## 5. Client-Side Security and Privacy

- [ ] User/API content is escaped or sanitized before rendering (zero raw `innerHTML` / `v-html` / `dangerouslySetInnerHTML` with untrusted input).
- [ ] Works under Content-Security-Policy (no inline `eval()`, `javascript:` URLs, or unvetted third-party scripts).
- [ ] Sensitive tokens/PII are kept out of URL query strings, `localStorage`, and client-side console logs.
