

import dlib
import numpy as np
import face_recognition_models
import streamlit as st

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


def get_face_embeddings(image_np):
    detector, sp, facerec = load_dlib_models()
    faces = detector(image_np, 1)

    encodings = []

    for face in faces:
        shape = sp(image_np, face)
        face_descriptor = facerec.compute_face_descriptor(image_np, shape, 1)  # 128-dim embedding
        encodings.append(np.array(face_descriptor))
    return encodings


def get_trained_model():
    X = []
    y = []

    student_db = get_all_students()

    if not student_db:
        return None

    for student in student_db:
        embedding = student.get('face_embedding')
        if embedding and len(embedding) == 128:
            X.append(np.array(embedding, dtype=np.float64))
            y.append(int(student.get('student_id')))

    if len(X) == 0:
        return 0

    return {'X': np.vstack(X), 'y': y}


def train_classifier():
    model_data = get_trained_model()
    return bool(model_data)


def predict_attendance(class_image_np, resemblance_threshold=0.55):
    encodings = get_face_embeddings(class_image_np)
    detected_student = {}

    model_data = get_trained_model()
    if not model_data:
        return detected_student, [], len(encodings)

    X_train = model_data['X']
    y_train = model_data['y']
    all_students = sorted(list(set(y_train)))

    for encoding in encodings:
        distances = np.linalg.norm(X_train - encoding, axis=1)
        best_idx = int(np.argmin(distances))
        best_match_score = float(distances[best_idx])

        if best_match_score <= resemblance_threshold:
            predicted_id = int(y_train[best_idx])
            detected_student[predicted_id] = True

    return detected_student, all_students, len(encodings)

