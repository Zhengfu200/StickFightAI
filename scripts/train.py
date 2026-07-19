from __future__ import annotations

import argparse
from ultralytics import YOLO


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="data/dataset/dataset.yaml")
    parser.add_argument("--model", default="yolo11n.pt")
    parser.add_argument("--epochs", type=int, default=100)
    parser.add_argument("--imgsz", type=int, default=640)
    parser.add_argument("--project", default="runs/train")
    parser.add_argument("--name", default="stickfight")
    parser.add_argument("--device", default=0)
    args = parser.parse_args()
    YOLO(args.model).train(data=args.data, epochs=args.epochs, imgsz=args.imgsz, batch=-1, device=args.device,
                           patience=20, seed=42, deterministic=True, project=args.project, name=args.name,
                           plots=True, close_mosaic=10)


if __name__ == "__main__":
    main()

