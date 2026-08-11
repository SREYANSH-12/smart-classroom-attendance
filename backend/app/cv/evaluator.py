import numpy as np
from pydantic import BaseModel


class EvaluationMetrics(BaseModel):
    total_genuine_pairs: int
    total_impostor_pairs: int
    mean_genuine_similarity: float
    mean_impostor_similarity: float
    optimal_threshold: float
    far_at_optimal: float
    frr_at_optimal: float
    eer: float


class RecognitionEvaluator:
    """Evaluates ArcFace similarity score distributions and calibrates recognition thresholds."""

    @staticmethod
    def evaluate_embeddings(
        genuine_pairs: list[tuple[np.ndarray, np.ndarray]],
        impostor_pairs: list[tuple[np.ndarray, np.ndarray]],
        target_far: float = 0.001,
    ) -> EvaluationMetrics:
        gen_scores = []
        for v1, v2 in genuine_pairs:
            sim = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-10))
            gen_scores.append(sim)

        imp_scores = []
        for v1, v2 in impostor_pairs:
            sim = float(np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2) + 1e-10))
            imp_scores.append(sim)

        gen_scores_arr = np.array(gen_scores) if gen_scores else np.array([1.0])
        imp_scores_arr = np.array(imp_scores) if imp_scores else np.array([0.0])

        # Grid search threshold from 0.0 to 1.0
        thresholds = np.linspace(0.0, 1.0, 1001)
        best_threshold = 0.65
        min_far_diff = float("inf")
        eer = 0.0

        for th in thresholds:
            far = float(np.mean(imp_scores_arr >= th))
            frr = float(np.mean(gen_scores_arr < th))

            if abs(far - target_far) < min_far_diff:
                min_far_diff = abs(far - target_far)
                best_threshold = float(th)

            if abs(far - frr) < 0.01:
                eer = float((far + frr) / 2.0)

        far_opt = float(np.mean(imp_scores_arr >= best_threshold))
        frr_opt = float(np.mean(gen_scores_arr < best_threshold))

        return EvaluationMetrics(
            total_genuine_pairs=len(gen_scores),
            total_impostor_pairs=len(imp_scores),
            mean_genuine_similarity=float(np.mean(gen_scores_arr)),
            mean_impostor_similarity=float(np.mean(imp_scores_arr)),
            optimal_threshold=best_threshold,
            far_at_optimal=far_opt,
            frr_at_optimal=frr_opt,
            eer=eer,
        )


recognition_evaluator = RecognitionEvaluator()
