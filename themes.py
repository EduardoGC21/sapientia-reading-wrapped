"""
Single source of truth for the three minimalist themes designed with Astra 6.3
(Babel, Nature, Sci-Fi) and the restrained chatcn.dev + bencho.dev motion system.
"""

GOOGLE_FONTS_LINK = (
    "https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500"
    "&family=Inter:wght@400;500;600"
    "&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400"
    "&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,500;1,8..60,400"
    "&family=Space+Grotesk:wght@400;500;600&display=swap"
)

# Exact tokens from Astra 6.3 design specification (used in CSS and Canvas export)
THEME_META = {
    "babel": {
        "label": "Babel",
        "subtitle": "The infinite archive",
        "bg": "#F5F1E8",
        "surface": "#FCFAF5",
        "surface2": "#ECE7DD",
        "hairline": "#DCD5C9",
        "hairlineStrong": "#B9B0A1",
        "ink": "#211F1C",
        "inkSecondary": "#514D47",
        "inkMuted": "#6B635A",
        "accent": "#82382F",
        "accentSoft": "#EEE1D9",
        "chart": ["#412625", "#704039", "#93584A", "#A47060"],
        "displayFont": '"Newsreader", Georgia, "Times New Roman", serif',
    },
    "nature": {
        "label": "Nature",
        "subtitle": "The naturalist's archive",
        "bg": "#F6F6ED",
        "surface": "#FEFDF6",
        "surface2": "#E9EDDE",
        "hairline": "#D9DECF",
        "hairlineStrong": "#AAB59F",
        "ink": "#222D23",
        "inkSecondary": "#455244",
        "inkMuted": "#5E6958",
        "accent": "#425E36",
        "accentSoft": "#E3EAD8",
        "chart": ["#253E2E", "#435D3A", "#627648", "#778554"],
        "displayFont": '"Source Serif 4", Georgia, Cambria, serif',
    },
    "scifi": {
        "label": "Sci-Fi",
        "subtitle": "The architectural observatory",
        "bg": "#16191C",
        "surface": "#1C2024",
        "surface2": "#252B30",
        "hairline": "#343B42",
        "hairlineStrong": "#53606B",
        "ink": "#F0F3F5",
        "inkSecondary": "#C3CCD2",
        "inkMuted": "#9BA6AF",
        "accent": "#FF9862",
        "accentSoft": "#382B23",
        "chart": ["#EDF1F4", "#B6C3CB", "#93A3AF", "#748692"],
        "displayFont": '"Space Grotesk", "Segoe UI", Arial, sans-serif',
    },
}

