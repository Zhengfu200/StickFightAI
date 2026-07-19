from __future__ import annotations

from PySide6.QtCore import Qt, QTimer, QRect
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget

from .state import LatestRegion, LatestResult

COLORS = {"red": "#ff4d4d", "blue": "#49a6ff", "green": "#8bd450", "yellow": "#ffd43b"}


class Overlay(QWidget):
    def __init__(self, latest: LatestResult, region: LatestRegion) -> None:
        super().__init__()
        self.latest = latest
        self.region = region
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.Tool | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground)
        timer = QTimer(self)
        timer.timeout.connect(self.refresh)
        timer.start(33)

    def refresh(self) -> None:
        region = self.region.get()
        if region is not None:
            self.set_region(region)
        self.update()

    def set_region(self, region: tuple[int, int, int, int]) -> None:
        x1, y1, x2, y2 = region
        self.setGeometry(x1, y1, x2 - x1, y2 - y1)
        if not self.isVisible():
            self.show()

    def paintEvent(self, event: object) -> None:
        painter = QPainter(self)
        for detection in self.latest.get().detections:
            x1, y1, x2, y2 = detection.bbox_xyxy
            painter.setPen(QPen(QColor(COLORS.get(detection.color, "white")), 2))
            painter.drawRect(QRect(round(x1), round(y1), round(x2 - x1), round(y2 - y1)))
            painter.drawText(round(x1), max(14, round(y1) - 4), f"{detection.color} #{detection.track_id} {detection.confidence:.2f}")
        painter.end()
