"""Reusable KPI metric card component."""

from html import escape
import streamlit as st

from src.ui.theme import COLORS, RADIUS, SHADOWS, TYPOGRAPHY

_ACCENTS = {
    "blue": (COLORS["blue_800"], COLORS["blue_50"]),
    "teal": (COLORS["teal_700"], COLORS["teal_50"]),
    "success": (COLORS["success_text"], COLORS["success_bg"]),
    "navy": (COLORS["navy_900"], COLORS["bg_subtle"]),
}


def kpi_card(label: str, value: str | int, subtitle: str | None = None, accent: str = "blue"):
    """Render a clean SaaS-style KPI summary card."""
    accent_color, tint_bg = _ACCENTS.get(accent, _ACCENTS["blue"])
    subtitle_html = (
        f'<div style="color:{COLORS["text_muted"]}; font-size:0.78rem; margin-top:4px;">{escape(subtitle)}</div>'
        if subtitle
        else ""
    )
    html = (
        f'<div style="background:{COLORS["surface"]}; border:1px solid {COLORS["border"]}; '
        f'border-top:3px solid {accent_color}; border-radius:{RADIUS["md"]}; '
        f'padding:14px 16px; box-shadow:{SHADOWS["card"]}; margin-bottom:10px;">'
        f'<div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:6px;">'
        f'<span style="color:{COLORS["text_secondary"]}; font-size:0.8rem; font-weight:600; '
        f'text-transform:uppercase; letter-spacing:0.04em;">{escape(label)}</span>'
        f'<span style="width:10px; height:10px; border-radius:9999px; background:{tint_bg}; '
        f'border:2px solid {accent_color}; display:inline-block;"></span>'
        f'</div>'
        f'<div style="font-family:{TYPOGRAPHY["heading_font"]}; color:{COLORS["navy_900"]}; '
        f'font-size:1.65rem; font-weight:800; line-height:1.15;">{escape(str(value))}</div>'
        f'{subtitle_html}'
        f'</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
