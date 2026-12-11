import streamlit as st
from src.ui.theme import COLORS


def _render_footer(text_color: str):
    st.markdown(
        f'<div style="margin-top:2.75rem; padding-top:1.1rem; border-top:1px solid {COLORS["border"]}; '
        'display:flex; flex-wrap:wrap; justify-content:space-between; align-items:center; gap:8px;">'
        f'<span style="font-size:0.85rem; font-weight:600; color:{text_color};">'
        'SnapClass &bull; AI Classroom Attendance System</span>'
        f'<span style="font-size:0.8rem; color:{COLORS["text_muted"]};">'
        'dlib Facial Embeddings &bull; Resemblyzer Voice AI &bull; Supabase Cloud</span>'
        '</div>',
        unsafe_allow_html=True,
    )


def footer_home():
    _render_footer(COLORS["text_secondary"])


def footer_dashboard():
    _render_footer(COLORS["text_muted"])
