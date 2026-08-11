import enum
import logging
import threading
import uuid
from collections import deque
from datetime import datetime, timezone

from app.core.config import settings

logger = logging.getLogger("smart_classroom.tracker")


class FrameState(str, enum.Enum):
    UNSEEN = "UNSEEN"
    CANDIDATE = "CANDIDATE"
    CONFIRMED = "CONFIRMED"
    ATTENDANCE_MARKED = "ATTENDANCE_MARKED"
    COOLDOWN = "COOLDOWN"


class StudentTrackerState:

    def __init__(self, window_size: int = settings.WINDOW_SIZE) -> None:
        self.state: FrameState = FrameState.UNSEEN
        self.window_history: deque[bool] = deque(maxlen=window_size)
        self.last_updated: datetime = datetime.now(timezone.utc)


class MultiFrameTracker:
    """Sliding-window multi-frame confirmation state machine for classroom recognition."""

    def __init__(
        self,
        confirmation_matches: int = settings.CONFIRMATION_MATCHES,
        window_size: int = settings.WINDOW_SIZE,
    ) -> None:
        self.confirmation_matches = confirmation_matches
        self.window_size = window_size
        self._trackers: dict[uuid.UUID, StudentTrackerState] = {}
        self._lock = threading.Lock()

    def process_detection(
        self, student_id: uuid.UUID, is_recognized: bool
    ) -> tuple[FrameState, bool]:
        """
        Updates the sliding window history for a student and calculates state transitions.
        Returns: (current_state, should_mark_attendance)
        """
        with self._lock:
            tracker = self._trackers.setdefault(
                student_id, StudentTrackerState(window_size=self.window_size)
            )
            tracker.window_history.append(is_recognized)
            tracker.last_updated = datetime.now(timezone.utc)

            match_count = sum(tracker.window_history)

            # State Machine Transitions
            if tracker.state in (FrameState.ATTENDANCE_MARKED, FrameState.COOLDOWN):
                return tracker.state, False

            if match_count >= self.confirmation_matches:
                tracker.state = FrameState.CONFIRMED
                logger.info(
                    f"Student student_id={student_id} CONFIRMED ({match_count}/{self.window_size} matches)."
                )
                # Mark attendance and move state to ATTENDANCE_MARKED
                tracker.state = FrameState.ATTENDANCE_MARKED
                return FrameState.ATTENDANCE_MARKED, True

            if match_count > 0:
                tracker.state = FrameState.CANDIDATE
                return FrameState.CANDIDATE, False

            tracker.state = FrameState.UNSEEN
            return FrameState.UNSEEN, False

    def reset_session(self) -> None:
        """Resets all student tracking states (e.g. at the start of a new class session)."""
        with self._lock:
            self._trackers.clear()
            logger.info("MultiFrameTracker tracking states reset.")


multi_frame_tracker = MultiFrameTracker()
