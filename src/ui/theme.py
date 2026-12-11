"""Centralized design tokens and safe HTML helpers for SnapClass UI."""

from html import escape
import streamlit as st

COLORS = {
    "navy_950": "#0B1220",
    "navy_900": "#0F172A",
    "navy_800": "#1E293B",
    "blue_900": "#1E3A8A",
    "blue_800": "#1E40AF",
    "blue_700": "#1D4ED8",
    "blue_600": "#2563EB",
    "blue_200": "#BFDBFE",
    "blue_100": "#DBEAFE",
    "blue_50": "#EFF6FF",
    "teal_700": "#0F766E",
    "teal_200": "#99F6E4",
    "teal_50": "#F0FDFA",
    "bg_page": "#F4F7FB",
    "bg_subtle": "#F8FAFC",
    "surface": "#FFFFFF",
    "border": "#E2E8F0",
    "border_strong": "#CBD5E1",
    "text_primary": "#0F172A",
    "text_secondary": "#475569",
    "text_muted": "#64748B",
    "success_bg": "#ECFDF5",
    "success_border": "#A7F3D0",
    "success_text": "#047857",
    "warning_bg": "#FFFBEB",
    "warning_border": "#FDE68A",
    "warning_text": "#B45309",
    "danger_bg": "#FEF2F2",
    "danger_border": "#FECACA",
    "danger_text": "#B91C1C",
}

TYPOGRAPHY = {
    "heading_font": "'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif",
    "body_font": "'Inter', -apple-system, BlinkMacSystemFont, sans-serif",
}

RADIUS = {
    "sm": "8px",
    "md": "12px",
    "lg": "16px",
    "xl": "20px",
    "pill": "9999px",
}

SPACING = {
    "xs": "0.375rem",
    "sm": "0.75rem",
    "md": "1.25rem",
    "lg": "1.75rem",
    "xl": "2.5rem",
}

SHADOWS = {
    "card": "0 2px 10px rgba(15, 23, 42, 0.05)",
    "elevated": "0 8px 24px rgba(15, 23, 42, 0.07)",
}

_BADGE_VARIANTS = {
    "info": (COLORS["blue_50"], COLORS["blue_200"], COLORS["blue_800"]),
    "success": (COLORS["success_bg"], COLORS["success_border"], COLORS["success_text"]),
    "warning": (COLORS["warning_bg"], COLORS["warning_border"], COLORS["warning_text"]),
    "danger": (COLORS["danger_bg"], COLORS["danger_border"], COLORS["danger_text"]),
    "neutral": (COLORS["bg_subtle"], COLORS["border"], COLORS["text_secondary"]),
}


def badge_html(label: str, variant: str = "info") -> str:
    """Return an escaped pill badge HTML string."""
    bg, border, text = _BADGE_VARIANTS.get(variant, _BADGE_VARIANTS["neutral"])
    return (
        f'<span style="display:inline-flex; align-items:center; gap:5px; '
        f'background:{bg}; color:{text}; border:1px solid {border}; '
        f'padding:3px 10px; border-radius:{RADIUS["pill"]}; font-size:0.78rem; '
        f'font-weight:600; line-height:1.3;">{escape(str(label))}</span>'
    )


def render_section_header(title: str, subtitle: str | None = None):
    """Render a consistent section heading with optional muted caption."""
    st.subheader(title)
    if subtitle:
        st.caption(subtitle)
