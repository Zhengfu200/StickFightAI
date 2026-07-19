from __future__ import annotations

import time
import logging
from dataclasses import dataclass
from typing import Iterator

import dxcam
import numpy as np
from PIL import ImageGrab
import win32gui

LOG = logging.getLogger(__name__)

class WindowNotFound(RuntimeError):
    pass


@dataclass(frozen=True)
class CapturedFrame:
    image: object
    timestamp_ms: int
    screen_region: tuple[int, int, int, int]


def find_window(title_substring: str) -> int:
    matches: list[int] = []
    needle = title_substring.lower()

    def callback(hwnd: int, _: object) -> None:
        if win32gui.IsWindowVisible(hwnd) and needle in win32gui.GetWindowText(hwnd).lower():
            matches.append(hwnd)

    win32gui.EnumWindows(callback, None)
    if not matches:
        raise WindowNotFound(f"No visible window contains title: {title_substring!r}")
    return matches[0]


def client_region(hwnd: int) -> tuple[int, int, int, int]:
    if win32gui.IsIconic(hwnd):
        raise WindowNotFound("Game window is minimized")
    left, top, right, bottom = win32gui.GetClientRect(hwnd)
    x, y = win32gui.ClientToScreen(hwnd, (left, top))
    return x, y, x + right - left, y + bottom - top


class WindowCapture:
    def __init__(self, title: str, output_fps: int = 30, backend: str = "pil") -> None:
        if backend not in {"pil", "dxcam"}:
            raise ValueError("backend must be 'pil' or 'dxcam'")
        self.title, self.output_fps, self.backend = title, output_fps, backend
        self._camera = dxcam.create(output_color="BGR") if backend == "dxcam" else None
        self._hwnd: int | None = None
        self._region: tuple[int, int, int, int] | None = None
        self._started = False

    def _restart(self, region: tuple[int, int, int, int]) -> None:
        if self.backend == "pil":
            self._region = region
            return
        assert self._camera is not None
        if self._started:
            self._camera.stop()
        self._camera.start(region=region, target_fps=self.output_fps, video_mode=True)
        self._region, self._started = region, True
        LOG.info("Capturing game client area %s at %s FPS", region, self.output_fps)

    def frames(self) -> Iterator[CapturedFrame]:
        while True:
            try:
                self._hwnd = self._hwnd if self._hwnd and win32gui.IsWindow(self._hwnd) else find_window(self.title)
                region = client_region(self._hwnd)
                if region != self._region or not self._started:
                    self._restart(region)
                if self.backend == "pil":
                    # ImageGrab is reliable for borderless Windows games. Convert RGB to
                    # OpenCV's BGR convention and throttle to the requested capture FPS.
                    image = np.asarray(ImageGrab.grab(bbox=region, all_screens=True))[:, :, :3][:, :, ::-1].copy()
                    time.sleep(1 / self.output_fps)
                else:
                    assert self._camera is not None
                    image = self._camera.get_latest_frame()
                if image is not None:
                    yield CapturedFrame(image, time.time_ns() // 1_000_000, region)
            except WindowNotFound:
                if self._started:
                    assert self._camera is not None
                    self._camera.stop()
                    self._started, self._region = False, None
                self._hwnd = None
                LOG.warning("Waiting for visible game window containing %r", self.title)
                time.sleep(0.5)
            except Exception as exc:
                self._hwnd = None
                LOG.exception("Capture failed: %s", exc)
                time.sleep(0.2)
