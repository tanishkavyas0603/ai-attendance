from datetime import datetime
import pandas as pd
import streamlit as st

from src.database.db import get_subject_students


@st.dialog("Enrolled Students", width="large")
def enrolled_students_dialog(subject_id, subject_name, subject_code):
    st.subheader(f"{subject_name} ({subject_code})")

    enrolled = get_subject_students(subject_id)
    if not enrolled:
        st.info("No students are enrolled in this class yet. Share the join code or QR link for students to enroll.")
        return

    rows = []
    for node in enrolled:
        student = node.get("students") or {}
        enrolled_at = node.get("enrolled_at")
        enrolled_str = (
            datetime.fromisoformat(enrolled_at).strftime("%Y-%m-%d %I:%M %p")
            if enrolled_at
            else "N/A"
        )
        rows.append({
            "Student ID": student.get("student_id"),
            "Name": student.get("name", "Unknown"),
            "Face ID": "✅ Registered" if student.get("face_embedding") else "—",
            "Voice Profile": "✅ Registered" if student.get("voice_embedding") else "—",
            "Enrolled On": enrolled_str,
        })

    df = pd.DataFrame(rows).sort_values(by="Name", kind="stable")
    st.caption(f"Total enrolled students: **{len(df)}**")
    st.dataframe(df, width="stretch", hide_index=True)

    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Export Student List (CSV)",
        data=csv_data,
        file_name=f"{subject_code}_students.csv",
        mime="text/csv",
        type="secondary",
        icon=":material/download:",
        width="stretch",
    )
