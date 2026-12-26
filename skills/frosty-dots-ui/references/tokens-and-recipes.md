# Frosty Dots UI: Tokens and Reference Recipes

## 1. Core `:root` Design Tokens

```css
:root {
    color-scheme: dark;
    interpolate-size: allow-keywords;

    /* Elevation Scale */
    --bg-deep: #050505;
    --bg-panel: #0c0c0c;
    --bg-surface: #151515;
    --bg-surface-hover: #1c1c1c;
    --bg-surface-elevated: #1c1c1c;
    --bg-surface-elevated-hover: #252525;

    /* Mocha Accents */
    --mocha-white: #F8F6FC;
    --mocha-mauve: #C084FC;
    --mocha-lavender: #afa5ff;
    --mocha-lavender-light: #d2d2ff;
    --mocha-lavender-dark: #9688ff;
    --mocha-lavender-obsidian: #231f3e;
    --mocha-teal: #91ffed;
    --mocha-sapphire: #7dd6ff;

    /* Y-O-G-B-P Semantic Palette */
    --color-y: #fff3ba;
    --color-o: #ffe2c6;
    --color-g: #91ffed;
    --color-b: #9ad8ff;
    --color-p: #B5A3FF;
    --miss: #F69597;
    --accent: #B5A3FF;

    /* Foregrounds */
    --primary: #F8F6FC;
    --secondary: #e0e8ff;
    --muted: #9E95B8;
    --dim: #4B4188;

    /* Halftone & Glass Tokens */
    --halftone-cell: 2.5px;
    --canvas-halftone-cell: 2.5px;
    --halftone-contrast: 7;
    --radius-lg: 12px;
    --radius: 10px;
    --radius-sm: 8px;
    --in-oklab: ;

    --glass-blur: blur(28px) saturate(175%) brightness(1.06);
    --glass-blur-sm: blur(16px) saturate(155%) brightness(1.04);
    --glass-rim: #d2d2ff16;
    --glass-highlight: #d2d2ff29;
    --glass-sheen: #d2d2ff11;
}

@supports (background: linear-gradient(in oklab, white, black)) {
    :root {
        --in-oklab: in oklab;
    }
}
```

## 2. 6-Layer Cumulative Progressive Header Blur

```css
header {
    position: fixed;
    top: 0;
    inset-inline: 0;
    z-index: 30;
    overflow: visible;
    padding: 1.15rem max(2%, calc((100% - 1620px) / 2)) 2rem;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 1rem;
    flex-wrap: wrap;
}

header::before {
    content: '';
    position: absolute;
    inset: 0 0 -24px 0;
    z-index: 1;
    pointer-events: none;
    background:
        radial-gradient(ellipse 38% 85% at 8% 0% var(--in-oklab), color-mix(in oklab, var(--mocha-lavender) 11%, transparent) 0%, transparent 100%),
        linear-gradient(to bottom var(--in-oklab), color-mix(in oklab, var(--bg-deep) 46%, transparent) 0%, color-mix(in oklab, var(--bg-deep) 36%, transparent) 38%, color-mix(in oklab, var(--bg-panel) 22%, transparent) 64%, color-mix(in oklab, var(--bg-panel) 8%, transparent) 84%, transparent 100%);
}

.header-blur { position: absolute; inset: 0 0 -24px 0; z-index: 0; pointer-events: none; }
.header-blur > span { position: absolute; inset: 0; pointer-events: none; }
.header-blur > span:nth-child(1) { backdrop-filter: blur(1px);  mask-image: linear-gradient(to top, transparent 4%,  black 26%); }
.header-blur > span:nth-child(2) { backdrop-filter: blur(2px);  mask-image: linear-gradient(to top, transparent 16%, black 40%); }
.header-blur > span:nth-child(3) { backdrop-filter: blur(4px);  mask-image: linear-gradient(to top, transparent 28%, black 54%); }
.header-blur > span:nth-child(4) { backdrop-filter: blur(8px);  mask-image: linear-gradient(to top, transparent 40%, black 68%); }
.header-blur > span:nth-child(5) { backdrop-filter: blur(12px); mask-image: linear-gradient(to top, transparent 52%, black 80%); }
.header-blur > span:nth-child(6) { backdrop-filter: blur(16px); mask-image: linear-gradient(to top, transparent 64%, black 92%); }
```

## 3. Inverted `5px` Halftone and Water Ripple Recipe

