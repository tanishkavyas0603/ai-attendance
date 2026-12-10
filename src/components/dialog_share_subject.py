import os
import streamlit as st

import segno
import io


def _get_app_domain() -> str:
    domain = os.environ.get("APP_DOMAIN")
    if not domain:
        try:
            domain = st.secrets.get("APP_DOMAIN")
        except Exception:
            domain = None
    if not domain:
        return "https://your-app-url.streamlit.app"
    domain = domain.rstrip("/")
    if not domain.startswith(("http://", "https://")):
        domain = f"https://{domain}"
    return domain


@st.dialog("Share Class Link")
def share_subject_dialog(subject_name, subject_code):
    app_domain = _get_app_domain()
    join_url = f"{app_domain}/?join-code={subject_code}"

    st.header("Scan to Join")

    qr = segno.make(join_url)

    out = io.BytesIO()

    qr.save(out, kind='png', scale=10, border=1)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('### Copy Link')
        st.code(join_url, language="text")
        st.code(subject_code, language="text")
        st.info('Copy this link to share on Whatsapp or Email')

    with col2:
        st.markdown('### Scan to Join')
        st.image(out.getvalue(), caption='QRCODE for class joining')

        
