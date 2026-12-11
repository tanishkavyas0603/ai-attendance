from html import escape
import streamlit as st

from src.ui.theme import COLORS, RADIUS, SHADOWS, TYPOGRAPHY


def subject_card(name, code, section, stats=None, footer_callback=None, accent_color=None):
    bar_color = accent_color or COLORS["blue_800"]
    stats_html = ""
    if stats:
        pills = "".join(
            f'<div style="background:{COLORS["bg_subtle"]}; color:{COLORS["navy_800"]}; '
            f'border:1px solid {COLORS["border"]}; padding:6px 12px; border-radius:{RADIUS["sm"]}; '
            f'font-size:0.84rem; font-weight:500;">{escape(str(icon))} '
            f'<b style="color:{COLORS["navy_900"]};">{escape(str(value))}</b> {escape(str(label))}</div>'
            for icon, label, value in stats
        )
        stats_html = f'<div style="display:flex; gap:8px; flex-wrap:wrap;">{pills}</div>'

    html = (
        f'<div style="background:{COLORS["surface"]}; border:1px solid {COLORS["border"]}; '
        f'border-left:5px solid {bar_color}; padding:18px 20px; border-radius:{RADIUS["md"]}; '
        f'box-shadow:{SHADOWS["card"]}; margin-bottom:10px;">'
        f'<div style="display:flex; justify-content:space-between; align-items:flex-start; gap:10px; flex-wrap:wrap;">'
        f'<h3 style="margin:0; font-family:{TYPOGRAPHY["heading_font"]}; color:{COLORS["navy_900"]}; '
        f'font-size:1.15rem; line-height:1.3;">{escape(str(name))}</h3>'
        f'<span style="background:{COLORS["blue_50"]}; color:{COLORS["blue_800"]}; font-weight:700; '
        f'padding:3px 10px; border-radius:{RADIUS["sm"]}; border:1px solid {COLORS["blue_200"]}; '
        f'font-size:0.8rem;">{escape(str(code))}</span>'
        f'</div>'
        f'<p style="color:{COLORS["text_secondary"]}; margin:8px 0 14px 0; font-size:0.9rem;">'
        f'Section: <b style="color:{COLORS["navy_900"]};">{escape(str(section))}</b></p>'
        f'{stats_html}'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()
