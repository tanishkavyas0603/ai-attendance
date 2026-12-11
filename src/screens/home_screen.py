import streamlit as st
from src.components.footer import footer_home
from src.components.header import header_home
from src.ui.base_layout import style_background_home, style_base_layout
from src.ui.theme import COLORS, RADIUS, badge_html


_TEACHER_ICON_SVG = (
    f'<div style="width:54px; height:54px; border-radius:{RADIUS["md"]}; background:{COLORS["blue_50"]}; '
    f'border:1px solid {COLORS["blue_200"]}; display:flex; align-items:center; justify-content:center; margin-bottom:12px;">'
    f'<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{COLORS["blue_800"]}" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M2 3h20v14H2z"/><path d="M8 21h8"/><path d="M12 17v4"/><path d="m7 10 3 3 7-7"/>'
    '</svg></div>'
)

_STUDENT_ICON_SVG = (
    f'<div style="width:54px; height:54px; border-radius:{RADIUS["md"]}; background:{COLORS["teal_50"]}; '
    f'border:1px solid {COLORS["teal_200"]}; display:flex; align-items:center; justify-content:center; margin-bottom:12px;">'
    f'<svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="{COLORS["teal_700"]}" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>'
    '</svg></div>'
)


def home_screen():
    style_background_home()
    style_base_layout()
    header_home()

    # Hero Section
    hero_html = (
        '<div style="text-align:center; max-width:740px; margin:0 auto 28px auto;">'
        f'<div style="margin-bottom:12px;">{badge_html("Multimodal Face & Voice AI", "info")}</div>'
        f'<h1 style="text-align:center; color:{COLORS["navy_900"]}; margin:0 0 12px 0;">'
        'Smart Attendance. Powered by AI.</h1>'
        f'<p style="color:{COLORS["text_secondary"]}; font-size:1.05rem; line-height:1.6; margin:0;">'
        'Automate classroom roll calls in seconds with 128-D facial embeddings and speaker voice '
        'verification—no extra hardware, backed by real-time Supabase records.</p>'
        '</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    col1, col2 = st.columns(2, gap="large")

    with col1:
        with st.container(border=True):
            st.markdown(_TEACHER_ICON_SVG, unsafe_allow_html=True)
            st.subheader("Teacher Portal")
            st.write(
                "Manage courses, scan multi-photo classroom snapshots or voice roll calls, "
                "review AI matches, and export CSV attendance reports."
            )
            st.caption("• Multi-photo Face AI & bulk Voice AI  • QR & join-code sharing  • Session analytics")
            st.space("small")
            if st.button(
                "Open Teacher Portal",
                type="primary",
                width="stretch",
                icon=":material/arrow_outward:",
                icon_position="right",
            ):
                st.session_state["login_type"] = "teacher"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown(_STUDENT_ICON_SVG, unsafe_allow_html=True)
            st.subheader("Student Portal")
            st.write(
                "Sign in contactlessly with live Face ID, optionally enroll your voice profile, "
                "join subjects via code or QR link, and track your attendance."
            )
            st.caption("• Passwordless Face ID login  • Instant QR enrollment  • Subject-wise attendance %")
            st.space("small")
            if st.button(
                "Open Student Portal",
                type="secondary",
                width="stretch",
                icon=":material/arrow_outward:",
                icon_position="right",
            ):
                st.session_state["login_type"] = "student"
                st.rerun()

    footer_home()
