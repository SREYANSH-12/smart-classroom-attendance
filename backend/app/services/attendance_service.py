import uuid
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BaseAppException, ResourceNotFoundException
from app.cv.engine import face_engine
from app.cv.liveness import LivenessStatus, liveness_provider
from app.cv.multi_frame_tracker import multi_frame_tracker
from app.cv.recognition_engine import recognition_engine
from app.models.attendance import AttendanceStatus, VerificationMethod
from app.models.student import EnrollmentStatus
from app.repositories.attendance_repository import attendance_repository
from app.repositories.audit_repository import audit_repository
from app.repositories.session_repository import session_repository
from app.repositories.student_repository import student_repository
from app.schemas.attendance import AttendanceResponse, ProcessFrameResponse


class AttendanceService:
    async def process_frame(
        self,
        db: AsyncSession,
        session_id: uuid.UUID,
        image_bytes: bytes,
        camera_id: uuid.UUID | None = None,
    ) -> ProcessFrameResponse:
        # 1. Validate active session
        session = await session_repository.get_active_session(db, session_id)
        if not session:
            raise BaseAppException("Class session is not active or scheduled.", status_code=400)

        # 2. Process frame image via FaceEngine
        image = face_engine._decode_image_bytes(image_bytes)
        if image is None or image.size == 0:
            return ProcessFrameResponse(success=False, message="Invalid frame image payload.")

        faces = face_engine.detector.detect_faces(image)
        if len(faces) == 0:
            return ProcessFrameResponse(success=False, message="No face detected in frame.")

        detected_face = faces[0]
        x, y, w, h = detected_face.bbox
        face_crop = image[y : y + h, x : x + w]
        if face_crop.size == 0:
            face_crop = image

        # Generate 512D ArcFace embedding
        embedding = face_engine.embedder.generate_embedding(face_crop)

        # 3. Perform vector search in FAISS
        match = recognition_engine.recognize(embedding)
        if not match.is_recognized or match.student_id is None:
            return ProcessFrameResponse(
                success=False,
                confidence=match.confidence,
                message=match.message,
            )

        student_id = match.student_id

        # 4. Validate Student status, consent, and enrollment
        student = await student_repository.get_by_id(db, student_id)
        if not student or not student.is_active:
            return ProcessFrameResponse(
                success=False,
                student_id=student_id,
                confidence=match.confidence,
                message="Matched student is inactive.",
            )

        if not student.biometric_consent_given or student.consent_revocation_timestamp is not None:
            return ProcessFrameResponse(
                success=False,
                student_id=student_id,
                confidence=match.confidence,
                message="Student biometric consent is missing or revoked.",
            )

        if not student.is_enrolled or student.enrollment_status != EnrollmentStatus.ENROLLED:
            return ProcessFrameResponse(
                success=False,
                student_id=student_id,
                confidence=match.confidence,
                message="Student face enrollment is incomplete or revoked.",
            )

        # 5. Evaluate Liveness
        liveness = liveness_provider.evaluate_liveness(face_crop, detected_face)
        if liveness.status != LivenessStatus.LIVE:
            return ProcessFrameResponse(
                success=False,
                student_id=student_id,
                confidence=match.confidence,
                liveness_status=liveness.status.value,
                message=f"Liveness verification failed: {liveness.message}",
            )

        # 6. Multi-frame sliding window state transition
        tracker_state, should_mark = multi_frame_tracker.process_detection(
            student_id, is_recognized=True
        )

        if not should_mark:
            return ProcessFrameResponse(
                success=True,
                student_id=student_id,
                attendance_marked=False,
                confidence=match.confidence,
                liveness_status=liveness.status.value,
                tracker_state=tracker_state.value,
                message=f"Candidate detection confirmed. Multi-frame state: {tracker_state.value}.",
            )

        # 7. Check duplicate attendance
        existing = await attendance_repository.get_by_student_and_session(db, student_id, session_id)
        if existing:
            return ProcessFrameResponse(
                success=True,
                student_id=student_id,
                attendance_marked=False,
                confidence=match.confidence,
                liveness_status=liveness.status.value,
                tracker_state=tracker_state.value,
                message="Attendance already recorded for this session.",
            )

        # Create attendance record
        attendance = await attendance_repository.create_attendance(
            db=db,
            student_id=student_id,
            session_id=session_id,
            subject_id=session.subject_id,
            classroom_id=session.classroom_id,
            confidence_score=match.confidence,
            camera_id=camera_id,
            verification_method=VerificationMethod.FACE_RECOGNITION,
            status=AttendanceStatus.PRESENT,
        )

        # Log audit event
        await audit_repository.log_event(
            db,
            action="MARK_ATTENDANCE",
            resource_type="Attendance",
            resource_id=str(attendance.id),
            details={
                "student_id": str(student_id),
                "session_id": str(session_id),
                "confidence": match.confidence,
            },
        )

        return ProcessFrameResponse(
            success=True,
            student_id=student_id,
            attendance_marked=True,
            confidence=match.confidence,
            liveness_status=liveness.status.value,
            tracker_state=tracker_state.value,
            message="Attendance marked successfully.",
        )

    async def list_session_attendance(
        self, db: AsyncSession, session_id: uuid.UUID
    ) -> list[AttendanceResponse]:
        records = await attendance_repository.list_session_attendance(db, session_id)
        return [AttendanceResponse.model_validate(r) for r in records]


attendance_service = AttendanceService()
