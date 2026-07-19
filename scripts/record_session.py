from __future__ import annotations

import argparse
import json
import logging
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2

from stickfight_ai.capture import WindowCapture


def main() -> None:
    parser = argparse.ArgumentParser(description="Record only the Stick Fight client area.")
    parser.add_argument("--window-title", default="Stick Fight")
    parser.add_argument("--session", required=True, help="Unique session ID, e.g. 20260715_a")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--minutes", type=float, default=45)
    parser.add_argument("--output", default="data/raw")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

    directory = Path(args.output) / args.session
    directory.mkdir(parents=True, exist_ok=False)
    video_path, meta_path = directory / "gameplay.mp4", directory / "metadata.json"
    writer = None
    started, next_frame = time.monotonic(), time.monotonic()
    captured = 0
    try:
        for frame in WindowCapture(args.window_title).frames():
            if time.monotonic() - started >= args.minutes * 60:
                break
            if time.monotonic() < next_frame:
                continue
            next_frame += 1 / args.fps
            image = frame.image
            if writer is None:
                height, width = image.shape[:2]
                writer = cv2.VideoWriter(str(video_path), cv2.VideoWriter_fourcc(*"mp4v"), args.fps, (width, height))
                if not writer.isOpened():
                    raise RuntimeError(f"Could not open video writer: {video_path}")
                print(f"Recording {width}x{height} at {args.fps} FPS. Press Ctrl+C to stop early.")
            writer.write(image)
            captured += 1
    finally:
        if writer is not None:
            writer.release()
    meta_path.write_text(json.dumps({
        "session_id": args.session, "created_at": datetime.now(timezone.utc).isoformat(),
        "window_title": args.window_title, "fps": args.fps, "requested_minutes": args.minutes,
        "captured_frames": captured, "video": video_path.name,
        "annotation_policy": "Mark alive complete players only; ignore corpses, fragments, weapons, effects, blood and UI."
    }, indent=2), encoding="utf-8")
    print(f"Saved {captured} frames to {video_path}")


if __name__ == "__main__":
    main()
