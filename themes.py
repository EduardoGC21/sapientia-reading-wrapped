"""
Single source of truth for the Babel minimalist design system:
- Warm limestone archival palette with oxidized oxblood accent
- Swiss Helvetica Neo-Grotesque typography with a strict 4-step size scale
- Restrained chatcn.dev + bencho.dev motion curves
"""

GOOGLE_FONTS_LINK = (
    "https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap"
)

BABEL_THEME = {
    "label": "Babel",
    "bg": "#F5F1E8",
    "surface": "#FCFAF5",
    "surface2": "#ECE7DD",
    "hairline": "#DCD5C9",
    "hairlineStrong": "#B9B0A1",
    "ink": "#1C1B19",
    "inkSecondary": "#524E48",
    "inkMuted": "#736B61",
    "accent": "#82382F",
    "accentSoft": "#EFE2DA",
    "chart": ["#3F2524", "#704039", "#945B4D", "#AC7B6B"],
}

BABEL_TOKENS_CSS = """
:root {
  color-scheme: light;

  /* Babel Limestone Palette */
  --bg: #F5F1E8;
  --surface: #FCFAF5;
  --surface-2: #ECE7DD;
  --hairline: #DCD5C9;
  --hairline-strong: #B9B0A1;
  --ink: #1C1B19;
  --ink-secondary: #524E48;
  --ink-muted: #736B61;
  --accent: #82382F;
  --accent-soft: #EFE2DA;

  --chart-1: #3F2524;
  --chart-2: #704039;
  --chart-3: #945B4D;
  --chart-4: #AC7B6B;

  /* Swiss Neo-Grotesque Typography — Strictly 4 Sizes */
  --font: "Helvetica Neue", Helvetica, "Inter", Arial, sans-serif;
  --t-display: clamp(40px, 5vw, 60px);
  --t-heading: 24px;
  --t-body: 14px;
  --t-meta: 11px;

  /* Geometry & Layout */
  --page-width: 1240px;
  --gutter: clamp(20px, 5vw, 72px);
  --section-gap: clamp(56px, 7vw, 88px);
  --radius: 6px;
  --radius-sm: 3px;
  --radius-pill: 999px;
  --scrim: rgb(28 24 19 / .28);
  --cover-shadow: 0 5px 14px rgb(42 32 22 / .13);

  /* chatcn.dev Motion Curves */
  --ease-out: cubic-bezier(.23, 1, .32, 1);
  --ease-in-out: cubic-bezier(.77, 0, .175, 1);
  --ease-drawer: cubic-bezier(.32, .72, 0, 1);
}
"""
