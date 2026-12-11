import time
import numpy as np
from PIL import Image, UnidentifiedImageError
import streamlit as st

from src.components.dialog_enroll import enroll_dialog
from src.components.footer import footer_dashboard
from src.components.header import header_dashboard, user_profile_chip
from src.components.kpi_card import kpi_card
from src.components.subject_card import subject_card
from src.config import FACE_RECOGNITION_THRESHOLD
from src.database.db import (
    create_student,
    get_all_students,
    get_student_attendance,
    get_student_subjects,
    unenroll_student_to_subject,
)
from src.pipelines.face_pipeline import (
    get_face_embeddings,
    preprocess_rgb_image,
    recognize_faces,
    train_classifier,
)
from src.pipelines.voice_pipeline import get_voice_embedding
from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.ui.theme import COLORS, badge_html, render_section_header


def student_dashboard():
    student_data = st.session_state.student_data
    student_id = student_data["student_id"]

    c1, c2, c3 = st.columns([2.6, 1.8, 0.9], vertical_alignment="center", gap="small")
    with c1:
        header_dashboard("Student Portal")
    with c2:
        user_profile_chip(student_data["name"], f"ID #{student_id}")
    with c3:
        if st.button(
            "Logout",
            type="secondary",
            key="loginbackbtn",
            width="stretch",
            icon=":material/logout:",
            shortcut="control+backspace",
        ):
            st.session_state["is_logged_in"] = False
            st.session_state["user_role"] = None
            del st.session_state.student_data
            st.rerun()

    st.divider()

    with st.spinner("Loading your enrolled subjects and attendance..."):
        subjects = get_student_subjects(student_id)
        logs = get_student_attendance(student_id)

    stats_map: dict[int, dict[str, int]] = {}
    total_classes_all = 0
    total_attended_all = 0

    for log in logs:
        sid = log["subject_id"]
        if sid not in stats_map:
            stats_map[sid] = {"total": 0, "attended": 0}
        stats_map[sid]["total"] += 1
        total_classes_all += 1
        if log.get("is_present"):
            stats_map[sid]["attended"] += 1
            total_attended_all += 1

    overall_pct = (
        f"{round((total_attended_all / total_classes_all) * 100)}%"
        if total_classes_all > 0
        else "—"
    )

    h1, h2 = st.columns([2.4, 1], vertical_alignment="center")
    with h1:
        render_section_header(
            f"Welcome back, {student_data['name']}",
            "Track your subject enrollments and live attendance statistics.",
        )
    with h2:
        if st.button("Enroll in Subject", type="primary", width="stretch", icon=":material/add:"):
            enroll_dialog()

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Enrolled Subjects", len(subjects), "Active courses", accent="blue")
    with k2:
        kpi_card("Total Classes", total_classes_all, "Recorded sessions", accent="navy")
    with k3:
        kpi_card("Classes Attended", total_attended_all, "Present logs", accent="teal")
    with k4:
        kpi_card("Attendance Rate", overall_pct, "Overall percentage", accent="success")

    st.divider()
    st.subheader("Your Enrolled Subjects")

    if not subjects:
        st.info("You are not enrolled in any subjects yet. Click **Enroll in Subject** or scan your teacher's QR link.")
        footer_dashboard()
        return

    cols = st.columns(2, gap="medium")
    for i, sub_node in enumerate(subjects):
        sub = sub_node["subjects"]
        sid = sub["subject_id"]
        stats = stats_map.get(sid, {"total": 0, "attended": 0})
        sub_pct = f"{round((stats['attended'] / stats['total']) * 100)}%" if stats["total"] else "—"

        def unenroll_button(sid=sid, sub_name=sub["name"]):
            if st.button(
                "Unenroll from Course",
                key=f"unenroll_{sid}",
                type="tertiary",
                width="stretch",
                icon=":material/delete_forever:",
            ):
                unenroll_student_to_subject(student_id, sid)
                st.toast(f"Unenrolled from {sub_name} successfully.")
                st.rerun()

        with cols[i % 2]:
            subject_card(
                name=sub["name"],
                code=sub["subject_code"],
                section=sub["section"],
                stats=[
                    ("📅", "Classes", stats["total"]),
                    ("✅", "Attended", stats["attended"]),
                    ("📊", "Rate", sub_pct),
                ],
                footer_callback=unenroll_button,
                accent_color=COLORS["teal_700"],
            )

    footer_dashboard()


