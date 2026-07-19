from __future__ import annotations

from pathlib import Path
import time

import numpy as np
from ultralytics import YOLO

from . import CLASSES
from .models import Detection, FrameResult


class StickmanDetector:
    def __init__(self, weights: str | Path, tracker: str | Path, confidence: float = 0.35, device: int | str = 0) -> None:
        self.model = YOLO(str(weights))
        self.tracker = str(tracker)
        self.confidence = confidence
        self.device = device

    def detect(self, image: np.ndarray, timestamp_ms: int) -> FrameResult:
        started = time.perf_counter()
        result = self.model.track(image, persist=True, tracker=self.tracker, conf=self.confidence, device=self.device, verbose=False)[0]
        detections: list[Detection] = []
        boxes = result.boxes
        if boxes is not None and boxes.id is not None:
            coords = boxes.xyxy.cpu().tolist()
            scores = boxes.conf.cpu().tolist()
            classes = boxes.cls.cpu().tolist()
            ids = boxes.id.int().cpu().tolist()
            for xyxy, score, class_id, track_id in zip(coords, scores, classes, ids):
                index = int(class_id)
                if 0 <= index < len(CLASSES):
                    detections.append(Detection(CLASSES[index], int(track_id), float(score), tuple(map(float, xyxy))))
        height, width = image.shape[:2]
        return FrameResult(timestamp_ms, width, height, (time.perf_counter() - started) * 1000, tuple(detections))