THEME_TOKENS_CSS = """
:root {
  --sans: "Inter", "Segoe UI", system-ui, -apple-system, Arial, sans-serif;
  --mono: "IBM Plex Mono", "Cascadia Mono", Consolas, monospace;

  --page-width: 1280px;
  --gutter: clamp(20px, 5vw, 72px);
  --section-gap: clamp(56px, 7vw, 96px);
  --grid-gap: clamp(16px, 2vw, 28px);

  --ease-out: cubic-bezier(.23, 1, .32, 1);
  --ease-in-out: cubic-bezier(.77, 0, .175, 1);
  --ease-drawer: cubic-bezier(.32, .72, 0, 1);
}

/* I. THE LIBRARY OF BABEL (Default) */
[data-theme="babel"] {
  color-scheme: light;
  --bg: #F5F1E8;
  --surface: #FCFAF5;
  --surface-2: #ECE7DD;
  --hairline: #DCD5C9;
  --hairline-strong: #B9B0A1;
  --ink: #211F1C;
  --ink-secondary: #514D47;
  --ink-muted: #6B635A;
  --accent: #82382F;
  --accent-soft: #EEE1D9;
  --chart-1: #412625;
  --chart-2: #704039;
  --chart-3: #93584A;
  --chart-4: #A47060;
  --display: "Newsreader", Georgia, "Times New Roman", serif;
  --body: var(--sans);
  --literary: var(--display);
  --display-weight: 400;
  --display-tracking: -.035em;
  --label-tracking: .12em;
  --radius: 6px;
  --radius-sm: 3px;
  --radius-pill: 999px;
  --pattern-opacity: .06;
  --scrim: rgb(29 25 20 / .25);
  --cover-shadow: 0 5px 12px rgb(42 32 22 / .13);
}

/* II. THE NATURALIST'S ARCHIVE */
[data-theme="nature"] {
  color-scheme: light;
  --bg: #F6F6ED;
  --surface: #FEFDF6;
  --surface-2: #E9EDDE;
  --hairline: #D9DECF;
  --hairline-strong: #AAB59F;
  --ink: #222D23;
  --ink-secondary: #455244;
  --ink-muted: #5E6958;
  --accent: #425E36;
  --accent-soft: #E3EAD8;
  --chart-1: #253E2E;
  --chart-2: #435D3A;
  --chart-3: #627648;
  --chart-4: #778554;
  --display: "Source Serif 4", Georgia, Cambria, serif;
  --body: var(--sans);
  --literary: var(--display);
  --display-weight: 400;
  --display-tracking: -.03em;
  --label-tracking: .10em;
  --radius: 12px;
  --radius-sm: 6px;
  --radius-pill: 999px;
  --pattern-opacity: .028;
  --scrim: rgb(27 35 24 / .23);
  --cover-shadow: 0 5px 12px rgb(34 45 35 / .13);
}

/* III. THE OBSERVATORY (Architectural Sci-Fi) */
[data-theme="scifi"] {
  color-scheme: dark;
  --bg: #16191C;
  --surface: #1C2024;
  --surface-2: #252B30;
  --hairline: #343B42;
  --hairline-strong: #53606B;
  --ink: #F0F3F5;
  --ink-secondary: #C3CCD2;
  --ink-muted: #9BA6AF;
  --accent: #FF9862;
  --accent-soft: #382B23;
  --chart-1: #EDF1F4;
  --chart-2: #B6C3CB;
  --chart-3: #93A3AF;
  --chart-4: #748692;
  --display: "Space Grotesk", "Segoe UI", Arial, sans-serif;
  --body: var(--sans);
  --literary: "Source Serif 4", Georgia, serif;
  --display-weight: 500;
  --display-tracking: -.05em;
  --label-tracking: .14em;
  --radius: 3px;
  --radius-sm: 2px;
  --radius-pill: 5px;
  --pattern-opacity: .05;
  --scrim: rgb(0 0 0 / .44);
  --cover-shadow: 0 5px 12px rgb(0 0 0 / .30);
}
"""

HERO_PATTERNS_CSS = """
.hero-surface {
  position: relative;
  isolation: isolate;
  overflow: clip;
}
.hero-surface::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  opacity: var(--pattern-opacity);
  -webkit-mask-image: linear-gradient(105deg, transparent 22%, #000 85%);
  mask-image: linear-gradient(105deg, transparent 22%, #000 85%);
}
[data-theme="babel"] .hero-surface::before {
  background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 600 600' fill='none' stroke='%23211F1C' stroke-width='1'%3E%3Cpath d='M300 20 542 160 542 440 300 580 58 440 58 160Z M300 82 489 191 489 409 300 518 111 409 111 191Z M300 144 435 222 435 378 300 456 165 378 165 222Z M300 206 381 253 381 347 300 394 219 347 219 253Z M300 20V206 M542 160 381 253 M542 440 381 347 M300 580V394 M58 440 219 347 M58 160 219 253'/%3E%3C/svg%3E")
    right -40px center / min(52vw, 560px) auto no-repeat;
}
[data-theme="nature"] .hero-surface::before {
  background-image:
    repeating-linear-gradient(88deg, #222D23 0 1px, transparent 1px 5px),
    repeating-linear-gradient(2deg, #222D23 0 1px, transparent 1px 7px);
}
[data-theme="scifi"] .hero-surface::before {
  background-image:
    linear-gradient(#EDF1F4 1px, transparent 1px),
    linear-gradient(90deg, #EDF1F4 1px, transparent 1px);
  background-size: 48px 48px;
}
"""
