from __future__ import annotations

import argparse
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", required=True)
    parser.add_argument("--data", default="data/dataset/dataset.yaml")
    parser.add_argument("--device", default=0)
    args = parser.parse_args()
    metrics = YOLO(args.weights).val(data=args.data, split="test", device=args.device, plots=True)
    print({"map50": float(metrics.box.map50), "map50_95": float(metrics.box.map)})


if __name__ == "__main__":
    main()