def student_screen():
    style_background_dashboard()
    style_base_layout()

    if "student_data" in st.session_state:
        student_dashboard()
        return

    c1, c2 = st.columns([3, 1.2], vertical_alignment="center", gap="medium")
    with c1:
        header_dashboard("Student Portal")
    with c2:
        if st.button(
            "Back to Home",
            type="secondary",
            key="loginbackbtn",
            width="stretch",
            icon=":material/arrow_back:",
            shortcut="control+backspace",
        ):
            st.session_state["login_type"] = None
            st.rerun()

    st.divider()

    left_col, right_col = st.columns([1.45, 1], gap="large")
    show_registration = False
    validated_rgb_img = None

    with right_col:
        with st.container(border=True):
            st.subheader("Camera Guidelines")
            st.markdown(
                f"{badge_html(f'Face ID L2 <= {FACE_RECOGNITION_THRESHOLD:.2f}', 'info')}",
                unsafe_allow_html=True,
            )
            st.space("small")
            st.markdown(
                """
                - Position your face **centered** inside the frame.
                - Ensure **even front lighting** (avoid strong backlight).
                - Keep **only one person** visible in the camera view.
                - Remove sunglasses or face coverings before scanning.
                """
            )
            st.caption("New students will automatically see the registration form if their face is not yet enrolled.")

    with left_col:
        with st.container(border=True):
            st.header("Sign In with Face ID")
            st.caption("Capture a live snapshot to sign in or register a new student profile.")
            photo_source = st.camera_input("Position your face in the center")

            if photo_source:
                try:
                    raw_img = Image.open(photo_source).convert("RGB")
                except (UnidentifiedImageError, Exception):
                    st.error("Unable to read camera snapshot. Please retake the photo.")
                    raw_img = None

                if raw_img is not None:
                    img_np, preprocess_err = preprocess_rgb_image(raw_img)
                    if preprocess_err is not None or img_np is None:
                        st.warning(preprocess_err or "Low-quality image captured. Please try again.")
                    else:
                        with st.spinner("Analyzing 128-D facial features..."):
                            rec = recognize_faces(
                                img_np,
                                resemblance_threshold=FACE_RECOGNITION_THRESHOLD,
                            )

                        if rec["status"] == "invalid_image":
                            st.warning(rec["message"])
                        elif rec["num_faces"] == 0:
                            st.warning(
                                "No face detected. Please move closer, improve lighting, and look straight at the camera."
                            )
                        elif rec["num_faces"] > 1:
                            st.warning(
                                f"Detected {rec['num_faces']} faces. Face ID requires exactly one person in the frame."
                            )
                        elif rec["matches"]:
                            student_id = next(iter(rec["matches"].keys()))
                            match_dist = rec["matches"][student_id]["distance"]
                            all_students = get_all_students()
                            student = next(
                                (s for s in all_students if int(s["student_id"]) == int(student_id)),
                                None,
                            )
                            if student:
                                st.success(
                                    f"Recognized **{student['name']}** (distance `{match_dist:.2f}`). Signing you in..."
                                )
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = "student"
                                st.session_state.student_data = student
                                st.toast(f"Welcome back, {student['name']}!")
                                time.sleep(0.6)
                                st.rerun()
                            else:
                                st.error("Matched student record could not be loaded. Please try again.")
                        else:
                            if rec["status"] == "no_enrolled_embeddings":
                                st.info("No student profiles are registered yet. Create the first profile below.")
                            else:
                                st.info("Face not recognized. Complete the registration form below to enroll.")
                            show_registration = True
                            validated_rgb_img = img_np

    if show_registration and validated_rgb_img is not None:
        st.space("small")
        with st.container(border=True):
            st.subheader("Register New Student Profile")
            st.caption("Your captured snapshot will be converted into a 128-D face embedding.")

            new_name = st.text_input("Full Name", placeholder="e.g. Hamza Rizvi")

            st.markdown("**Optional: Voice Profile Enrollment**")
            st.caption("Record a short phrase (e.g., *\"I am present, my name is Hamza\"*) for Voice AI attendance.")

            audio_data = None
            try:
                audio_data = st.audio_input("Record voice sample (optional)")
            except Exception:
                st.warning("Microphone input is unavailable in this browser session.")

            if st.button("Create Student Account", type="primary", icon=":material/person_add:", width="stretch"):
                clean_name = (new_name or "").strip()
                if not clean_name:
                    st.warning("Please enter your full name before creating an account.")
                else:
                    with st.spinner("Generating biometric profile and saving to Supabase..."):
                        encodings = get_face_embeddings(validated_rgb_img)
                        if len(encodings) == 0:
                            st.error("Could not extract facial features. Please retake a clearer snapshot.")
                        elif len(encodings) > 1:
                            st.error("Multiple faces detected in registration snapshot. Please retake solo.")
                        else:
                            face_emb = encodings[0].tolist()
                            voice_emb = None
                            if audio_data:
                                voice_emb = get_voice_embedding(audio_data.read())

                            try:
                                response_data = create_student(
                                    clean_name,
                                    face_embedding=face_emb,
                                    voice_embedding=voice_emb,
                                )
                            except Exception as e:
                                st.error(f"Registration failed: {e}")
                                response_data = None

                            if response_data:
                                train_classifier()
                                st.session_state.is_logged_in = True
                                st.session_state.user_role = "student"
                                st.session_state.student_data = response_data[0]
                                st.toast(f"Profile created! Welcome, {clean_name}.")
                                time.sleep(0.6)
                                st.rerun()

    footer_dashboard()
