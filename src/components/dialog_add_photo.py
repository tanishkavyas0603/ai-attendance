import streamlit as st
from PIL import Image, UnidentifiedImageError


@st.dialog("Capture or Upload Classroom Photos")
def add_photos_dialog():
    st.caption("Add one or more clear, well-lit classroom photos for facial recognition.")

    if "photo_tab" not in st.session_state:
        st.session_state.photo_tab = "camera"
    if "attendance_images" not in st.session_state:
        st.session_state.attendance_images = []
    if "uploaded_photo_keys" not in st.session_state:
        st.session_state.uploaded_photo_keys = set()

    t1, t2 = st.columns(2)
    with t1:
        type_camera = "primary" if st.session_state.photo_tab == "camera" else "tertiary"
        if st.button("Camera Snapshot", type=type_camera, width="stretch", icon=":material/photo_camera:"):
            st.session_state.photo_tab = "camera"
            st.rerun()

    with t2:
        type_upload = "primary" if st.session_state.photo_tab == "upload" else "tertiary"
        if st.button("Upload Images", type=type_upload, width="stretch", icon=":material/upload_file:"):
            st.session_state.photo_tab = "upload"
            st.rerun()

    if st.session_state.photo_tab == "camera":
        cam_photo = st.camera_input("Take Classroom Snapshot", key="dialog_cam")
        if cam_photo:
            cam_key = ("camera", cam_photo.name, cam_photo.size)
            if cam_key not in st.session_state.uploaded_photo_keys:
                try:
                    img = Image.open(cam_photo).convert("RGB")
                    st.session_state.attendance_images.append(img)
                    st.session_state.uploaded_photo_keys.add(cam_key)
                    st.toast("Snapshot added to queue.")
                except (UnidentifiedImageError, Exception):
                    st.error("Could not decode the captured snapshot. Please try again.")

    if st.session_state.photo_tab == "upload":
        uploaded_files = st.file_uploader(
            "Select classroom image files",
            type=["jpg", "png", "jpeg"],
            accept_multiple_files=True,
            key="dialog_upload",
        )
        if uploaded_files:
            added = 0
            for f in uploaded_files:
                file_key = ("upload", f.name, f.size)
                if file_key in st.session_state.uploaded_photo_keys:
                    continue
                try:
                    img = Image.open(f).convert("RGB")
                    st.session_state.attendance_images.append(img)
                    st.session_state.uploaded_photo_keys.add(file_key)
                    added += 1
                except (UnidentifiedImageError, Exception):
                    st.warning(f"Skipped invalid image file: {f.name}")
            if added:
                st.toast(f"Added {added} photo(s) to queue.")

    if st.session_state.attendance_images:
        st.info(f"Queued photos ready for analysis: **{len(st.session_state.attendance_images)}**")

    st.divider()
    if st.button("Done", type="primary", width="stretch"):
        st.rerun()
