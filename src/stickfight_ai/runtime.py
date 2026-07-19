from __future__ import annotations

import argparse
import threading
import time

import uvicorn
from PySide6.QtWidgets import QApplication

from .api import create_api
from .capture import WindowCapture
from .detector import StickmanDetector
from .models import empty_result
from .overlay import Overlay
from .state import LatestRegion, LatestResult


def main() -> None:
    parser = argparse.ArgumentParser(description="Run local Stick Fight detection.")
    parser.add_argument("--window-title", default="Stick Fight")
    parser.add_argument("--weights", default="models/best.onnx")
    parser.add_argument("--tracker", default="config/botsort.yaml")
    parser.add_argument("--confidence", type=float, default=0.35)
    parser.add_argument("--device", default=0)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-overlay", action="store_true")
    args = parser.parse_args()

    latest = LatestResult()
    latest_region = LatestRegion()
    api = create_api(latest)
    threading.Thread(target=lambda: uvicorn.run(api, host="127.0.0.1", port=args.port, log_level="warning"), daemon=True).start()

    overlay_app = QApplication([]) if not args.no_overlay else None
    overlay = Overlay(latest, latest_region) if overlay_app else None

    def worker() -> None:
        try:
            detector = StickmanDetector(args.weights, args.tracker, args.confidence, args.device)
        except Exception:
            latest.set(empty_result("model_load_failed"))
            return
        for frame in WindowCapture(args.window_title).frames():
            try:
                latest.set(detector.detect(frame.image, frame.timestamp_ms))
                latest_region.set(frame.screen_region)
            except Exception:
                latest.set(empty_result("inference_failed"))
                time.sleep(0.1)

    threading.Thread(target=worker, daemon=True).start()
    if overlay_app:
        overlay_app.exec()
    else:
        while True:
            time.sleep(1)


if __name__ == "__main__":
    main()
