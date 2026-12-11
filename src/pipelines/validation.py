"""Validation helper for Euclidean-distance face recognition threshold tuning.

Evaluates genuine student pairs vs. impostor pairs using L2 distance between
128-dimensional embeddings, reporting False Acceptance Rate (FAR),
False Rejection Rate (FRR), and pair accuracy across candidate thresholds.

Run as a standalone check:
    python -m src.pipelines.validation
"""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from src.config import FACE_RECOGNITION_THRESHOLD


@dataclass(frozen=True)
class ThresholdMetrics:
    threshold: float
    genuine_pairs: int
    impostor_pairs: int
    true_accepts: int
    false_rejects: int
    false_accepts: int
    true_rejects: int
    far: float
    frr: float
    accuracy: float


def evaluate_threshold(
    embeddings: np.ndarray,
    labels: list[int | str],
    threshold: float = FACE_RECOGNITION_THRESHOLD,
) -> ThresholdMetrics:
    """Evaluate all unique embedding pairs under an Euclidean distance threshold."""
    if len(embeddings) != len(labels):
        raise ValueError("embeddings and labels must have the same length.")
    if len(embeddings) < 2:
        raise ValueError("At least two embeddings are required for pair evaluation.")

    vecs = np.asarray(embeddings, dtype=np.float64)
    n = len(vecs)

    tp = fp = tn = fn = 0
    genuine_pairs = impostor_pairs = 0

    for i in range(n):
        for j in range(i + 1, n):
            dist = float(np.linalg.norm(vecs[i] - vecs[j]))
            is_match = dist <= threshold
            same_person = labels[i] == labels[j]

            if same_person:
                genuine_pairs += 1
                if is_match:
                    tp += 1
                else:
                    fn += 1
            else:
                impostor_pairs += 1
                if is_match:
                    fp += 1
                else:
                    tn += 1

    far = (fp / impostor_pairs) if impostor_pairs else 0.0
    frr = (fn / genuine_pairs) if genuine_pairs else 0.0
    total = genuine_pairs + impostor_pairs
    acc = ((tp + tn) / total) if total else 0.0

    return ThresholdMetrics(
        threshold=threshold,
        genuine_pairs=genuine_pairs,
        impostor_pairs=impostor_pairs,
        true_accepts=tp,
        false_rejects=fn,
        false_accepts=fp,
        true_rejects=tn,
        far=far,
        frr=frr,
        accuracy=acc,
    )


def sweep_thresholds(
    embeddings: np.ndarray,
    labels: list[int | str],
    thresholds: tuple[float, ...] = (0.50, 0.55, 0.60, 0.70, FACE_RECOGNITION_THRESHOLD, 0.90),
) -> list[ThresholdMetrics]:
    """Evaluate multiple Euclidean distance thresholds for calibration."""
    unique_sorted = tuple(sorted(set(thresholds)))
    return [evaluate_threshold(embeddings, labels, t) for t in unique_sorted]


def _generate_benchmark_dataset(
    num_identities: int = 8,
    samples_per_identity: int = 3,
    seed: int = 42,
) -> tuple[np.ndarray, list[int]]:
    """Create reproducible 128-D normalized embeddings for offline sanity checks."""
    rng = np.random.default_rng(seed)
    embeddings = []
    labels = []

    for identity in range(num_identities):
        centroid = rng.normal(0.0, 0.12, size=128)
        for _ in range(samples_per_identity):
            sample = centroid + rng.normal(0.0, 0.032, size=128)
            embeddings.append(sample)
            labels.append(identity)

    return np.vstack(embeddings), labels


if __name__ == "__main__":
    embs, lbls = _generate_benchmark_dataset()
    print(f"Configured FACE_RECOGNITION_THRESHOLD = {FACE_RECOGNITION_THRESHOLD}")
    print("Threshold | Genuine | Impostor |   FAR  |   FRR  | Accuracy")
    print("-" * 62)
    for m in sweep_thresholds(embs, lbls):
        print(
            f"  {m.threshold:5.2f}   |   {m.genuine_pairs:3d}   |   {m.impostor_pairs:4d}   | "
            f"{m.far:6.2%} | {m.frr:6.2%} |  {m.accuracy:6.2%}"
        )
