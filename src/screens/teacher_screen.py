from datetime import datetime
import time
import numpy as np
import pandas as pd
import streamlit as st

from src.components.dialog_add_photo import add_photos_dialog
from src.components.dialog_attendance_results import attendance_result_dialog
from src.components.dialog_create_subject import create_subject_dialog
from src.components.dialog_enrolled_students import enrolled_students_dialog
from src.components.dialog_share_subject import share_subject_dialog
from src.components.dialog_voice_attendance import voice_attendance_dialog
from src.components.footer import footer_dashboard
from src.components.header import header_dashboard, user_profile_chip
from src.components.kpi_card import kpi_card
from src.components.subject_card import subject_card
from src.config import FACE_RECOGNITION_THRESHOLD
from src.database.db import (
    check_teacher_exists,
    create_teacher,
    get_attendance_for_teacher,
    get_subject_students,
    get_teacher_subjects,
    teacher_login,
)
from src.pipelines.face_pipeline import draw_annotated_faces, recognize_faces
from src.ui.base_layout import style_background_dashboard, style_base_layout
from src.ui.theme import COLORS, badge_html, render_section_header


def teacher_screen():
    style_background_dashboard()
    style_base_layout()

    if "teacher_data" in st.session_state:
        teacher_dashboard()
    elif "teacher_login_type" not in st.session_state or st.session_state.teacher_login_type == "login":
        teacher_screen_login()
    elif st.session_state.teacher_login_type == "register":
        teacher_screen_register()


def _summarize_sessions(records: list[dict]) -> pd.DataFrame:
    if not records:
        return pd.DataFrame()

    rows = []
    for r in records:
        ts = r.get("timestamp")
        dt = datetime.fromisoformat(ts) if ts else None
        subject_info = r.get("subjects") or {}
        rows.append(
            {
                "ts_group": dt.strftime("%Y-%m-%dT%H:%M:%S") if dt else "",
                "date": dt.date() if dt else None,
                "Time": dt.strftime("%Y-%m-%d %I:%M %p") if dt else "N/A",
                "Subject": subject_info.get("name", "Unknown"),
                "Subject Code": subject_info.get("subject_code", "—"),
                "is_present": bool(r.get("is_present", False)),
            }
        )

    df = pd.DataFrame(rows)
    if df.empty:
        return df

    summary = (
        df.groupby(["ts_group", "date", "Time", "Subject", "Subject Code"], dropna=False)
        .agg(
            Present_Count=("is_present", "sum"),
            Total_Count=("is_present", "count"),
        )
        .reset_index()
    )
    summary["Rate_Pct"] = summary.apply(
        lambda row: round((row["Present_Count"] / row["Total_Count"]) * 100)
        if row["Total_Count"]
        else 0,
        axis=1,
    )
    summary["Attendance Stats"] = (
        "✅ "
        + summary["Present_Count"].astype(int).astype(str)
        + " / "
        + summary["Total_Count"].astype(int).astype(str)
        + " ("
        + summary["Rate_Pct"].astype(str)
        + "%)"
    )
    return summary.sort_values(by="ts_group", ascending=False)


def teacher_dashboard():
    teacher_data = st.session_state.teacher_data

    c1, c2, c3 = st.columns([2.6, 1.8, 0.9], vertical_alignment="center", gap="small")
    with c1:
        header_dashboard("Teacher Workspace")
    with c2:
        user_profile_chip(teacher_data["name"], "Faculty")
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
            del st.session_state.teacher_data
            st.rerun()

    st.divider()

    valid_tabs = {"overview", "take_attendance", "manage_subjects", "attendance_records"}
    if st.session_state.get("current_teacher_tab") not in valid_tabs:
        st.session_state.current_teacher_tab = "overview"

    nav_items = [
        ("overview", "Overview", ":material/dashboard:"),
        ("take_attendance", "Take Attendance", ":material/ar_on_you:"),
        ("manage_subjects", "Manage Subjects", ":material/book_ribbon:"),
        ("attendance_records", "Attendance Records", ":material/cards_stack:"),
    ]

    nav_cols = st.columns(4, gap="small")
    for col, (tab_key, label, icon) in zip(nav_cols, nav_items):
        with col:
            btn_type = "primary" if st.session_state.current_teacher_tab == tab_key else "tertiary"
            if st.button(label, type=btn_type, width="stretch", icon=icon, key=f"nav_{tab_key}"):
                st.session_state.current_teacher_tab = tab_key
                st.rerun()

    st.divider()

    active = st.session_state.current_teacher_tab
    if active == "overview":
        teacher_tab_overview()
    elif active == "take_attendance":
        teacher_tab_take_attendance()
    elif active == "manage_subjects":
        teacher_tab_manage_subjects()
    elif active == "attendance_records":
        teacher_tab_attendance_records()

    footer_dashboard()


