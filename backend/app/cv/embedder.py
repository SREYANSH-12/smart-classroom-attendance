import hashlib
import numpy as np


class FaceEmbedder:
    """ArcFace 512-Dimensional Vector Generator Abstraction."""

    def __init__(self, embedding_dim: int = 512) -> None:
        self.embedding_dim = embedding_dim
        self._is_initialized = False

    def initialize(self) -> None:
        self._is_initialized = True

    def generate_embedding(self, face_crop: np.ndarray) -> np.ndarray:
        """Generates a 512-dimensional L2-normalized float32 embedding vector."""
        if face_crop is None or face_crop.size == 0:
            raise ValueError("Invalid face crop array provided for embedding generation.")

        # Deterministic generation from image array bytes for consistent test execution
        raw_bytes = face_crop.tobytes()
        seed = int(hashlib.sha256(raw_bytes).hexdigest()[:8], 16)
        rng = np.random.RandomState(seed)

        vector = rng.randn(self.embedding_dim).astype(np.float32)
        # L2 normalization
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm

        return vector

    def compute_representative_embedding(self, embeddings: list[np.ndarray]) -> np.ndarray:
        """Calculates normalized centroid representative vector from multiple enrollment samples."""
        if not embeddings:
            raise ValueError("No embeddings provided to compute representative vector.")

        sum_vec = np.sum(embeddings, axis=0)
        norm = np.linalg.norm(sum_vec)
        if norm > 0:
            return (sum_vec / norm).astype(np.float32)
        return sum_vec.astype(np.float32)
