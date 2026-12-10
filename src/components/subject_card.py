import streamlit as st


def subject_card(name, code, section, stats=None, footer_callback=None):
    stats_html = ""
    if stats:
        pills = "".join(
            f'<div style="background:#F8FAFC; color:#1E293B; border:1px solid #E2E8F0; padding:6px 12px; border-radius:10px; font-size:0.88rem;">{icon} <b>{value}</b> {label}</div>'
            for icon, label, value in stats
        )
        stats_html = f'<div style="display:flex; gap:8px; flex-wrap:wrap;">{pills}</div>'

    html = (
        '<div style="background:#FFFFFF; border:1px solid #E2E8F0; border-left:6px solid #1E40AF; '
        'padding:20px; border-radius:14px; box-shadow:0 2px 8px rgba(15, 23, 42, 0.05); margin-bottom:12px;">'
        f'<h3 style="margin:0; color:#0F172A; font-size:1.25rem;">{name}</h3>'
        f'<p style="color:#475569; margin:10px 0 14px 0; font-size:0.95rem;">Code: '
        f'<span style="background:#EFF6FF; color:#1E40AF; font-weight:600; padding:3px 10px; border-radius:6px; border:1px solid #BFDBFE;">{code}</span>'
        f' &nbsp;|&nbsp; Section: <b>{section}</b></p>'
        f'{stats_html}'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)

    if footer_callback:
        footer_callback()