def teacher_tab_overview():
    teacher_id = st.session_state.teacher_data["teacher_id"]
    render_section_header(
        "Dashboard Overview",
        "Real-time summary of your subjects, enrolled students, and recent attendance sessions.",
    )

    subjects = get_teacher_subjects(teacher_id)
    records = get_attendance_for_teacher(teacher_id)
    summary = _summarize_sessions(records)

    total_subjects = len(subjects)
    total_enrollments = sum(int(s.get("total_students", 0)) for s in subjects)
    total_sessions = len(summary) if not summary.empty else 0
    avg_rate = f"{round(summary['Rate_Pct'].mean())}%" if not summary.empty else "—"

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        kpi_card("Total Subjects", total_subjects, "Active courses", accent="blue")
    with k2:
        kpi_card("Enrolled Students", total_enrollments, "Across your subjects", accent="teal")
    with k3:
        kpi_card("Attendance Sessions", total_sessions, "Saved roll calls", accent="navy")
    with k4:
        kpi_card("Avg Attendance Rate", avg_rate, "Across recorded sessions", accent="success")

    st.space("small")

    left_col, right_col = st.columns([1.7, 1], gap="large")

    with left_col:
        with st.container(border=True):
            st.subheader("Latest Attendance Activity")
            if summary.empty:
                st.info(
                    "No attendance sessions recorded yet. Use **Take Attendance** to scan classroom photos or voice."
                )
            else:
                latest_df = summary.head(6)[["Time", "Subject", "Subject Code", "Attendance Stats"]]
                st.dataframe(latest_df, width="stretch", hide_index=True)

    with right_col:
        with st.container(border=True):
            st.subheader("Quick Actions")
            st.caption("Jump directly to your most common classroom workflows.")
            if st.button(
                "Take Classroom Attendance",
                type="primary",
                width="stretch",
                icon=":material/photo_camera:",
            ):
                st.session_state.current_teacher_tab = "take_attendance"
                st.rerun()
            if st.button(
                "Create New Subject",
                type="secondary",
                width="stretch",
                icon=":material/add:",
            ):
                create_subject_dialog(teacher_id)
            if st.button(
                "View Full Attendance Records",
                type="tertiary",
                width="stretch",
                icon=":material/table_chart:",
            ):
                st.session_state.current_teacher_tab = "attendance_records"
                st.rerun()

            st.divider()
            st.markdown(
                f"Active Face AI Threshold: {badge_html(f'L2 <= {FACE_RECOGNITION_THRESHOLD:.2f}', 'info')}",
                unsafe_allow_html=True,
            )


