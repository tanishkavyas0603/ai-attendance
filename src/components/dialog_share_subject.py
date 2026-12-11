import io
import segno
import streamlit as st
from src.database.config import _get_config_value


def _get_app_domain() -> str:
    domain = _get_config_value("APP_DOMAIN")
    if not domain:
        return "https://your-app-url.streamlit.app"
    domain = domain.rstrip("/")
    if not domain.startswith(("http://", "https://")):
        domain = f"https://{domain}"
    return domain


@st.dialog("Share Class Enrollment", width="large")
def share_subject_dialog(subject_name, subject_code):
    app_domain = _get_app_domain()
    join_url = f"{app_domain}/?join-code={subject_code}"

    st.subheader(f"{subject_name} ({subject_code})")
    st.caption("Students can scan the QR code or enter the join code inside the Student Portal.")

    qr = segno.make(join_url)
    out = io.BytesIO()
    qr.save(out, kind="png", scale=10, border=1)

    col1, col2 = st.columns([1.2, 1], gap="medium")

    with col1:
        st.markdown("**Direct Join Link**")
        st.code(join_url, language="text")
        st.markdown("**Subject Join Code**")
        st.code(subject_code, language="text")
        st.info("Share this link or code with students to enable one-click enrollment.")

    with col2:
        st.markdown("**QR Code**")
        st.image(out.getvalue(), caption="Scan to join class", width="stretch")
