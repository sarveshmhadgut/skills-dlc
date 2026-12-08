# Catppuccin Noir — Complete Color Library

Full semantic color reference combining the 10 core Catppuccin Noir tokens and the complete VS Code Noir customization palette.

---

## 1. Master Semantic Color Palette

| Category | Hex Code(s) | Alpha / RGBA Variants | Primary Role & Usages |
| :--- | :--- | :--- | :--- |
| **Pure Pitch Blacks** | `#000000`, `#000` | `#00000000`, `#0007` | Canvas background, title bar, activity bar, sidebar, panel backgrounds |
| **Deep Midnight / Noir Base** | `#0C0814` | — | Primary app/page midnight background |
| **Dark Onyx / Surface** | `#0B0B12`, `#11111A`, `#11111B` | `#0B0B1277` | Borders, sash grips, surface borders, inactive tab backgrounds, find matches |
| **Deep Plum / Elevated** | `#221834` | — | Elevated cards, popovers, active containers, modals |
| **Deep Muted Surfaces** | `#1A1428`, `#1D1E2C`, `#1F1D2F`, `#3F4158` | `#FFFFFF07` | Hover backgrounds, filter outlines, focus borders, active input option fills |
| **Signature Lavender** | `#A694F5`, `#B5A3FF` | `#B5A3FF20`, `#B5A3FF22`, `#B5A3FF33`, `#B5A3FF44`, `#B5A3FF55`, `#B5A3FF77`, `#B5A3FF88` | Signature UI accent: buttons, active tabs, cursor, link highlights, focus rings, brackets |
| **Electric Purple** | `#AF87FF` | `#AF87FF33`, `#5100FF33` | Active selections, keywords, language modifiers, active tabs, list selections |
| **Cobalt / Electric Blue** | `#347AFF` | — | High-contrast primary actions, interactive links, active indicators |
| **Soft Blue** | `#91A2FF` | `#91A2FF33` | Peek view result selection background |
| **Deep Indigo / Shadow** | `#4B4188` | — | Comments, documentation comments, deprecated token styling |
| **Sky / Cyan Blue** | `#7CD6FF` | `#7CD6FF88` | Functions, methods, terminal blue/cyan, chart blue, diagnostic info icons |
| **Mint / Seafoam Cyan** | `#80FFEA` | `#80FFEA15`, `#80FFEA16`, `#80FFEA44`, `#80FFEA88`, `#80FFEA99` | Classes, types, interfaces, git additions, verified badges, terminal green |
| **Soft Peach / Coral** | `#FAB387`, `#FCCEA1` | `#FCCEA177`, `#FCCEA188` | Numbers, booleans, constants, operators, chart orange |
| **Warm Cream / Butter** | `#FCE5AF`, `#FFE6B0` | `#FFE6B088`, `#FFE6B099` | Strings, string literals, warnings, terminal yellow, chart yellow, light bulbs |
| **Rosewater / Sand** | `#E9DAC1` | — | Namespaces, module scopes |
| **Pastel Pink / Rose** | `#FEB2D9`, `#FFA2B8` | `#FFA2B877`, `#FFA2B888`, `#FFA2B899` | Variables, parameters, properties, tags, error badges, conflicting git resources |
| **Soft Crimson / Error** | `#FF8282`, `#E6738F` | `#FF828215`, `#FF828216` | Syntax errors, deleted git lines, unexpected brackets, notebook error icons |
| **Ice / Crisp Foreground** | `#E0E8FF`, `#FFFFFF`, `#FFF`, `#F0F0FF` | `#FFFFFF` | Core text, active foregrounds, terminal text, button foregrounds |
| **Subtext / Muted Text** | `#CDD6F4`, `#C6D0F5`, `#C7C6F5` | `#CDD6F41A`, `#CDD6F477`, `#CDD6F47E`, `#CDD6F4AA`, `#CDD6F4B3` | Secondary text, inactive tabs, sidebars, line numbers, whitespace glyphs |
| **Dim Greys / Inactive** | `#8C8C8C`, `#777` | — | Ignored git resources, terminal black, ANSI bright black |

---

## 2. CSS Custom Properties (`:root`)

```css
:root {
  /* Surfaces */
  --cn-pitch: #000000;
  --cn-base: #0c0814;
  --cn-onyx: #0b0b12;
  --cn-surface-alt: #11111b;
  --cn-plum: #221834;
  --cn-hover: #1a1428;
  --cn-border: #3f4158;

  /* Text */
  --cn-text: #e0e8ff;
  --cn-text-bright: #ffffff;
  --cn-subtext: #cdd6f4;
  --cn-muted: #8c8c8c;

  /* Accents & Semantics */
  --cn-lavender: #a694f5;
  --cn-lavender-bright: #b5a3ff;
  --cn-purple: #af87ff;
  --cn-cobalt: #347aff;
  --cn-soft-blue: #91a2ff;
  --cn-indigo: #4b4188;
  --cn-sky: #7cd6ff;
  --cn-mint: #80ffea;
  --cn-peach: #fab387;
  --cn-cream: #fce5af;
  --cn-butter: #ffe6b0;
  --cn-sand: #e9dac1;
  --cn-pink: #feb2d9;
  --cn-rose: #ffa2b8;
  --cn-error: #ff8282;
  --cn-crimson: #e6738f;
}
```

---

## 3. JSON / Python Token Map

```json
{
  "surfaces": {
    "pitch": "#000000",
    "base": "#0C0814",
    "onyx": "#0B0B12",
    "surface": "#11111B",
    "plum": "#221834",
    "muted": "#1A1428",
    "border": "#3F4158"
  },
  "text": {
    "primary": "#E0E8FF",
    "bright": "#FFFFFF",
    "soft": "#F0F0FF",
    "subtext": "#CDD6F4",
    "muted": "#8C8C8C"
  },
  "accents": {
    "lavender": "#A694F5",
    "lavenderBright": "#B5A3FF",
    "purple": "#AF87FF",
    "cobalt": "#347AFF",
    "softBlue": "#91A2FF",
    "indigo": "#4B4188",
    "sky": "#7CD6FF",
    "mint": "#80FFEA",
    "peach": "#FAB387",
    "cream": "#FCE5AF",
    "butter": "#FFE6B0",
    "sand": "#E9DAC1",
    "pink": "#FEB2D9",
    "rose": "#FFA2B8",
    "error": "#FF8282",
    "crimson": "#E6738F"
  }
}
```