def teacher_tab_take_attendance():
    teacher_id = st.session_state.teacher_data["teacher_id"]
    render_section_header(
        "Take AI Attendance",
        "Select a subject and mark attendance using multi-photo Face AI or Voice Recognition.",
    )

    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []
    if "uploaded_photo_keys" not in st.session_state:
        st.session_state.uploaded_photo_keys = set()

    subjects = get_teacher_subjects(teacher_id)
    if not subjects:
        st.warning("You haven't created any subjects yet. Create a subject first in Manage Subjects.")
        if st.button("Go to Manage Subjects", type="primary", icon=":material/add:"):
            st.session_state.current_teacher_tab = "manage_subjects"
            st.rerun()
        return

    subject_options = {f"{s['name']} ({s['subject_code']} • Sec {s['section']})": s for s in subjects}

    with st.container(border=True):
        col1, col2, col3 = st.columns([2.4, 1.1, 1.1], vertical_alignment="bottom")

        with col1:
            selected_subject_label = st.selectbox("Select Subject", options=list(subject_options.keys()))

        selected_subject = subject_options[selected_subject_label]
        selected_subject_id = selected_subject["subject_id"]

        with col2:
            if st.button("View Students", type="secondary", icon=":material/groups:", width="stretch"):
                enrolled_students_dialog(
                    selected_subject_id,
                    selected_subject["name"],
                    selected_subject["subject_code"],
                )

        with col3:
            if st.button("Add Photos", type="primary", icon=":material/photo_prints:", width="stretch"):
                add_photos_dialog()

        st.caption(
            f"Face matching uses Euclidean distance on 128-D dlib embeddings "
            f"(configured threshold: `{FACE_RECOGNITION_THRESHOLD:.2f}`)."
        )

    if st.session_state.attendance_images:
        st.space("small")
        st.subheader(f"Queued Classroom Photos ({len(st.session_state.attendance_images)})")
        gallery_cols = st.columns(4)

        remove_idx = None
        for idx, img in enumerate(st.session_state.attendance_images):
            with gallery_cols[idx % 4]:
                with st.container(border=True):
                    st.image(img, width="stretch", caption=f"Photo {idx + 1}")
                    if st.button(
                        "Remove",
                        key=f"remove_photo_{idx}",
                        type="tertiary",
                        width="stretch",
                        icon=":material/close:",
                    ):
                        remove_idx = idx

        if remove_idx is not None:
            st.session_state.attendance_images.pop(remove_idx)
            if not st.session_state.attendance_images:
                st.session_state.uploaded_photo_keys = set()
            st.rerun()
    else:
        st.info("Click **Add Photos** to capture or upload classroom images, or use **Use Voice Attendance** below.")

    has_photos = bool(st.session_state.attendance_images)
    st.space("small")
    c1, c2, c3 = st.columns(3)

    with c1:
        if st.button(
            "Clear All Photos",
            width="stretch",
            type="tertiary",
            icon=":material/delete:",
            disabled=not has_photos,
        ):
            st.session_state.attendance_images = []
            st.session_state.uploaded_photo_keys = set()
            st.rerun()

    with c2:
        if st.button(
            "Run Face AI Analysis",
            width="stretch",
            type="primary",
            icon=":material/analytics:",
            disabled=not has_photos,
        ):
            enrolled_students = get_subject_students(selected_subject_id)
            if not enrolled_students:
                st.warning("No students are enrolled in this course.")
            else:
                enrolled_ids = [
                    int(node["students"]["student_id"])
                    for node in enrolled_students
                    if node.get("students") and node["students"].get("student_id") is not None
                ]

                with st.spinner("Scanning classroom photos and matching 128-D face embeddings..."):
                    all_detected_sources: dict[int, list[str]] = {}
                    best_distances: dict[int, float] = {}
                    annotated_images = []
                    total_faces_detected = 0
                    warnings_list = []

                    for idx, img in enumerate(st.session_state.attendance_images):
                        img_np = np.array(img.convert("RGB"))
                        rec = recognize_faces(
                            img_np,
                            resemblance_threshold=FACE_RECOGNITION_THRESHOLD,
                            allowed_student_ids=enrolled_ids,
                        )
                        total_faces_detected += rec["num_faces"]

                        if rec["status"] in ("invalid_image", "no_faces_detected", "no_enrolled_embeddings"):
                            warnings_list.append(f"Photo {idx + 1}: {rec['message']}")

                        for sid, match_info in rec["matches"].items():
                            student_id = int(sid)
                            all_detected_sources.setdefault(student_id, []).append(f"Photo {idx + 1}")
                            dist = float(match_info["distance"])
                            if student_id not in best_distances or dist < best_distances[student_id]:
                                best_distances[student_id] = dist

                        if rec["face_annotations"]:
                            annotated = draw_annotated_faces(img_np, rec["face_annotations"])
                            if annotated is not None:
                                annotated_images.append((f"Photo {idx + 1} ({rec['num_faces']} faces)", annotated))

                    for w in warnings_list:
                        st.warning(w)

                    results, attendance_to_log = [], []
                    current_timestamp = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
                    seen_student_ids = set()

                    for node in enrolled_students:
                        student = node.get("students")
                        if not student:
                            continue
                        sid = int(student["student_id"])
                        if sid in seen_student_ids:
                            continue
                        seen_student_ids.add(sid)

                        sources = all_detected_sources.get(sid, [])
                        is_present = len(sources) > 0
                        if is_present:
                            dist_val = best_distances.get(sid)
                            source_str = (
                                f"{', '.join(sources)} (d={dist_val:.2f})"
                                if dist_val is not None
                                else ", ".join(sources)
                            )
                        else:
                            source_str = "—"

                        results.append(
                            {
                                "Name": student["name"],
                                "ID": sid,
                                "Source": source_str,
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

                    summary_note = (
                        f"Processed {len(st.session_state.attendance_images)} photo(s): "
                        f"detected {total_faces_detected} face(s), matched {len(all_detected_sources)} "
                        f"enrolled student(s) at threshold L2 <= {FACE_RECOGNITION_THRESHOLD:.2f}."
                    )
                    attendance_result_dialog(
                        pd.DataFrame(results),
                        attendance_to_log,
                        annotated_images=annotated_images,
                        summary_note=summary_note,
                    )

    with c3:
        if st.button("Use Voice Attendance", type="secondary", width="stretch", icon=":material/mic:"):
            voice_attendance_dialog(selected_subject_id)


def teacher_tab_manage_subjects():
    teacher_id = st.session_state.teacher_data["teacher_id"]
    col1, col2 = st.columns([2.2, 1], vertical_alignment="center")
    with col1:
        render_section_header(
            "Manage Subjects",
            "Create courses, inspect enrolled rosters, and share join codes or QR links.",
        )

    with col2:
        if st.button("Create New Subject", type="primary", width="stretch", icon=":material/add:"):
            create_subject_dialog(teacher_id)

    st.divider()

    subjects = get_teacher_subjects(teacher_id)
    if subjects:
        cols = st.columns(2, gap="medium")
        for idx, sub in enumerate(subjects):
            stats = [
                ("👥", "Students", sub["total_students"]),
                ("🗓️", "Classes", sub["total_classes"]),
            ]

            def card_actions(sub=sub):
                b1, b2 = st.columns(2, gap="small")
                with b1:
                    if st.button(
                        "View Students",
                        key=f"students_{sub['subject_id']}",
                        width="stretch",
                        type="primary",
                        icon=":material/groups:",
                    ):
                        enrolled_students_dialog(sub["subject_id"], sub["name"], sub["subject_code"])
                with b2:
                    if st.button(
                        f"Share ({sub['subject_code']})",
                        key=f"share_{sub['subject_id']}",
                        width="stretch",
                        type="secondary",
                        icon=":material/share:",
                    ):
                        share_subject_dialog(sub["name"], sub["subject_code"])

            with cols[idx % 2]:
                with st.container(border=False):
                    subject_card(
                        name=sub["name"],
                        code=sub["subject_code"],
                        section=sub["section"],
                        stats=stats,
                        footer_callback=card_actions,
                    )
    else:
        st.info("No subjects found yet. Click **Create New Subject** above to add your first class.")


def teacher_tab_attendance_records():
    render_section_header(
        "Attendance Records",
        "Search, filter by subject or date range, and export attendance summaries as CSV.",
    )

    teacher_id = st.session_state.teacher_data["teacher_id"]
    records = get_attendance_for_teacher(teacher_id)

    if not records:
        st.info(
            "No attendance records yet. Run Face AI Analysis or Voice Attendance in the Take Attendance tab."
        )
        return

    summary = _summarize_sessions(records)

    with st.container(border=True):
        f1, f2, f3 = st.columns([1.4, 1.3, 1.3], gap="medium")
        with f1:
            search_query = st.text_input(
                "Search Subject or Code",
                placeholder="e.g. CS101 or Machine Learning",
            ).strip().lower()
        with f2:
            subject_choices = ["All Subjects"] + sorted(summary["Subject"].unique().tolist())
            selected_filter = st.selectbox("Filter by Subject", options=subject_choices)
        with f3:
            valid_dates = [d for d in summary["date"].dropna().tolist()]
            min_date = min(valid_dates) if valid_dates else None
            max_date = max(valid_dates) if valid_dates else None
            date_range = None
            if min_date and max_date:
                date_range = st.date_input(
                    "Date Range",
                    value=(min_date, max_date),
                    min_value=min_date,
                    max_value=max_date,
                )

    filtered = summary.copy()
    if search_query:
        filtered = filtered[
            filtered["Subject"].str.lower().str.contains(search_query, na=False)
            | filtered["Subject Code"].str.lower().str.contains(search_query, na=False)
        ]
    if selected_filter != "All Subjects":
        filtered = filtered[filtered["Subject"] == selected_filter]
    if date_range and isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = date_range
        filtered = filtered[(filtered["date"] >= start_d) & (filtered["date"] <= end_d)]

    s1, s2, s3 = st.columns(3)
    s1.metric("Filtered Sessions", len(filtered))
    s2.metric(
        "Total Marks Logged",
        int(filtered["Total_Count"].sum()) if not filtered.empty else 0,
    )
    s3.metric(
        "Avg Attendance Rate",
        f"{round(filtered['Rate_Pct'].mean())}%" if not filtered.empty else "—",
    )

    display_df = filtered.sort_values(by="ts_group", ascending=False)[
        ["Time", "Subject", "Subject Code", "Attendance Stats"]
    ]

    st.dataframe(display_df, width="stretch", hide_index=True)

    csv_data = display_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Export Attendance CSV",
        data=csv_data,
        file_name="attendance_records.csv",
        mime="text/csv",
        type="primary",
        icon=":material/download:",
    )


def login_teacher(username, password):
    if not username or not password:
        return False

    teacher = teacher_login(username, password)
    if teacher:
        st.session_state.user_role = "teacher"
        st.session_state.teacher_data = teacher
        st.session_state.is_logged_in = True
        return True

    return False


def teacher_screen_login():
    c1, c2 = st.columns([3, 1.2], vertical_alignment="center", gap="medium")
    with c1:
        header_dashboard("Teacher Portal")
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

    _, center_col, _ = st.columns([0.6, 2, 0.6])
    with center_col:
        with st.container(border=True):
            st.header("Teacher Sign In")
            st.caption("Access your classroom subjects, AI roll calls, and attendance reports.")
            st.space("small")

            teacher_username = st.text_input("Username", placeholder="e.g. ananyaroy")
            teacher_pass = st.text_input("Password", type="password", placeholder="Enter your password")

            st.space("small")
            btnc1, btnc2 = st.columns(2)
            with btnc1:
                if st.button(
                    "Login",
                    type="primary",
                    icon=":material/passkey:",
                    shortcut="control+enter",
                    width="stretch",
                ):
                    if login_teacher(teacher_username, teacher_pass):
                        teacher_name = st.session_state.teacher_data["name"]
                        st.toast(f"Welcome back, {teacher_name}!", icon="👋")
                        time.sleep(0.6)
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

            with btnc2:
                if st.button(
                    "Register Instead",
                    type="secondary",
                    icon=":material/person_add:",
                    width="stretch",
                ):
                    st.session_state.teacher_login_type = "register"
                    st.rerun()

    footer_dashboard()


def register_teacher(teacher_username, teacher_name, teacher_pass, teacher_pass_confirm):
    teacher_username = (teacher_username or "").strip()
    teacher_name = (teacher_name or "").strip()

    if not teacher_username or not teacher_name or not teacher_pass:
        return False, "All fields are required."
    if check_teacher_exists(teacher_username):
        return False, "Username is already taken."
    if teacher_pass != teacher_pass_confirm:
        return False, "Passwords do not match."

    try:
        create_teacher(teacher_username, teacher_pass, teacher_name)
        return True, "Account created successfully! Redirecting to login..."
    except Exception as e:
        return False, f"Registration failed: {e}"


def teacher_screen_register():
    c1, c2 = st.columns([3, 1.2], vertical_alignment="center", gap="medium")
    with c1:
        header_dashboard("Teacher Portal")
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

    _, center_col, _ = st.columns([0.6, 2, 0.6])
    with center_col:
        with st.container(border=True):
            st.header("Create Teacher Account")
            st.caption("Set up your faculty account to create courses and manage AI attendance.")
            st.space("small")

            teacher_username = st.text_input("Username", placeholder="e.g. ananyaroy")
            teacher_name = st.text_input("Full Name", placeholder="e.g. Dr. Ananya Roy")
            teacher_pass = st.text_input("Password", type="password", placeholder="Create a password")
            teacher_pass_confirm = st.text_input(
                "Confirm Password", type="password", placeholder="Re-enter your password"
            )

            st.space("small")
            btnc1, btnc2 = st.columns(2)
            with btnc1:
                if st.button(
                    "Register Now",
                    type="primary",
                    icon=":material/person_add:",
                    shortcut="control+enter",
                    width="stretch",
                ):
                    success, message = register_teacher(
                        teacher_username, teacher_name, teacher_pass, teacher_pass_confirm
                    )
                    if success:
                        st.success(message)
                        time.sleep(1.2)
                        st.session_state.teacher_login_type = "login"
                        st.rerun()
                    else:
                        st.error(message)

            with btnc2:
                if st.button(
                    "Login Instead",
                    type="secondary",
                    icon=":material/passkey:",
                    width="stretch",
                ):
                    st.session_state.teacher_login_type = "login"
                    st.rerun()

    footer_dashboard()