```css
@property --ripple-r { syntax: '<length>'; inherits: true; initial-value: 0px; }
@property --ripple-w { syntax: '<length>'; inherits: true; initial-value: 35px; }
@property --ripple-l { syntax: '<length>'; inherits: true; initial-value: 60px; }

:is(.btn-halftone, .btn-ripple) {
    --halftone-cell: 5px;
    position: absolute;
    inset: 0;
    border-radius: inherit;
    overflow: hidden;
    isolation: isolate;
    pointer-events: none;
    z-index: 0;
    mix-blend-mode: multiply;
}

:is(.btn-halftone, .btn-ripple)::before {
    content: '';
    position: absolute;
    inset: 0;
    background-color: #000;
    background-image:
        radial-gradient(circle closest-side, #fff 0%, #dcdcdc 30%, #646464 64%, #000 92%),
        radial-gradient(circle 50px at var(--btn-x, -9999px) var(--btn-y, -9999px), #fff 0%, #dcdcdc 28%, #b6b6b6 58%, #969696 92%, #969696 100%);
    background-size: var(--halftone-cell) var(--halftone-cell), 100% 100%;
    background-blend-mode: multiply, normal;
    filter: contrast(var(--halftone-contrast)) invert(1);
}

:is(.btn-halftone, .btn-ripple)::after {
    content: '';
    position: absolute;
    inset: 0;
    background: var(--mocha-lavender-obsidian);
    mix-blend-mode: screen;
}
```

## 4. Top-Anchored WebGL2 Expressive Flow (GLSL Fragment Core)

```glsl
float hash21(vec2 p) {
    p = fract(p * vec2(123.34, 456.21));
    p += dot(p, p + 45.32);
    return fract(p.x * p.y);
}

float noise(vec2 p) {
    vec2 i = floor(p);
    vec2 f = fract(p);
    vec2 u = f * f * (3.0 - 2.0 * f);
    return mix(
        mix(hash21(i), hash21(i + vec2(1.0, 0.0)), u.x),
        mix(hash21(i + vec2(0.0, 1.0)), hash21(i + vec2(1.0, 1.0)), u.x),
        u.y
    );
}

float fluidNoise(vec2 p) {
    return 0.65 * noise(p) + 0.35 * noise(p * 1.85 + vec2(11.3, 7.1));
}

vec3 geminiPalette(float t) {
    vec3 cBlue   = vec3(0.259, 0.522, 0.957);
    vec3 cCyan   = vec3(0.325, 0.765, 0.965);
    vec3 cViolet = vec3(0.608, 0.447, 0.796);
    vec3 cCoral  = vec3(0.851, 0.396, 0.439);
    vec3 cAmber  = vec3(0.949, 0.659, 0.475);

    float x = fract(t) * 5.0;
    if (x < 1.0) return mix(cBlue, cViolet, smoothstep(0.0, 1.0, x));
    if (x < 2.0) return mix(cViolet, cCoral, smoothstep(0.0, 1.0, x - 1.0));
    if (x < 3.0) return mix(cCoral, cAmber, smoothstep(0.0, 1.0, x - 2.0));
    if (x < 4.0) return mix(cAmber, cCyan, smoothstep(0.0, 1.0, x - 3.0));
    return mix(cCyan, cBlue, smoothstep(0.0, 1.0, x - 4.0));
}

void main() {
    vec2 cellIdx = floor(gl_FragCoord.xy / u_cell);
    vec2 cellCenter = (cellIdx + 0.5) * u_cell;
    vec2 uv = cellCenter / u_res;
    float aspect = u_res.x / max(u_res.y, 1.0);

    float t = u_time * 0.48;
    float x = uv.x * aspect;
    float flow = t * 0.34 + 0.10 * sin(t * 0.65);

    float warp = fluidNoise(vec2(x * 0.65 - flow * 0.6, t * 0.18));
    float swell1 = 0.5 + 0.5 * sin(x * 2.4 - flow * 2.2 + warp * 1.4);
    float swell2 = 0.5 + 0.5 * sin(x * 3.9 - flow * 3.1 + 1.7 - warp * 1.1);
    float swell3 = 0.5 + 0.5 * sin(x * 1.5 + flow * 1.1 + 3.1);
    float waterCrest = 0.48 * swell1 + 0.32 * swell2 + 0.20 * swell3;

    float presence = smoothstep(0.0, 1.0, u_presence);
    float edgeTaper = smoothstep(0.0, 0.14, uv.x) * smoothstep(1.0, 0.86, uv.x);
    float waveHeight = 2.0 * (0.14 + 0.22 * waterCrest + 0.05 * warp) * mix(0.65, 1.0, edgeTaper) * mix(0.25, 1.0, presence);
    float topDist = 1.0 - uv.y;
    float topMask = pow(1.0 - smoothstep(0.0, max(waveHeight, 0.001), topDist), 1.75) * mix(0.45, 1.0, edgeTaper);

    float caustic = fluidNoise(vec2(x * 1.35 - flow * 0.9, topDist * 3.2 - t * 0.28));
    float shimmer = 0.80 + 0.24 * smoothstep(0.25, 0.85, caustic);
    float intensity = clamp(topMask * shimmer * presence, 0.0, 1.0);

    vec2 local = (gl_FragCoord.xy - cellCenter) / (0.5 * u_cell);
    float dotRadius = sqrt(intensity) * 0.90;
    float dotAlpha = 1.0 - smoothstep(dotRadius - 0.28, dotRadius + 0.18, length(local));

    float colorPhase = uv.x * 0.82 - t * 0.18 + 0.18 * swell1 + 0.12 * caustic;
    vec3 col = mix(geminiPalette(colorPhase), vec3(1.0), 0.12 * smoothstep(0.65, 1.0, intensity));

    float alpha = dotAlpha * smoothstep(0.0, 0.58, intensity) * presence;
    outColor = vec4(col * alpha, alpha);
}
```

