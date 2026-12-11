"""Speaker recognition pipeline using Resemblyzer 256-D embeddings."""

import io
import librosa
import numpy as np
from resemblyzer import VoiceEncoder, preprocess_wav
import streamlit as st

from src.config import (
    VOICE_MIN_SEGMENT_SECONDS,
    VOICE_RECOGNITION_THRESHOLD,
    VOICE_VAD_TOP_DB,
)


@st.cache_resource
def load_voice_encoder():
    return VoiceEncoder()


def _normalize_vector(vec) -> np.ndarray | None:
    arr = np.asarray(vec, dtype=np.float64)
    if arr.ndim != 1 or arr.size == 0 or not np.all(np.isfinite(arr)):
        return None
    norm = float(np.linalg.norm(arr))
    if norm <= 0.0:
        return None
    return arr / norm


def get_voice_embedding(audio_bytes):
    try:
        encoder = load_voice_encoder()
        audio, _ = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        wav = preprocess_wav(audio)
        embedding = encoder.embed_utterance(wav)
        return embedding.tolist()
    except Exception:
        st.error("Voice recognition failed while processing the audio recording.")
        return None


def identify_speaker(
    new_embedding,
    candidates_dict,
    threshold: float = VOICE_RECOGNITION_THRESHOLD,
):
    query_vec = _normalize_vector(new_embedding)
    if query_vec is None or not candidates_dict:
        return None, 0.0

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():
        cand_vec = _normalize_vector(stored_embedding)
        if cand_vec is not None and cand_vec.shape == query_vec.shape:
            similarity = float(np.dot(query_vec, cand_vec))
            if similarity > best_score:
                best_score = similarity
                best_sid = sid

    if best_score >= threshold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(
    audio_bytes,
    candidates_dict,
    threshold: float = VOICE_RECOGNITION_THRESHOLD,
):
    try:
        encoder = load_voice_encoder()
        audio, sr = librosa.load(io.BytesIO(audio_bytes), sr=16000)
        segments = librosa.effects.split(audio, top_db=VOICE_VAD_TOP_DB)

        identified_results = {}

        for start, end in segments:
            if (end - start) < sr * VOICE_MIN_SEGMENT_SECONDS:
                continue
            segment_audio = audio[start:end]
            wav = preprocess_wav(segment_audio)
            embedding = encoder.embed_utterance(wav)

            sid, score = identify_speaker(embedding, candidates_dict, threshold)
            if sid is not None:
                if sid not in identified_results or score > identified_results[sid]:
                    identified_results[sid] = score

        return identified_results
    except Exception:
        st.error("Unable to analyze classroom audio. Please record again in a quieter environment.")
        return {}
