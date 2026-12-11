from html import escape
import streamlit as st

from src.ui.theme import COLORS, RADIUS, TYPOGRAPHY


_BRAND_BADGE_SVG = (
    '<svg width="46" height="46" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg">'
    f'<rect width="52" height="52" rx="14" fill="{COLORS["blue_800"]}"/>'
    '<path d="M26 13L10 20.5L26 28L42 20.5L26 13Z" stroke="#FFFFFF" stroke-width="2.4" stroke-linejoin="round"/>'
    '<path d="M16 24V33.5C16 36.2 20.5 39 26 39C31.5 39 36 36.2 36 33.5V24" stroke="#93C5FD" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="40" cy="29" r="2.2" fill="#93C5FD"/>'
    '</svg>'
)


def header_home():
    html = (
        '<div style="display:flex; flex-direction:column; align-items:center; justify-content:center; '
        'margin-bottom:14px; margin-top:6px; gap:10px;">'
        '<div style="display:flex; align-items:center; gap:12px;">'
        f'{_BRAND_BADGE_SVG}'
        '<div style="text-align:left; line-height:1.15;">'
        f'<div style="font-family:{TYPOGRAPHY["heading_font"]}; font-size:1.75rem; font-weight:800; '
        f'color:{COLORS["navy_900"]}; letter-spacing:-0.02em;">SnapClass</div>'
        f'<div style="font-size:0.82rem; font-weight:600; color:{COLORS["blue_800"]};">AI Classroom Attendance</div>'
        '</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def header_dashboard(portal_label: str = "AI Attendance Portal"):
    html = (
        '<div style="display:flex; align-items:center; justify-content:flex-start; gap:12px; padding:4px 0;">'
        f'{_BRAND_BADGE_SVG}'
        '<div style="line-height:1.2;">'
        f'<div style="font-family:{TYPOGRAPHY["heading_font"]}; font-size:1.45rem; font-weight:800; '
        f'color:{COLORS["blue_800"]}; margin:0;">SnapClass</div>'
        f'<div style="color:{COLORS["text_muted"]}; font-size:0.84rem; margin-top:2px;">{escape(portal_label)}</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def user_profile_chip(name: str, role_label: str = "Faculty"):
    """Render a compact avatar chip with user initials, name, and role badge."""
    clean_name = (name or "User").strip()
    parts = [p for p in clean_name.split() if p]
    if len(parts) >= 2:
        initials = (parts[0][0] + parts[-1][0]).upper()
    elif parts:
        initials = parts[0][:2].upper()
    else:
        initials = "SC"

    html = (
        '<div style="display:flex; align-items:center; justify-content:flex-end; gap:10px; padding:4px 0;">'
        f'<div style="text-align:right; line-height:1.2;">'
        f'<div style="color:{COLORS["navy_900"]}; font-size:0.92rem; font-weight:700;">{escape(clean_name)}</div>'
        f'<div style="color:{COLORS["text_muted"]}; font-size:0.76rem; font-weight:600;">{escape(role_label)}</div>'
        '</div>'
        f'<div style="width:38px; height:38px; border-radius:{RADIUS["pill"]}; '
        f'background:{COLORS["blue_50"]}; border:1.5px solid {COLORS["blue_200"]}; '
        f'color:{COLORS["blue_800"]}; display:flex; align-items:center; justify-content:center; '
        f'font-family:{TYPOGRAPHY["heading_font"]}; font-weight:700; font-size:0.85rem; flex-shrink:0;">'
        f'{escape(initials)}</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
