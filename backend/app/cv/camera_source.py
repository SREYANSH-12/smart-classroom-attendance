import abc
import numpy as np


class CameraSource(abc.ABC):
    """Abstract interface for video stream frame ingestion."""

    @abc.abstractmethod
    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        pass

    @abc.abstractmethod
    def release(self) -> None:
        pass


class ImageSource(CameraSource):
    """CameraSource implementation providing frame streams from static image payloads for testing."""

    def __init__(self, image_bytes: bytes, repeat_count: int = 1) -> None:
        self.image_bytes = image_bytes
        self.repeat_count = repeat_count
        self._current_frame = 0

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        if self._current_frame >= self.repeat_count:
            return False, None

        self._current_frame += 1
        import cv2

        nparr = np.frombuffer(self.image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        return True, img

    def release(self) -> None:
        self._current_frame = self.repeat_count


class VideoSource(CameraSource):
    """CameraSource implementation providing frame streams from video file payloads."""

    def __init__(self, video_file_path: str) -> None:
        self.video_file_path = video_file_path
        self._cap = None

    def read_frame(self) -> tuple[bool, np.ndarray | None]:
        import cv2

        if self._cap is None:
            self._cap = cv2.VideoCapture(self.video_file_path)

        if not self._cap.isOpened():
            return False, None

        ret, frame = self._cap.read()
        return ret, frame

    def release(self) -> None:
        if self._cap is not None:
            self._cap.release()
            self._cap = None
