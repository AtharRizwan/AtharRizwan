"""Shared palette and font helpers for the profile SVGs (stdlib only).

The colours come from the design tokens of athar-rizwan.dev so the GitHub
profile and the portfolio read as one thing.
"""

import base64
import re
from pathlib import Path
from xml.sax.saxutils import escape

NAVY = "#0D1424"         # panel background
SURFACE = "#141D31"      # status bar, chart bands
LINE = "#253352"         # borders, grid
LINE_STRONG = "#3A4D75"  # axes, muted strokes
PRIMARY = "#2B5FD9"      # badges, active window
BRIGHT = "#5B8DEF"       # prompt, chart line, cat
SKY = "#8FB3F5"          # highlights
INK = "#E7ECF6"          # main text on navy
INK_SOFT = "#B6C2D9"     # secondary text
MUTED = "#8593B0"        # labels, dates

FONT_FAMILY = "JBMono"
# JetBrains Mono advances every glyph by 0.6 em, which is what lets the
# typing animation reveal exactly one character per step.
CHAR_WIDTH_EM = 0.6

_FONT_DIR = Path(__file__).parent / "fonts"
ICONS = Path(__file__).parent / "icons"   # Simple Icons (CC0), one <path> each


def font_face_css() -> str:
    """@font-face rules with the ASCII subsets embedded as data URIs.

    An SVG shown through <img> cannot fetch external fonts, so the font has to
    travel inside the file.
    """
    rules = []
    for weight, name in ((400, "Regular"), (700, "Bold")):
        data = (_FONT_DIR / f"JetBrainsMono-{name}-ascii.woff2").read_bytes()
        b64 = base64.b64encode(data).decode("ascii")
        rules.append(
            f"@font-face{{font-family:{FONT_FAMILY};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "\n".join(rules)


def icon_path(slug: str) -> str:
    """Path data of scripts/icons/<slug>.svg (24x24 viewBox)."""
    svg = (ICONS / f"{slug}.svg").read_text(encoding="utf-8")
    m = re.search(r'<path d="([^"]+)"', svg)
    if not m:
        raise SystemExit(f"no path in {slug}.svg")
    return m.group(1)


def text_width(text: str, size: float) -> float:
    return len(text) * size * CHAR_WIDTH_EM


def esc(text: str) -> str:
    return escape(text, {'"': "&quot;"})
