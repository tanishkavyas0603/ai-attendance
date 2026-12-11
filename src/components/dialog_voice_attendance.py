from datetime import datetime
import pandas as pd
import streamlit as st

from src.config import VOICE_RECOGNITION_THRESHOLD
from src.components.dialog_attendance_results import show_attendance_result
from src.database.db import get_subject_students
from src.pipelines.voice_pipeline import process_bulk_audio


@st.dialog("Voice Attendance", width="large")
def voice_attendance_dialog(selected_subject_id):
    st.write(
        "Record classroom audio of enrolled students stating *\"I am present\"*. "
        "Resemblyzer splits utterances and matches enrolled speaker profiles."
    )
    st.caption(f"Speaker similarity threshold: `{VOICE_RECOGNITION_THRESHOLD:.2f}`")

    audio_data = st.audio_input("Record classroom audio")

    if st.button("Analyze Audio", width="stretch", type="primary", icon=":material/graphic_eq:"):
        if not audio_data:
            st.warning("Please record classroom audio first.")
            return

        with st.spinner("Segmenting speech and matching speaker embeddings..."):
            enrolled_students = get_subject_students(selected_subject_id)
            if not enrolled_students:
                st.warning("No students are enrolled in this course.")
                return

            candidates_dict = {
                s["students"]["student_id"]: s["students"]["voice_embedding"]
                for s in enrolled_students
                if s.get("students") and s["students"].get("voice_embedding")
            }

            if not candidates_dict:
                st.error("No enrolled students have voice profiles registered yet.")
                return

            audio_bytes = audio_data.read()
            detected_scores = process_bulk_audio(
                audio_bytes,
                candidates_dict,
                threshold=VOICE_RECOGNITION_THRESHOLD,
            )

            results, attendance_to_log = [], []
            current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            seen_ids = set()

            for node in enrolled_students:
                student = node["students"]
                sid = int(student["student_id"])
                if sid in seen_ids:
                    continue
                seen_ids.add(sid)

                score = float(detected_scores.get(sid, 0.0))
                is_present = score > 0.0

                results.append(
                    {
                        "Name": student["name"],
                        "ID": sid,
                        "Source": f"Voice (sim={score:.2f})" if is_present else "—",
                        "Status": "✅ Present" if is_present else "❌ Absent",
                    }
                )

                attendance_to_log.append(
                    {
                        "student_id": sid,
                        "subject_id": selected_subject_id,
                        "timestamp": current_timestamp,
                        "is_present": bool(is_present),
                    }
                )

            note = (
                f"Matched against {len(candidates_dict)} of {len(seen_ids)} enrolled "
                f"student(s) with registered voice profiles."
            )
            st.session_state.voice_attendance_results = (
                pd.DataFrame(results),
                attendance_to_log,
                note,
            )

    if st.session_state.get("voice_attendance_results"):
        st.divider()
        stored = st.session_state.voice_attendance_results
        if len(stored) == 3:
            df_results, logs, note = stored
        else:
            df_results, logs = stored
            note = None
        show_attendance_result(df_results, logs, summary_note=note)
