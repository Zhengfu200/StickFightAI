from __future__ import annotations

from threading import Lock
from .models import FrameResult, empty_result


class LatestResult:
    """Thread-safe single-slot result store used by capture, API and overlay."""
    def __init__(self) -> None:
        self._lock = Lock()
        self._value = empty_result()

    def set(self, value: FrameResult) -> None:
        with self._lock:
            self._value = value

    def get(self) -> FrameResult:
        with self._lock:
            return self._value


class LatestRegion:
    """Thread-safe game client rectangle, in absolute desktop coordinates."""
    def __init__(self) -> None:
        self._lock = Lock()
        self._value: tuple[int, int, int, int] | None = None

    def set(self, value: tuple[int, int, int, int]) -> None:
        with self._lock:
            self._value = value

    def get(self) -> tuple[int, int, int, int] | None:
        with self._lock:
            return self._value
