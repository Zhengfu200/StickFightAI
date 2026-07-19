from __future__ import annotations

import argparse
from pathlib import Path
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True)
    parser.add_argument("--output-dir", default="models")
    args = parser.parse_args()
    exported = Path(YOLO(args.weights).export(format="onnx", dynamic=True, simplify=True))
    destination = Path(args.output_dir) / "best.onnx"
    destination.parent.mkdir(parents=True, exist_ok=True)
    exported.replace(destination)
    print(destination)


if __name__ == "__main__":
    main()

