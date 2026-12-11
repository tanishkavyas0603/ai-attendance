"""Facial recognition pipeline using dlib 128-D embeddings and Euclidean distance."""

from __future__ import annotations

import dlib
import face_recognition_models
import numpy as np
from PIL import Image, ImageDraw
import streamlit as st

from src.config import (
    FACE_RECOGNITION_THRESHOLD,
    MIN_FACE_SIZE_PX,
    MIN_IMAGE_DIMENSION,
    MIN_IMAGE_STD,
)
from src.database.db import get_all_students


@st.cache_resource
def load_dlib_models():
    detector = dlib.get_frontal_face_detector()
    sp = dlib.shape_predictor(
        face_recognition_models.pose_predictor_model_location()
    )
    facerec = dlib.face_recognition_model_v1(
        face_recognition_models.face_recognition_model_location()
    )
    return detector, sp, facerec


def preprocess_rgb_image(image_input) -> tuple[np.ndarray | None, str | None]:
    """Validate and normalize an image into a contiguous uint8 RGB NumPy array.

    Returns:
        (rgb_array, error_message) where error_message is None on success.
    """
    if image_input is None:
        return None, "No image was provided."

    try:
        if isinstance(image_input, Image.Image):
            rgb_img = image_input.convert("RGB")
            arr = np.asarray(rgb_img, dtype=np.uint8)
        elif isinstance(image_input, np.ndarray):
            arr = image_input
        else:
            return None, "Unsupported image format."
    except Exception:
        return None, "Unable to decode the provided image."

    if arr.ndim == 2:
        arr = np.stack([arr, arr, arr], axis=-1)
    elif arr.ndim == 3 and arr.shape[2] == 4:
        arr = arr[:, :, :3]
    elif arr.ndim != 3 or arr.shape[2] != 3:
        return None, "Image must have valid RGB color channels."

    if arr.dtype != np.uint8:
        if np.issubdtype(arr.dtype, np.floating) and arr.max(initial=0.0) <= 1.0:
            arr = np.clip(arr * 255.0, 0, 255).astype(np.uint8)
        else:
            arr = np.clip(arr, 0, 255).astype(np.uint8)

    height, width = arr.shape[:2]
    if height < MIN_IMAGE_DIMENSION or width < MIN_IMAGE_DIMENSION:
        return (
            None,
            f"Image resolution ({width}x{height}) is too small for reliable face detection.",
        )

    if float(np.std(arr)) < MIN_IMAGE_STD:
        return (
            None,
            "Image appears blank or extremely low-contrast. Please capture a clear photo.",
        )

    return np.ascontiguousarray(arr, dtype=np.uint8), None


def get_face_embeddings_with_boxes(
    image_np,
) -> tuple[list[np.ndarray], list[tuple[int, int, int, int]], str | None]:
    """Extract 128-D dlib face embeddings and bounding boxes from an image.

    Returns:
        (encodings, boxes, error_message) where each box is (top, right, bottom, left).
    """
    rgb_image, error = preprocess_rgb_image(image_np)
    if error is not None or rgb_image is None:
        return [], [], error

    detector, sp, facerec = load_dlib_models()
    faces = detector(rgb_image, 1)

    encodings: list[np.ndarray] = []
    boxes: list[tuple[int, int, int, int]] = []
    img_h, img_w = rgb_image.shape[:2]

    for face in faces:
        left = max(0, int(face.left()))
        top = max(0, int(face.top()))
        right = min(img_w, int(face.right()))
        bottom = min(img_h, int(face.bottom()))

        if (right - left) < MIN_FACE_SIZE_PX or (bottom - top) < MIN_FACE_SIZE_PX:
            continue

        shape = sp(rgb_image, face)
        face_descriptor = facerec.compute_face_descriptor(rgb_image, shape, 1)
        encodings.append(np.array(face_descriptor, dtype=np.float64))
        boxes.append((top, right, bottom, left))

    return encodings, boxes, None


def get_face_embeddings(image_np) -> list[np.ndarray]:
    """Extract 128-dimensional dlib face embeddings from an RGB image."""
    encodings, _, _ = get_face_embeddings_with_boxes(image_np)
    return encodings


def get_trained_model(allowed_student_ids=None):
    """Load valid 128-D student embeddings from Supabase.

    Args:
        allowed_student_ids: Optional iterable of student_ids to restrict matching to
            (e.g., students enrolled in the active subject).
    """
    student_db = get_all_students()
    if not student_db:
        return None

    allowed_set = (
        {int(sid) for sid in allowed_student_ids}
        if allowed_student_ids is not None
        else None
    )

    X = []
    y = []
    names = {}

    for student in student_db:
        raw_sid = student.get("student_id")
        if raw_sid is None:
            continue
        sid = int(raw_sid)
        if allowed_set is not None and sid not in allowed_set:
            continue

        embedding = student.get("face_embedding")
        if embedding and len(embedding) == 128:
            vec = np.asarray(embedding, dtype=np.float64)
            if np.all(np.isfinite(vec)):
                X.append(vec)
                y.append(sid)
                names[sid] = student.get("name", f"Student {sid}")

    if not X:
        return None

    return {"X": np.vstack(X), "y": y, "names": names}


def train_classifier() -> bool:
    """Verify that at least one valid student face embedding is available."""
    return get_trained_model() is not None


