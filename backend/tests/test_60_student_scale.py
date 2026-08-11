import time
import uuid
import numpy as np
import pytest
from app.cv.faiss_service import faiss_service
from app.cv.recognition_engine import recognition_engine
from app.cv.multi_frame_tracker import multi_frame_tracker


@pytest.mark.asyncio
async def test_60_student_classroom_scale_and_performance() -> None:
    """Evaluates FAISS index performance and search latency for a 60-student classroom scenario."""
    faiss_service.initialize()
    faiss_service.clear()
    multi_frame_tracker.reset_session()

    num_students = 60
    student_ids = [uuid.uuid4() for _ in range(num_students)]

    # Generate 60 distinct L2-normalized 512-D ArcFace vectors
    rng = np.random.RandomState(42)
    vectors = []
    for s_id in student_ids:
        vec = rng.randn(512).astype(np.float32)
        vec = vec / np.linalg.norm(vec)
        vectors.append(vec)
        faiss_service.add_student_vector(s_id, vec)

    # 1. Verify Index Capacity
    assert faiss_service.size() == 60

    # 2. Measure Search Latency across 60 queries
    start_time = time.perf_counter()
    matches = []
    for vec in vectors:
        match = recognition_engine.recognize(vec)
        matches.append(match)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    avg_search_latency_ms = elapsed_ms / num_students
    assert avg_search_latency_ms < 5.0, f"FAISS search latency too high: {avg_search_latency_ms:.2f}ms"

    # 3. Verify Match Correctness
    rec_count = sum(1 for m in matches if m.is_recognized)
    assert rec_count == 60

    # 4. Impostor Search (Unknown Face)
    unknown_vec = rng.randn(512).astype(np.float32)
    unknown_vec = unknown_vec / np.linalg.norm(unknown_vec)
    unknown_match = recognition_engine.recognize(unknown_vec)
    assert unknown_match.is_recognized is False or unknown_match.confidence < 0.65

    # 5. Multi-Frame Tracker Throughput for 60 Students
    for s_id in student_ids:
        for _ in range(5):
            state, should_mark = multi_frame_tracker.process_detection(s_id, is_recognized=True)
        assert state.value == "ATTENDANCE_MARKED"
