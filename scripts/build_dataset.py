from __future__ import annotations

import argparse
import json
import random
import shutil
from collections import Counter
from pathlib import Path

import yaml

from stickfight_ai.geometry import valid_yolo_label

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}


def read_labels(path: Path) -> list[list[float]]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            values = [float(v) for v in line.split()]
            if not valid_yolo_label(values):
                raise ValueError(f"Invalid YOLO label in {path}: {line}")
            rows.append(values)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate session-labelled YOLO images then split by session.")
    parser.add_argument("--source", type=Path, default=Path("data/annotated/sessions"))
    parser.add_argument("--output", type=Path, default=Path("data/dataset"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    sessions = [p for p in args.source.iterdir() if p.is_dir()]
    if len(sessions) < 3:
        raise SystemExit("Need at least three recording sessions for session-level train/val/test split.")
    random.Random(args.seed).shuffle(sessions)
    total = len(sessions)
    train_end, val_end = max(1, round(total * .7)), max(2, round(total * .9))
    groups = {"train": sessions[:train_end], "val": sessions[train_end:val_end], "test": sessions[val_end:]}
    if not groups["test"]:
        groups["test"] = [groups["val"].pop()]
    if args.output.exists():
        shutil.rmtree(args.output)
    counts, image_counts = Counter(), Counter()
    missing_or_empty: list[str] = []
    box_widths: list[float] = []
    box_heights: list[float] = []
    for split, split_sessions in groups.items():
        for folder in ("images", "labels"):
            (args.output / folder / split).mkdir(parents=True, exist_ok=True)
        for session in split_sessions:
            images = session / "images"
            labels = session / "labels"
            for image in images.iterdir():
                if image.suffix.lower() not in IMAGE_EXTENSIONS:
                    continue
                label = labels / f"{image.stem}.txt"
                rows = read_labels(label)
                if not rows:
                    missing_or_empty.append(str(image.relative_to(args.source)))
                    continue
                shutil.copy2(image, args.output / "images" / split / image.name)
                shutil.copy2(label, args.output / "labels" / split / label.name)
                image_counts[split] += 1
                counts.update(int(row[0]) for row in rows)
                box_widths.extend(row[3] for row in rows)
                box_heights.extend(row[4] for row in rows)
    (args.output / "dataset.yaml").write_text(yaml.safe_dump({
        "path": str(args.output.resolve()), "train": "images/train", "val": "images/val", "test": "images/test",
        "names": {0: "red", 1: "blue", 2: "green", 3: "yellow"}
    }, sort_keys=False), encoding="utf-8")
    report = {"sessions": {k: [s.name for s in v] for k, v in groups.items()}, "images": dict(image_counts),
              "instances_by_class": {name: counts[index] for index, name in enumerate(("red", "blue", "green", "yellow"))},
              "missing_or_empty_label_images": missing_or_empty,
              "box_size_normalized": {
                  "count": len(box_widths),
                  "mean_width": round(sum(box_widths) / len(box_widths), 5) if box_widths else 0,
                  "mean_height": round(sum(box_heights) / len(box_heights), 5) if box_heights else 0,
                  "min_width": min(box_widths, default=0),
                  "max_width": max(box_widths, default=0),
                  "min_height": min(box_heights, default=0),
                  "max_height": max(box_heights, default=0),
              },
              "total_instances": sum(counts.values())}
    (args.output / "report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    if report["total_instances"] < 4000:
        print("WARNING: First model target is at least 4,000 labelled player instances.")


if __name__ == "__main__":
    main()