def recognize_faces(
    class_image_np,
    resemblance_threshold: float = FACE_RECOGNITION_THRESHOLD,
    allowed_student_ids=None,
) -> dict:
    """Detect faces in an image and match against 128-D dlib embeddings via L2 distance.

    Increasing ``resemblance_threshold`` (default ``FACE_RECOGNITION_THRESHOLD = 0.8``)
    makes Euclidean matching more permissive. Each student_id is assigned at most once
    per image using a greedy closest-distance pairing to avoid duplicate matches.
    """
    encodings, boxes, preprocess_error = get_face_embeddings_with_boxes(class_image_np)
    if preprocess_error is not None:
        return {
            "status": "invalid_image",
            "message": preprocess_error,
            "matches": {},
            "all_student_ids": [],
            "num_faces": 0,
            "unmatched_faces": 0,
            "face_annotations": [],
        }

    if not encodings:
        return {
            "status": "no_faces_detected",
            "message": "No clear faces were detected in the image. Ensure adequate lighting and front-facing angles.",
            "matches": {},
            "all_student_ids": [],
            "num_faces": 0,
            "unmatched_faces": 0,
            "face_annotations": [],
        }

    model_data = get_trained_model(allowed_student_ids=allowed_student_ids)
    if not model_data:
        annotations = [
            {
                "box": box,
                "matched": False,
                "student_id": None,
                "name": "Unknown",
                "distance": None,
            }
            for box in boxes
        ]
        return {
            "status": "no_enrolled_embeddings",
            "message": "No registered face embeddings are available to match against.",
            "matches": {},
            "all_student_ids": [],
            "num_faces": len(encodings),
            "unmatched_faces": len(encodings),
            "face_annotations": annotations,
        }

    X_train = model_data["X"]
    y_train = model_data["y"]
    names_map = model_data["names"]
    all_students = sorted(set(y_train))

    # Build all (distance, face_idx, student_id) pairs within threshold and resolve
    # greedily from lowest Euclidean distance to prevent two faces in the same photo
    # from claiming the same student_id.
    candidate_pairs: list[tuple[float, int, int]] = []
    for face_idx, encoding in enumerate(encodings):
        distances = np.linalg.norm(X_train - encoding, axis=1)
        for train_idx, dist in enumerate(distances):
            dist_val = float(dist)
            if dist_val <= resemblance_threshold:
                candidate_pairs.append((dist_val, face_idx, int(y_train[train_idx])))

    candidate_pairs.sort(key=lambda item: item[0])

    assigned_faces: dict[int, tuple[int, float]] = {}
    assigned_students: set[int] = set()

    for dist_val, face_idx, sid in candidate_pairs:
        if face_idx in assigned_faces or sid in assigned_students:
            continue
        assigned_faces[face_idx] = (sid, dist_val)
        assigned_students.add(sid)

    matches: dict[int, dict] = {}
    annotations: list[dict] = []

    for face_idx, box in enumerate(boxes):
        if face_idx in assigned_faces:
            sid, dist_val = assigned_faces[face_idx]
            student_name = names_map.get(sid, f"Student {sid}")
            matches[sid] = {
                "distance": dist_val,
                "box": box,
                "name": student_name,
            }
            annotations.append(
                {
                    "box": box,
                    "matched": True,
                    "student_id": sid,
                    "name": student_name,
                    "distance": dist_val,
                }
            )
        else:
            annotations.append(
                {
                    "box": box,
                    "matched": False,
                    "student_id": None,
                    "name": "Unknown",
                    "distance": None,
                }
            )

    unmatched_count = len(encodings) - len(matches)
    return {
        "status": "ok",
        "message": f"Detected {len(encodings)} face(s); matched {len(matches)} student(s).",
        "matches": matches,
        "all_student_ids": all_students,
        "num_faces": len(encodings),
        "unmatched_faces": unmatched_count,
        "face_annotations": annotations,
    }


def predict_attendance(
    class_image_np,
    resemblance_threshold: float = FACE_RECOGNITION_THRESHOLD,
    allowed_student_ids=None,
):
    """Identify enrolled students in an image using Euclidean distance on 128-D embeddings.

    Args:
        class_image_np: RGB image array (or PIL Image).
        resemblance_threshold: Maximum Euclidean (L2) distance for a match. Defaults to
            ``FACE_RECOGNITION_THRESHOLD`` (0.8). Increasing this threshold makes
            matching more permissive.
        allowed_student_ids: Optional iterable of student IDs to restrict candidates.

    Returns:
        (detected_student_dict, all_student_ids, num_detected_faces)
    """
    result = recognize_faces(
        class_image_np,
        resemblance_threshold=resemblance_threshold,
        allowed_student_ids=allowed_student_ids,
    )
    detected_student = {sid: True for sid in result["matches"].keys()}
    return detected_student, result["all_student_ids"], result["num_faces"]


def draw_annotated_faces(image_input, face_annotations: list[dict]) -> Image.Image | None:
    """Draw bounding boxes and identity labels on a copy of the classroom image."""
    rgb_image, error = preprocess_rgb_image(image_input)
    if error is not None or rgb_image is None:
        return None

    annotated = Image.fromarray(rgb_image)
    draw = ImageDraw.Draw(annotated)
    stroke_w = max(2, min(annotated.size) // 250)

    for item in face_annotations:
        top, right, bottom, left = item["box"]
        matched = bool(item.get("matched"))
        color = (22, 163, 74) if matched else (220, 38, 38)
        draw.rectangle([left, top, right, bottom], outline=color, width=stroke_w)

        label = item.get("name", "Unknown")
        if matched and item.get("distance") is not None:
            label = f"{label} (d={item['distance']:.2f})"

        text_y = max(4, top - 18)
        text_bbox = draw.textbbox((left, text_y), label)
        pad = 3
        draw.rectangle(
            [
                text_bbox[0] - pad,
                text_bbox[1] - pad,
                text_bbox[2] + pad,
                text_bbox[3] + pad,
            ],
            fill=color,
        )
        draw.text((left, text_y), label, fill=(255, 255, 255))

    return annotated
