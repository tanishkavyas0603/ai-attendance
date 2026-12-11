import streamlit as st
from src.database.db import create_attendance


def _deduplicate_logs(logs: list[dict]) -> list[dict]:
    """Ensure at most one attendance log entry per student_id in a single session."""
    deduped: dict[int, dict] = {}
    for entry in logs:
        sid = int(entry["student_id"])
        existing = deduped.get(sid)
        if existing is None:
            deduped[sid] = dict(entry)
        elif entry.get("is_present") and not existing.get("is_present"):
            deduped[sid]["is_present"] = True
    return list(deduped.values())


def show_attendance_result(df, logs, annotated_images=None, summary_note=None):
    st.caption("Review the AI recognition output before saving attendance to Supabase.")

    if summary_note:
        st.info(summary_note)

    total_count = len(df)
    present_count = int((df["Status"] == "✅ Present").sum()) if not df.empty else 0
    absent_count = total_count - present_count
    rate_pct = round((present_count / total_count) * 100) if total_count else 0

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Enrolled", total_count)
    m2.metric("Present", present_count)
    m3.metric("Absent", absent_count)
    m4.metric("Attendance", f"{rate_pct}%")

    filter_choice = st.radio(
        "Filter students",
        options=["All", "Present", "Absent"],
        horizontal=True,
        label_visibility="collapsed",
    )

    filtered_df = df
    if filter_choice == "Present":
        filtered_df = df[df["Status"] == "✅ Present"]
    elif filter_choice == "Absent":
        filtered_df = df[df["Status"] == "❌ Absent"]

    st.dataframe(filtered_df, hide_index=True, width="stretch")

    if annotated_images:
        with st.expander("View Detected Face Bounding Boxes", expanded=False):
            cols = st.columns(min(2, len(annotated_images)))
            for idx, (caption, img) in enumerate(annotated_images):
                with cols[idx % len(cols)]:
                    st.image(img, caption=caption, width="stretch")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Discard", width="stretch", type="secondary"):
            st.session_state.voice_attendance_results = None
            st.session_state.face_attendance_results = None
            st.session_state.attendance_images = []
            st.session_state.uploaded_photo_keys = set()
            st.rerun()

    with col2:
        if st.button("Confirm & Save", width="stretch", type="primary", icon=":material/check_circle:"):
            deduped_logs = _deduplicate_logs(logs)
            if not deduped_logs:
                st.warning("No student records to save.")
                return
            try:
                create_attendance(deduped_logs)
                st.toast("Attendance saved successfully.")
                st.session_state.attendance_images = []
                st.session_state.uploaded_photo_keys = set()
                st.session_state.voice_attendance_results = None
                st.session_state.face_attendance_results = None
                st.rerun()
            except Exception as e:
                st.error(f"Sync failed: {e}")


@st.dialog("Attendance Report Preview", width="large")
def attendance_result_dialog(df, logs, annotated_images=None, summary_note=None):
    show_attendance_result(
        df,
        logs,
        annotated_images=annotated_images,
        summary_note=summary_note,
    )