## 5. 3-Layer `.panel-inner` Frosted Glass Recipe

```css
.panel-inner {
    background-color: transparent;
    background-image:
        linear-gradient(160deg var(--in-oklab), var(--glass-sheen) 0%, transparent 45%),
        radial-gradient(ellipse 205px 240px at 0% 0% var(--in-oklab), color-mix(in oklab, var(--panel-surface) 42%, transparent) 0%, color-mix(in oklab, var(--panel-bg) 34%, transparent) 64%, transparent 92%),
        linear-gradient(180deg var(--in-oklab), color-mix(in oklab, var(--panel-bg) 38%, transparent) 0%, color-mix(in oklab, var(--panel-bg) 32%, transparent) 100%);
    backdrop-filter: var(--glass-blur);
    -webkit-backdrop-filter: var(--glass-blur);
    box-shadow:
        inset 0 1px 0 var(--glass-highlight),
        inset 0 0 0 1px var(--glass-rim);
}
```

## 6. Sticky Query Composer (`.composer-dock`, `.query-input-wrap`, `.query-textarea`)

```css
.composer-dock {
    position: sticky;
    bottom: var(--layout-bottom-gap);
    margin-block-start: auto;
    inline-size: 100%;
    z-index: 20;
    display: flex;
    flex-direction: column;
    gap: 0.65rem;
}

.chat-composer {
    --panel-accent: var(--mocha-white);
    --panel-accent-main: var(--mocha-lavender);
    --panel-accent-dark: var(--mocha-lavender-dark);
    --panel-accent-hover: var(--mocha-white);
    --panel-bg: color-mix(in oklab, var(--bg-panel) 96%, var(--mocha-white));
    --panel-surface: color-mix(in oklab, var(--bg-surface) 94%, var(--mocha-white));
    --panel-surface-elevated: color-mix(in oklab, var(--bg-surface-elevated) 90%, var(--mocha-white));

    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    gap: 0.75rem;
}

.chat-composer .query-input-wrap {
    --panel-accent: var(--mocha-lavender-dark);
    --panel-accent-hover: var(--mocha-lavender);
    --panel-bg: color-mix(in oklab, var(--bg-panel) 98.5%, var(--panel-accent));
    --panel-surface: color-mix(in oklab, var(--bg-surface) 97%, var(--panel-accent));
}

.query-input-wrap {
    --btn-x: -9999px;
    --btn-y: -9999px;
    position: relative;
    flex: 1 1 240px;
    min-inline-size: 0;
    min-block-size: 3rem;
    display: flex;
    align-items: center;
    overflow: hidden;
    border-radius: var(--radius);
    background: color-mix(in oklab, var(--mocha-lavender-dark) 5%, color-mix(in oklab, var(--bg-deep) 100%, transparent));
    backdrop-filter: var(--glass-blur-sm);
    -webkit-backdrop-filter: var(--glass-blur-sm);
    box-shadow: var(--shadow-surface);
    transition: background 0.18s ease, border-color 0.18s ease, box-shadow 0.18s ease;
}

.query-input-wrap > .panel-halftone {
    border-radius: inherit;
    opacity: 0.22;
}

.query-input-wrap > :not(.panel-halftone, .btn-halftone, .btn-ripple) {
    position: relative;
    z-index: 1;
}

.query-input-wrap:hover:not(.is-hover-suppressed) {
    background: color-mix(in oklab, var(--mocha-white) 13%, color-mix(in oklab, var(--bg-deep) 56%, transparent));
    border-color: color-mix(in oklab, var(--panel-accent-hover) 28%, var(--glass-rim));
    box-shadow:
        0 2px 10px rgba(0, 0, 0, 0.24),
        inset 0 1px 0 color-mix(in oklab, var(--mocha-white) 14%, var(--glass-highlight) 55%);
}

.query-input-wrap:focus-within {
    background: color-mix(in oklab, var(--mocha-white) 15%, color-mix(in oklab, var(--bg-deep) 54%, transparent));
    border-color: color-mix(in oklab, var(--panel-accent-hover) 45%, var(--glass-rim));
    box-shadow:
        0 2px 12px rgba(0, 0, 0, 0.28),
        inset 0 1px 0 color-mix(in oklab, var(--mocha-white) 16%, var(--glass-highlight) 60%);
}

.query-input-wrap:has(.query-textarea:focus-visible) {
    outline: none;
}

.query-textarea {
    display: block;
    field-sizing: content;
    width: 100%;
    height: auto;
    min-block-size: 100%;
    max-block-size: 10lh;
    background: transparent;
    border: none;
    border-radius: inherit;
    color: var(--secondary);
    padding: 0.7rem 1rem;
    font-family: var(--font-body);
    font-size: 1rem;
    resize: none;
    outline: none;
    transition: color 0.18s ease;
    line-height: 1.5;
}

.query-textarea::selection {
    background: color-mix(in oklab, var(--mocha-lavender) 38%, transparent);
    color: var(--primary);
}

.query-textarea::placeholder {
    color: color-mix(in oklab, var(--panel-accent) 45%, var(--muted));
}
```

