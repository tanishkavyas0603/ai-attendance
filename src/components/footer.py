import streamlit as st


def footer_home():
    st.markdown(
        '<div style="margin-top:2.5rem; padding-top:1rem; border-top:1px solid #E2E8F0; display:flex; justify-content:center; align-items:center;">'
        '<p style="font-size:0.9rem; color:#475569; margin:0;">SnapClass &bull; AI Classroom Attendance System</p>'
        '</div>',
        unsafe_allow_html=True
    )


def footer_dashboard():
    st.markdown(
        '<div style="margin-top:2.5rem; padding-top:1rem; border-top:1px solid #E2E8F0; display:flex; justify-content:center; align-items:center;">'
        '<p style="font-size:0.9rem; color:#64748B; margin:0;">SnapClass &bull; AI Classroom Attendance System</p>'
        '</div>',
        unsafe_allow_html=True
    )
