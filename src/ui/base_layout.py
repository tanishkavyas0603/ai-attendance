import streamlit as st


def _inject_css(css: str):
    cleaned = "\n".join(line.strip() for line in css.splitlines() if line.strip())
    st.markdown(f"<style>{cleaned}</style>", unsafe_allow_html=True)


def style_background_home():
    _inject_css("""
        .stApp {
            background: linear-gradient(180deg, #F8FAFC 0%, #EFF6FF 100%) !important;
        }
        .stApp div[data-testid="stColumn"] {
            background-color: #FFFFFF !important;
            padding: 2rem !important;
            border-radius: 18px !important;
            border: 1px solid #E2E8F0 !important;
            box-shadow: 0 4px 16px rgba(15, 23, 42, 0.06) !important;
        }
    """)


def style_background_dashboard():
    _inject_css("""
        .stApp {
            background: #F4F7FB !important;
        }
    """)


def style_base_layout():
    _inject_css("""
        @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:wght@400;500;600&display=swap');
        #MainMenu, footer, header {
            visibility: hidden;
        }
        .block-container {
            max-width: 960px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 2rem !important;
        }
        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
            color: #0F172A;
        }
        h1 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 2.5rem !important;
            font-weight: 800 !important;
            line-height: 1.15 !important;
            letter-spacing: -0.02em;
            margin-bottom: 0rem !important;
        }
        h2 {
            font-family: 'Plus Jakarta Sans', sans-serif !important;
            font-size: 1.7rem !important;
            font-weight: 700 !important;
            line-height: 1.15 !important;
            letter-spacing: -0.01em;
            margin-bottom: 0rem !important;
        }
        h3, h4, p {
            font-family: 'Inter', sans-serif;
        }
        div[data-testid="stButton"] button,
        div[data-testid="stDownloadButton"] button {
            border-radius: 10px !important;
            font-weight: 600 !important;
            padding: 0.55rem 1.1rem !important;
            transition: all 0.18s ease-in-out !important;
        }
        div[data-testid="stButton"] button[kind="primary"],
        div[data-testid="stDownloadButton"] button[kind="primary"] {
            background-color: #1E40AF !important;
            color: #FFFFFF !important;
            border: 1px solid #1E40AF !important;
        }
        div[data-testid="stButton"] button[kind="primary"]:hover,
        div[data-testid="stDownloadButton"] button[kind="primary"]:hover {
            background-color: #1E3A8A !important;
            border-color: #1E3A8A !important;
        }
        div[data-testid="stButton"] button[kind="secondary"],
        div[data-testid="stDownloadButton"] button[kind="secondary"] {
            background-color: #FFFFFF !important;
            color: #1E40AF !important;
            border: 1.5px solid #CBD5E1 !important;
        }
        div[data-testid="stButton"] button[kind="secondary"]:hover,
        div[data-testid="stDownloadButton"] button[kind="secondary"]:hover {
            background-color: #EFF6FF !important;
            border-color: #1E40AF !important;
        }
        div[data-testid="stButton"] button[kind="tertiary"] {
            background-color: #FFFFFF !important;
            color: #334155 !important;
            border: 1px solid #E2E8F0 !important;
        }
        div[data-testid="stButton"] button[kind="tertiary"]:hover {
            background-color: #F1F5F9 !important;
            color: #0F172A !important;
        }
        div[data-testid="stButton"] button:hover,
        div[data-testid="stDownloadButton"] button:hover {
            transform: translateY(-1px);
        }
    """)