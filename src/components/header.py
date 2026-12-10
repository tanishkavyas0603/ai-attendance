import streamlit as st


_BRAND_BADGE_SVG = (
    '<svg width="48" height="48" viewBox="0 0 52 52" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect width="52" height="52" rx="14" fill="#1E40AF"/>'
    '<path d="M26 13L10 20.5L26 28L42 20.5L26 13Z" stroke="#FFFFFF" stroke-width="2.4" stroke-linejoin="round"/>'
    '<path d="M16 24V33.5C16 36.2 20.5 39 26 39C31.5 39 36 36.2 36 33.5V24" stroke="#93C5FD" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
    '<circle cx="40" cy="29" r="2.2" fill="#93C5FD"/>'
    '</svg>'
)


def header_home():
    html = (
        '<div style="display:flex; flex-direction:column; align-items:center; justify-content:center; '
        'margin-bottom:28px; margin-top:12px; gap:10px;">'
        f'{_BRAND_BADGE_SVG}'
        '<h1 style="text-align:center; color:#0F172A; margin:0;">SnapClass</h1>'
        '<p style="text-align:center; color:#475569; font-size:1.05rem; margin:0;">Smart Classroom Attendance with Face &amp; Voice AI</p>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def header_dashboard():
    html = (
        '<div style="display:flex; align-items:center; justify-content:flex-start; gap:12px; padding:4px 0;">'
        f'{_BRAND_BADGE_SVG}'
        '<div style="line-height:1.2;">'
        '<div style="font-family:\'Plus Jakarta Sans\', sans-serif; font-size:1.55rem; font-weight:800; color:#1E40AF; margin:0;">SnapClass</div>'
        '<div style="color:#64748B; font-size:0.85rem; margin-top:2px;">AI Attendance Portal</div>'
        '</div>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)
