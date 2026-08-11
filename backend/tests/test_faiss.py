import uuid
import numpy as np
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.cv.faiss_service import FaceVectorIndex
from app.models.student import EnrollmentStatus, Student


def generate_dummy_vector(seed: int = 42) -> np.ndarray:
    """Generates a deterministic 512D unit-length float32 vector."""
    rng = np.random.RandomState(seed)
    vec = rng.randn(512).astype(np.float32)
    return vec / np.linalg.norm(vec)


@pytest.fixture
def clean_faiss_index():
    index = FaceVectorIndex()
    index.initialize()
    index.clear()
    return index


def test_1_empty_index(clean_faiss_index: FaceVectorIndex):
    assert clean_faiss_index.size() == 0
    query = generate_dummy_vector(1)
    results = clean_faiss_index.search(query)
    assert len(results) == 0


def test_2_add_one_student(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    vec = generate_dummy_vector(2)
    added = clean_faiss_index.add_student(student_id, vec)
    assert added is True
    assert clean_faiss_index.size() == 1


def test_3_search_matching_embedding(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    vec = generate_dummy_vector(3)
    clean_faiss_index.add_student(student_id, vec)

    results = clean_faiss_index.search(vec, top_k=1)
    assert len(results) == 1
    matched_id, score = results[0]
    assert matched_id == student_id
    assert pytest.approx(score, abs=1e-3) == 1.0


def test_4_search_unknown_embedding(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    vec_enrolled = generate_dummy_vector(10)
    clean_faiss_index.add_student(student_id, vec_enrolled)

    vec_unknown = generate_dummy_vector(99)
    results = clean_faiss_index.search(vec_unknown, top_k=1)
    assert len(results) == 1
    matched_id, score = results[0]
    assert matched_id == student_id
    # Score between orthogonal random vectors should be low (< 0.5)
    assert score < 0.5


def test_5_top_k_search(clean_faiss_index: FaceVectorIndex):
    students = [uuid.uuid4() for _ in range(5)]
    for i, sid in enumerate(students):
        clean_faiss_index.add_student(sid, generate_dummy_vector(i + 100))

    assert clean_faiss_index.size() == 5
    query = generate_dummy_vector(102)  # Should match students[2]
    results = clean_faiss_index.search(query, top_k=3)
    assert len(results) == 3
    assert results[0][0] == students[2]


def test_6_add_multiple_students(clean_faiss_index: FaceVectorIndex):
    s1, s2, s3 = uuid.uuid4(), uuid.uuid4(), uuid.uuid4()
    clean_faiss_index.add_student(s1, generate_dummy_vector(1))
    clean_faiss_index.add_student(s2, generate_dummy_vector(2))
    clean_faiss_index.add_student(s3, generate_dummy_vector(3))

    assert clean_faiss_index.size() == 3


def test_7_update_student_embedding(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    v1 = generate_dummy_vector(1)
    v2 = generate_dummy_vector(2)

    clean_faiss_index.add_student(student_id, v1)
    assert clean_faiss_index.size() == 1

    clean_faiss_index.update_student(student_id, v2)
    assert clean_faiss_index.size() == 1

    # Search with v2 should yield ~1.0 score
    res = clean_faiss_index.search(v2, top_k=1)
    assert res[0][0] == student_id
    assert pytest.approx(res[0][1], abs=1e-3) == 1.0


def test_8_remove_student(clean_faiss_index: FaceVectorIndex):
    s1, s2 = uuid.uuid4(), uuid.uuid4()
    v1, v2 = generate_dummy_vector(1), generate_dummy_vector(2)
    clean_faiss_index.add_student(s1, v1)
    clean_faiss_index.add_student(s2, v2)

    removed = clean_faiss_index.remove_student(s1)
    assert removed is True
    assert clean_faiss_index.size() == 1

    # Searching v1 should now match s2 with lower score
    res = clean_faiss_index.search(v1, top_k=1)
    assert res[0][0] == s2


def test_10_invalid_embedding_dimension(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    bad_dim_vec = np.random.randn(128).astype(np.float32)

    added = clean_faiss_index.add_student(student_id, bad_dim_vec)
    assert added is False
    assert clean_faiss_index.size() == 0


def test_11_nan_inf_embedding_rejection(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()

    nan_vec = generate_dummy_vector(1)
    nan_vec[0] = np.nan
    added_nan = clean_faiss_index.add_student(student_id, nan_vec)
    assert added_nan is False

    inf_vec = generate_dummy_vector(2)
    inf_vec[5] = np.inf
    added_inf = clean_faiss_index.add_student(student_id, inf_vec)
    assert added_inf is False

    assert clean_faiss_index.size() == 0


def test_12_duplicate_student_handling(clean_faiss_index: FaceVectorIndex):
    student_id = uuid.uuid4()
    v1 = generate_dummy_vector(1)

    clean_faiss_index.add_student(student_id, v1)
    clean_faiss_index.add_student(student_id, v1)

    assert clean_faiss_index.size() == 1


def test_13_index_size(clean_faiss_index: FaceVectorIndex):
    assert clean_faiss_index.size() == 0
    for i in range(10):
        clean_faiss_index.add_student(uuid.uuid4(), generate_dummy_vector(i))
    assert clean_faiss_index.size() == 10


def test_14_mapping_consistency(clean_faiss_index: FaceVectorIndex):
    students = [uuid.uuid4() for _ in range(3)]
    for i, sid in enumerate(students):
        clean_faiss_index.add_student(sid, generate_dummy_vector(i + 50))

    clean_faiss_index.remove_student(students[1])
    assert clean_faiss_index.size() == 2

    # Check remaining s0 and s2 match correctly
    res0 = clean_faiss_index.search(generate_dummy_vector(50))
    assert res0[0][0] == students[0]

    res2 = clean_faiss_index.search(generate_dummy_vector(52))
    assert res2[0][0] == students[2]


@pytest.mark.asyncio
async def test_9_and_15_rebuild_index_and_search_after_removal(
    clean_faiss_index: FaceVectorIndex, db_session: AsyncSession
):
    """9. Rebuild index from DB & 15. Search after biometric removal."""
    # Create enrolled student in DB
    vec = generate_dummy_vector(77)
    student = Student(
        student_roll_number="FAISS-999",
        first_name="Vector",
        last_name="Test",
        email="vector@student.edu",
        department="CS",
        batch_year="2024-2028",
        biometric_consent_given=True,
        is_enrolled=True,
        enrollment_status=EnrollmentStatus.ENROLLED,
        representative_vector=vec.tobytes(),
    )
    db_session.add(student)
    await db_session.commit()

    # 9. Rebuild from DB
    count = await clean_faiss_index.rebuild(db_session)
    assert count >= 1
    assert clean_faiss_index.size() >= 1

    # Search should find student
    results = clean_faiss_index.search(vec)
    assert results[0][0] == student.id

    # 15. Remove student from index (simulating consent revocation/biometric deletion)
    clean_faiss_index.remove_student(student.id)
    search_after_del = clean_faiss_index.search(vec)
    if search_after_del:
        assert search_after_del[0][0] != student.id
