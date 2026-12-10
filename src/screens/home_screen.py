import streamlit as st
from src.components.header import header_home
from src.components.footer import footer_home
from src.ui.base_layout import style_base_layout, style_background_home


_TEACHER_ICON_SVG = (
    '<div style="width:60px; height:60px; border-radius:14px; background:#EFF6FF; border:1px solid #BFDBFE; '
    'display:flex; align-items:center; justify-content:center; margin-bottom:14px;">'
    '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#1E40AF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M2 3h20v14H2z"/><path d="M8 21h8"/><path d="M12 17v4"/><path d="m7 10 3 3 7-7"/>'
    '</svg></div>'
)

_STUDENT_ICON_SVG = (
    '<div style="width:60px; height:60px; border-radius:14px; background:#F0FDFA; border:1px solid #99F6E4; '
    'display:flex; align-items:center; justify-content:center; margin-bottom:14px;">'
    '<svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#0F766E" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M22 10v6M2 10l10-5 10 5-10 5z"/><path d="M6 12v5c3 3 9 3 12 0v-5"/>'
    '</svg></div>'
)


def home_screen():
    header_home()
    style_background_home()
    style_base_layout()

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(_TEACHER_ICON_SVG, unsafe_allow_html=True)
        st.subheader("Teacher Portal")
        st.write("Create classes, take photo or voice attendance, and export class records.")
        if st.button('Open Teacher Portal', type='primary', width='stretch', icon=':material/arrow_outward:', icon_position='right'):
            st.session_state['login_type'] = 'teacher'
            st.rerun()

    with col2:
        st.markdown(_STUDENT_ICON_SVG, unsafe_allow_html=True)
        st.subheader("Student Portal")
        st.write("Sign in with Face ID, join classes with a code, and track your attendance.")
        if st.button('Open Student Portal', type='secondary', width='stretch', icon=':material/arrow_outward:', icon_position='right'):
            st.session_state['login_type'] = 'student'
            st.rerun()

    footer_home()