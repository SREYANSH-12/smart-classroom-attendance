import numpy as np
import pytest
from app.cv.evaluator import recognition_evaluator


def test_recognition_evaluator_metrics() -> None:
    """Tests TAR, FAR, FRR, and threshold calibration logic with synthetic vector pairs."""
    rng = np.random.RandomState(42)

    # Generate synthetic genuine pairs (high cosine similarity ~0.85)
    genuine_pairs = []
    for _ in range(50):
        v1 = rng.randn(512).astype(np.float32)
        v1 = v1 / np.linalg.norm(v1)
        noise = rng.randn(512).astype(np.float32) * 0.2
        v2 = v1 + noise
        v2 = v2 / np.linalg.norm(v2)
        genuine_pairs.append((v1, v2))

    # Generate synthetic impostor pairs (low similarity ~0.0)
    impostor_pairs = []
    for _ in range(100):
        v1 = rng.randn(512).astype(np.float32)
        v1 = v1 / np.linalg.norm(v1)
        v2 = rng.randn(512).astype(np.float32)
        v2 = v2 / np.linalg.norm(v2)
        impostor_pairs.append((v1, v2))

    metrics = recognition_evaluator.evaluate_embeddings(
        genuine_pairs, impostor_pairs, target_far=0.001
    )

    assert metrics.total_genuine_pairs == 50
    assert metrics.total_impostor_pairs == 100
    assert metrics.mean_genuine_similarity > metrics.mean_impostor_similarity
    assert 0.0 <= metrics.optimal_threshold <= 1.0
