"""SnapClass Streamlit Cloud / local entrypoint."""

from pathlib import Path
import sys

_APP_ROOT = Path(__file__).resolve().parent
if str(_APP_ROOT) not in sys.path:
    sys.path.insert(0, str(_APP_ROOT))

import streamlit as st

from src.components.dialog_auto_enroll import auto_enroll_dialog
from src.components.footer import footer_home
from src.components.header import header_home
from src.database.config import is_supabase_configured
from src.screens.home_screen import home_screen
from src.screens.student_screen import student_screen
from src.screens.teacher_screen import teacher_screen
from src.ui.base_layout import style_background_home, style_base_layout


def _render_missing_secrets_screen():
    style_background_home()
    style_base_layout()
    header_home()

    with st.container(border=True):
        st.subheader("Supabase Configuration Required")
        st.warning(
            "No valid `SUPABASE_URL` and `SUPABASE_KEY` were found in Streamlit Secrets, "
            "`.env`, or environment variables."
        )
        st.markdown(
            "To connect SnapClass to your Supabase database:\n"
            "1. **Streamlit Community Cloud:** Open **App settings -> Secrets** and add `SUPABASE_URL`, "
            "`SUPABASE_KEY`, and `APP_DOMAIN`.\n"
            "2. **Local development:** Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` "
            "(or place them in `.env`) and replace the placeholder values.\n"
            "3. Ensure you have run `supabase_schema.sql` in your Supabase SQL Editor, then refresh this page."
        )
        st.code(
            'SUPABASE_URL = "https://your-project-ref.supabase.co"\n'
            'SUPABASE_KEY = "your-supabase-publishable-or-anon-key"\n'
            'APP_DOMAIN = "https://your-app-url.streamlit.app"',
            language="toml",
        )

    footer_home()


def main():
    st.set_page_config(
        page_title="SnapClass - AI Classroom Attendance",
        page_icon="🎓",
        layout="wide",
    )

    if not is_supabase_configured():
        _render_missing_secrets_screen()
        st.stop()

    if "login_type" not in st.session_state:
        st.session_state["login_type"] = None

    match st.session_state["login_type"]:
        case "teacher":
            teacher_screen()
        case "student":
            student_screen()
        case None:
            home_screen()

    join_code = st.query_params.get("join-code")
    if join_code:
        if st.session_state.login_type != "student":
            st.session_state.login_type = "student"
            st.rerun()
        if (
            st.session_state.get("is_logged_in")
            and st.session_state.get("user_role") == "student"
            and st.session_state.get("student_data")
        ):
            auto_enroll_dialog(join_code)


main()