## 7. Compact Round-Button Ripple (`ripple-wave-round`)

```css
:is(.sidebar-toggle, .sidebar-reopen, .attach-btn, .send-btn, .msg-copy-btn).is-rippling .btn-halftone {
    transition: opacity 0.2s ease;
}

:is(.sidebar-toggle, .sidebar-reopen, .attach-btn, .send-btn, .msg-copy-btn).is-rippling .btn-ripple {
    animation: ripple-wave-round 450ms ease-out forwards;
}

@keyframes ripple-wave-round {
    0% { --ripple-r: 0px; --ripple-w: 14px; --ripple-l: 22px; opacity: 0.48; }
    55% { --ripple-r: 36px; --ripple-w: 18px; --ripple-l: 28px; opacity: 0.36; }
    100% { --ripple-r: 64px; --ripple-w: 22px; --ripple-l: 34px; opacity: 0; }
}
```

## 8. Halftone-Masked Indeterminate Stepper (`progress.stepper-progress`)

```css
progress.stepper-progress {
    position: absolute;
    inset: 0;
    z-index: 0;
    appearance: none;
    border: 0 solid;
    overflow: clip;
    container-type: inline-size;
    inline-size: 100%;
    block-size: 100%;
    border-radius: inherit;
    background: transparent;
    pointer-events: none;
    mask-image: radial-gradient(circle closest-side, #000 0%, #000 42%, transparent 72%);
    mask-size: var(--halftone-cell) var(--halftone-cell);
    mask-repeat: repeat;
    --progress-bar-indeterminate-size: 68%;
    --progress-bar-indeterminate-animation-duration: 1.3s;
}

progress.stepper-progress::-webkit-progress-bar {
    background: transparent;
}

progress.stepper-progress::-webkit-progress-value,
progress.stepper-progress::-moz-progress-bar {
    background: linear-gradient(90deg var(--in-oklab), transparent, color-mix(in oklab, var(--panel-accent) 44%, transparent), transparent);
    animation: progress-bar-indeterminate var(--progress-bar-indeterminate-animation-duration) infinite linear;
}

@keyframes progress-bar-indeterminate {
    from, to { inline-size: var(--progress-bar-indeterminate-size); margin-right: auto; }
    from { translate: -100%; }
    to { translate: 100cqi; }
}
```
