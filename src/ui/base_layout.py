import streamlit as st
from src.ui.theme import COLORS, RADIUS, SHADOWS, TYPOGRAPHY


def _inject_css(css: str):
    cleaned = "\n".join(line.strip() for line in css.splitlines() if line.strip())
    st.markdown(f"<style>{cleaned}</style>", unsafe_allow_html=True)


def style_background_home():
    _inject_css(f"""
        .stApp {{
            background: linear-gradient(180deg, {COLORS["bg_subtle"]} 0%, {COLORS["blue_50"]} 100%) !important;
        }}
        .stApp div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {COLORS["surface"]} !important;
            border-radius: {RADIUS["lg"]} !important;
            border: 1px solid {COLORS["border"]} !important;
            box-shadow: {SHADOWS["card"]} !important;
            padding: 1.5rem !important;
        }}
    """)


def style_background_dashboard():
    _inject_css(f"""
        .stApp {{
            background: {COLORS["bg_page"]} !important;
        }}
    """)


def style_base_layout():
    _inject_css(f"""
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
        #MainMenu, footer, header {{
            visibility: hidden;
        }}
        .block-container {{
            max-width: 1100px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 2.5rem !important;
            padding-left: 1.5rem !important;
            padding-right: 1.5rem !important;
        }}
        html, body, [class*="css"] {{
            font-family: {TYPOGRAPHY["body_font"]};
            color: {COLORS["text_primary"]};
        }}
        h1 {{
            font-family: {TYPOGRAPHY["heading_font"]} !important;
            font-size: 2.35rem !important;
            font-weight: 800 !important;
            line-height: 1.15 !important;
            letter-spacing: -0.02em;
            color: {COLORS["navy_900"]} !important;
            margin-bottom: 0.25rem !important;
        }}
        h2 {{
            font-family: {TYPOGRAPHY["heading_font"]} !important;
            font-size: 1.5rem !important;
            font-weight: 700 !important;
            line-height: 1.2 !important;
            letter-spacing: -0.01em;
            color: {COLORS["navy_900"]} !important;
            margin-bottom: 0.25rem !important;
        }}
        h3 {{
            font-family: {TYPOGRAPHY["heading_font"]} !important;
            font-weight: 700 !important;
            color: {COLORS["navy_900"]} !important;
        }}
        h4, p {{
            font-family: {TYPOGRAPHY["body_font"]};
        }}
        div[data-testid="stVerticalBlockBorderWrapper"] {{
            background-color: {COLORS["surface"]};
            border-radius: {RADIUS["lg"]};
            border: 1px solid {COLORS["border"]};
            box-shadow: {SHADOWS["card"]};
        }}
        div[data-testid="stMetric"] {{
            background-color: {COLORS["surface"]};
            border: 1px solid {COLORS["border"]};
            border-radius: {RADIUS["md"]};
            padding: 0.9rem 1rem;
            box-shadow: {SHADOWS["card"]};
        }}
        div[data-testid="stMetricLabel"] p {{
            color: {COLORS["text_secondary"]} !important;
            font-size: 0.85rem !important;
            font-weight: 600 !important;
        }}
        div[data-testid="stMetricValue"] {{
            color: {COLORS["navy_900"]} !important;
            font-family: {TYPOGRAPHY["heading_font"]} !important;
            font-weight: 700 !important;
        }}
        div[data-testid="stButton"] button,
        div[data-testid="stDownloadButton"] button {{
            border-radius: {RADIUS["md"]} !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.1rem !important;
            min-height: 2.55rem !important;
            transition: background-color 0.15s ease, border-color 0.15s ease, transform 0.15s ease !important;
        }}
        div[data-testid="stButton"] button[kind="primary"],
        div[data-testid="stDownloadButton"] button[kind="primary"] {{
            background-color: {COLORS["blue_800"]} !important;
            color: #FFFFFF !important;
            border: 1px solid {COLORS["blue_800"]} !important;
        }}
        div[data-testid="stButton"] button[kind="primary"]:hover,
        div[data-testid="stDownloadButton"] button[kind="primary"]:hover {{
            background-color: {COLORS["blue_900"]} !important;
            border-color: {COLORS["blue_900"]} !important;
        }}
        div[data-testid="stButton"] button[kind="secondary"],
        div[data-testid="stDownloadButton"] button[kind="secondary"] {{
            background-color: {COLORS["surface"]} !important;
            color: {COLORS["blue_800"]} !important;
            border: 1.5px solid {COLORS["border_strong"]} !important;
        }}
        div[data-testid="stButton"] button[kind="secondary"]:hover,
        div[data-testid="stDownloadButton"] button[kind="secondary"]:hover {{
            background-color: {COLORS["blue_50"]} !important;
            border-color: {COLORS["blue_800"]} !important;
        }}
        div[data-testid="stButton"] button[kind="tertiary"] {{
            background-color: {COLORS["surface"]} !important;
            color: {COLORS["text_secondary"]} !important;
            border: 1px solid {COLORS["border"]} !important;
        }}
        div[data-testid="stButton"] button[kind="tertiary"]:hover {{
            background-color: {COLORS["bg_subtle"]} !important;
            color: {COLORS["navy_900"]} !important;
            border-color: {COLORS["border_strong"]} !important;
        }}
        div[data-testid="stButton"] button:hover:not(:disabled),
        div[data-testid="stDownloadButton"] button:hover:not(:disabled) {{
            transform: translateY(-1px);
        }}
        div[data-testid="stDataFrame"] {{
            border: 1px solid {COLORS["border"]};
            border-radius: {RADIUS["md"]};
            overflow: hidden;
        }}
        @media (max-width: 768px) {{
            .block-container {{
                padding-top: 1rem !important;
                padding-left: 0.9rem !important;
                padding-right: 0.9rem !important;
            }}
            h1 {{
                font-size: 1.85rem !important;
            }}
            h2 {{
                font-size: 1.3rem !important;
            }}
        }}
    """)
