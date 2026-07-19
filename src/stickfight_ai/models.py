from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Detection:
    color: str
    track_id: int
    confidence: float
    bbox_xyxy: tuple[float, float, float, float]

    def as_dict(self, frame_width: int, frame_height: int) -> dict[str, Any]:
        x1, y1, x2, y2 = self.bbox_xyxy
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        return {
            "color": self.color,
            "track_id": self.track_id,
            "confidence": round(self.confidence, 4),
            "bbox_xyxy": [round(v, 2) for v in self.bbox_xyxy],
            "center_xy": [round(cx, 2), round(cy, 2)],
            "center_norm": [round(cx / frame_width, 6), round(cy / frame_height, 6)],
        }


@dataclass(frozen=True)
class FrameResult:
    timestamp_ms: int
    frame_width: int
    frame_height: int
    processing_latency_ms: float
    detections: tuple[Detection, ...]
    status: str = "ok"

    def as_dict(self) -> dict[str, Any]:
        return {
            "timestamp_ms": self.timestamp_ms,
            "frame_width": self.frame_width,
            "frame_height": self.frame_height,
            "processing_latency_ms": round(self.processing_latency_ms, 2),
            "status": self.status,
            "targets": [d.as_dict(self.frame_width, self.frame_height) for d in self.detections],
        }


def empty_result(status: str = "waiting") -> FrameResult:
    return FrameResult(0, 0, 0, 0.0, (), status)

