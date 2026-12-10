"""Fluent 2-inspired light palette (UI/UX design section 9) and the contrast checks behind it.

Text colours are the AA-adjusted variants: #0F6CBD for links and DATA headings (#0078D4 fills the
global header behind white text, buttons,
selection bars, chart bars and borders), #835E09 for warning label text (#986F0B only for borders
and the
threshold rule). Not affiliated with Microsoft; "Fluent-inspired" names the design reference only.
"""

from __future__ import annotations

from pathlib import Path

CSS_PATH = Path(__file__).resolve().parent / "theme.css"

PALETTE = {
    "surface": "#FFFFFF",
    "workspace": "#F5F5F5",
    "sidebar": "#EBEBEB",
    "border": "#E0E0E0",
    "text": "#242424",
    "text_secondary": "#616161",
    "primary": "#0078D4",
    "brand_text": "#0F6CBD",
    "selected_bg": "#E5F1FB",
    "ai": "#6264A7",
    "success": "#107C10",
    "warning": "#986F0B",
    "warning_text": "#835E09",
    "error": "#C42B1C",
    "quote": "#424242",
    "subtle": "#FAFAFA",
    "neutral_bg": "#F0F0F0",
    "input_border": "#D1D1D1",
    "success_bg": "#DFF6DD",
    "warning_bg": "#FFF4CE",
    "error_bg": "#FDE7E9",
    "ai_bg": "#F3F3FA",
    "candidate_border": "#E6CF95",
    "chart_prior": "#A9C4E0",
    "chart_current": "#0078D4",
    "header_active": "#004E8C",  # selected data source in the blue header (white text)
    "quote_rule": "#C7C7C7",  # evidence quote rule (border only)
    "connector": "#8A8A8A",  # trace stage connector (decorative)
}

# (foreground, background) pairs used for text in the UI; each must reach WCAG AA 4.5:1.
TEXT_PAIRS = [
    ("text", "workspace"),
    ("text", "surface"),
    ("text", "sidebar"),
    ("text_secondary", "workspace"),
    ("text_secondary", "surface"),
    ("text_secondary", "sidebar"),
    ("brand_text", "workspace"),
    ("brand_text", "surface"),
    ("brand_text", "selected_bg"),
    ("ai", "workspace"),
    ("ai", "surface"),
    ("ai", "ai_bg"),
    ("success", "workspace"),
    ("success", "surface"),
    ("success", "success_bg"),
    ("warning_text", "warning_bg"),
    ("warning_text", "surface"),
    ("error", "workspace"),
    ("error", "surface"),
    ("error", "error_bg"),
    ("quote", "surface"),
    ("quote", "subtle"),
    ("text", "neutral_bg"),
    ("text_secondary", "neutral_bg"),
    ("text", "error_bg"),  # form error messages (M2)
    ("surface", "primary"),  # white text on primary buttons and the global header
    ("surface", "header_active"),  # selected data source in the header
]


def _channel(c: float) -> float:
    c /= 255
    return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4


def luminance(hex_colour: str) -> float:
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i : i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * _channel(r) + 0.7152 * _channel(g) + 0.0722 * _channel(b)


def contrast(fg: str, bg: str) -> float:
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def css() -> str:
    return CSS_PATH.read_text(encoding="utf-8")
