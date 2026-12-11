"""Centralized recognition and validation configuration for SnapClass.

All biometric matching thresholds and preprocessing bounds live here so that
classroom attendance, Student Face ID login, voice attendance, and validation
tools share a single source of truth.
"""

import os


def _float_env(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


# Euclidean (L2) distance threshold for 128-dimensional dlib face embeddings.
# Lower L2 distance indicates closer facial similarity.
# NOTE: Increasing this threshold from the earlier 0.55 value to 0.8 makes
# matching more permissive (fewer missed detections / false rejections, at the
# potential cost of more false acceptances). Keep configurable and tune against
# empirical validation data rather than assuming higher threshold = higher accuracy.
FACE_RECOGNITION_THRESHOLD: float = _float_env("FACE_RECOGNITION_THRESHOLD", 0.8)

# Image quality & detection safeguards for dlib RGB preprocessing.
MIN_IMAGE_DIMENSION: int = 80
MIN_IMAGE_STD: float = 5.0
MIN_FACE_SIZE_PX: int = 36

# Dot-product (cosine) similarity threshold for normalized 256-D Resemblyzer
# speaker embeddings. Higher similarity indicates closer voice match.
VOICE_RECOGNITION_THRESHOLD: float = _float_env("VOICE_RECOGNITION_THRESHOLD", 0.65)
VOICE_VAD_TOP_DB: int = 30
VOICE_MIN_SEGMENT_SECONDS: float = 0.5
