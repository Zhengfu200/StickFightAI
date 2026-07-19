from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import imagehash
from PIL import Image


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract de-duplicated image frames from one recording.")
    parser.add_argument("video", type=Path)
    parser.add_argument("--session", required=True)
    parser.add_argument("--output", type=Path, default=Path("data/frames"))
    parser.add_argument("--fps", type=float, default=2.0)
    parser.add_argument("--fast-fps", type=float, default=6.0, help="Use when video is a manually trimmed fast-action clip.")
    parser.add_argument("--fast-action", action="store_true")
    parser.add_argument("--hash-distance", type=int, default=5)
    args = parser.parse_args()

    out = args.output / args.session
    out.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(args.video))
    source_fps = cap.get(cv2.CAP_PROP_FPS) or 30
    interval = max(1, round(source_fps / (args.fast_fps if args.fast_action else args.fps)))
    last_hash = None
    index = saved = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        if index % interval == 0:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            fingerprint = imagehash.phash(Image.fromarray(rgb))
            if last_hash is None or fingerprint - last_hash > args.hash_distance:
                cv2.imwrite(str(out / f"{args.session}_{index:07d}.jpg"), frame, [cv2.IMWRITE_JPEG_QUALITY, 95])
                last_hash, saved = fingerprint, saved + 1
        index += 1
    cap.release()
    print(f"Saved {saved} non-duplicate frames in {out}")


if __name__ == "__main__":
    main()

