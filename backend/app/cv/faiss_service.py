import logging
import threading
import uuid
import numpy as np
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.student import EnrollmentStatus, Student

logger = logging.getLogger("smart_classroom.faiss")

EMBEDDING_DIM = 512


class FaceVectorIndex:
    """
    In-memory FAISS vector index service for 512-D ArcFace student embeddings.
    PostgreSQL remains the authoritative source of truth.
    """

    _instance: "FaceVectorIndex | None" = None

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._vectors: list[np.ndarray] = []
        self._faiss_to_student: dict[int, uuid.UUID] = {}
        self._student_to_faiss: dict[uuid.UUID, int] = {}
        self._initialized = False

    @classmethod
    def get_instance(cls) -> "FaceVectorIndex":
        if cls._instance is None:
            cls._instance = FaceVectorIndex()
            cls._instance.initialize()
        return cls._instance

    def initialize(self) -> None:
        with self._lock:
            if not self._initialized:
                self._vectors = []
                self._faiss_to_student = {}
                self._student_to_faiss = {}
                self._initialized = True
                logger.info("FaceVectorIndex (FAISS) initialized successfully.")

    def size(self) -> int:
        """Returns total number of indexed student vectors."""
        with self._lock:
            return len(self._vectors)

    def clear(self) -> None:
        """Clears all vectors and mappings from the search index."""
        with self._lock:
            self._vectors.clear()
            self._faiss_to_student.clear()
            self._student_to_faiss.clear()
            logger.info("FaceVectorIndex search index cleared.")

    def add_student(self, student_id: uuid.UUID, embedding: np.ndarray | bytes) -> bool:
        """Adds a student's representative 512D vector to the index."""
        vec = self._validate_and_normalize(embedding)
        if vec is None:
            return False

        with self._lock:
            if student_id in self._student_to_faiss:
                return self._update_student_unlocked(student_id, vec)

            faiss_id = len(self._vectors)
            self._vectors.append(vec)
            self._faiss_to_student[faiss_id] = student_id
            self._student_to_faiss[student_id] = faiss_id
            logger.info(f"Indexed student_id={student_id} into FAISS at position {faiss_id}")
            return True

    def update_student(self, student_id: uuid.UUID, embedding: np.ndarray | bytes) -> bool:
        """Updates an existing student's 512D embedding vector in the index."""
        vec = self._validate_and_normalize(embedding)
        if vec is None:
            return False

        with self._lock:
            if student_id not in self._student_to_faiss:
                return self.add_student(student_id, vec)
            return self._update_student_unlocked(student_id, vec)

    def _update_student_unlocked(self, student_id: uuid.UUID, vec: np.ndarray) -> bool:
        faiss_id = self._student_to_faiss[student_id]
        self._vectors[faiss_id] = vec
        logger.info(f"Updated vector for student_id={student_id} at position {faiss_id}")
        return True

    def remove_student(self, student_id: uuid.UUID) -> bool:
        """Removes a student's vector from the active search index."""
        with self._lock:
            if student_id not in self._student_to_faiss:
                return False

            old_faiss_id = self._student_to_faiss.pop(student_id)
            self._faiss_to_student.pop(old_faiss_id, None)

            # Rebuild contiguous vectors and mappings
            new_vectors: list[np.ndarray] = []
            new_faiss_to_student: dict[int, uuid.UUID] = {}
            new_student_to_faiss: dict[uuid.UUID, int] = {}

            idx = 0
            for orig_id, v in enumerate(self._vectors):
                if orig_id in self._faiss_to_student:
                    sid = self._faiss_to_student[orig_id]
                    new_vectors.append(v)
                    new_faiss_to_student[idx] = sid
                    new_student_to_faiss[sid] = idx
                    idx += 1

            self._vectors = new_vectors
            self._faiss_to_student = new_faiss_to_student
            self._student_to_faiss = new_student_to_faiss
            logger.info(f"Removed student_id={student_id} from FAISS index.")
            return True

    def search(
        self, query_embedding: np.ndarray | bytes, top_k: int = 1
    ) -> list[tuple[uuid.UUID, float]]:
        """Performs nearest-neighbor search returning list of (student_id, similarity_score)."""
        query_norm = self._validate_and_normalize(query_embedding)
        if query_norm is None or self.size() == 0:
            return []

        with self._lock:
            try:
                import faiss

                faiss_mat = np.vstack(self._vectors).astype(np.float32)
                index = faiss.IndexFlatIP(EMBEDDING_DIM)
                index.add(faiss_mat)

                q_mat = np.expand_dims(query_norm, axis=0).astype(np.float32)
                distances, indices = index.search(q_mat, min(top_k, len(self._vectors)))

                results: list[tuple[uuid.UUID, float]] = []
                for i in range(indices.shape[1]):
                    idx = int(indices[0][i])
                    if idx >= 0 and idx in self._faiss_to_student:
                        score = float(distances[0][i])
                        sid = self._faiss_to_student[idx]
                        results.append((sid, score))
                return results
            except Exception as err:
                logger.debug(f"FAISS native search fallback to NumPy: {err}")
                vectors_mat = np.vstack(self._vectors)
                similarities = np.dot(vectors_mat, query_norm)
                top_indices = np.argsort(similarities)[::-1][:top_k]

                results = []
                for idx in top_indices:
                    score = float(similarities[idx])
                    sid = self._faiss_to_student.get(int(idx))
                    if sid:
                        results.append((sid, score))
                return results

    async def rebuild(self, db: AsyncSession) -> int:
        """Rebuilds complete FAISS index from active PostgreSQL enrolled student records."""
        query = select(Student).where(
            Student.is_active == True,
            Student.biometric_consent_given == True,
            Student.is_enrolled == True,
            Student.enrollment_status == EnrollmentStatus.ENROLLED,
            Student.representative_vector != None,
        )
        result = await db.execute(query)
        students = result.scalars().all()

        with self._lock:
            self._vectors.clear()
            self._faiss_to_student.clear()
            self._student_to_faiss.clear()

            count = 0
            for student in students:
                if student.representative_vector:
                    vec = self._validate_and_normalize(student.representative_vector)
                    if vec is not None:
                        faiss_id = len(self._vectors)
                        self._vectors.append(vec)
                        self._faiss_to_student[faiss_id] = student.id
                        self._student_to_faiss[student.id] = faiss_id
                        count += 1

            logger.info(f"Rebuilt FaceVectorIndex from DB: {count} student vectors indexed.")
            return count

    def _validate_and_normalize(self, embedding: np.ndarray | bytes) -> np.ndarray | None:
        """Validates dimension, finite numeric values, and applies L2 normalization."""
        if isinstance(embedding, bytes):
            try:
                arr = np.frombuffer(embedding, dtype=np.float32)
            except Exception:
                return None
        elif isinstance(embedding, np.ndarray):
            arr = embedding.astype(np.float32).flatten()
        else:
            return None

        # 1. Dimension validation
        if arr.shape[0] != EMBEDDING_DIM:
            logger.warning(f"Invalid embedding dimension {arr.shape[0]}, expected {EMBEDDING_DIM}")
            return None

        # 2. NaN / Inf numeric validation
        if np.isnan(arr).any() or np.isinf(arr).any():
            logger.warning("Embedding contains NaN or Inf non-finite values.")
            return None

        # 3. L2 Normalization
        norm = np.linalg.norm(arr)
        if norm < 1e-6:
            logger.warning("Zero-norm vector rejected.")
            return None

        return arr / norm

    # Method Aliases defined after method implementations
    def add_student_vector(self, student_id: uuid.UUID, embedding: np.ndarray | bytes) -> bool:
        return self.add_student(student_id, embedding)

    def update_student_vector(self, student_id: uuid.UUID, embedding: np.ndarray | bytes) -> bool:
        return self.update_student(student_id, embedding)

    def remove_student_vector(self, student_id: uuid.UUID) -> bool:
        return self.remove_student(student_id)

    def search_nearest(self, query_embedding: np.ndarray | bytes, top_k: int = 1) -> list[tuple[uuid.UUID, float]]:
        return self.search(query_embedding, top_k)

    async def rebuild_index_from_db(self, db: AsyncSession) -> int:
        return await self.rebuild(db)


face_vector_index = FaceVectorIndex.get_instance()
faiss_service = face_vector_index
FAISSIndexService = FaceVectorIndex
