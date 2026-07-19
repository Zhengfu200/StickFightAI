"""Export all annotations from CVAT and build a YOLO dataset with proper class mapping."""
import json
import shutil
import random
from pathlib import Path
from urllib.request import Request, urlopen
from collections import Counter

CVAT_URL = "http://localhost:8080"
TOKEN = "088a0071a7878777274290bda3c09dd2b723ca9b"
TASK_ID = 4
JOB_ID = 2

FRAMES_DIR = Path("data/frames/map01")
OUTPUT_DIR = Path("data/dataset")

random.seed(42)

def api_get(path: str) -> dict:
    req = Request(f"{CVAT_URL}{path}", headers={"Authorization": f"Token {TOKEN}"})
    with urlopen(req) as resp:
        return json.loads(resp.read())

print("Fetching labels...")
labels = api_get(f"/api/labels?task_id={TASK_ID}")
# Build mapping: label_id -> (yolo_class_index, class_name)
label_to_yolo = {}
names_dict = {}
for idx, lbl in enumerate(labels["results"]):
    label_to_yolo[lbl["id"]] = idx
    names_dict[idx] = lbl["name"]
print(f"Class mapping: {label_to_yolo}")
print(f"Names: {names_dict}")

print("Fetching annotations...")
ann = api_get(f"/api/jobs/{JOB_ID}/annotations")
shapes = ann["shapes"]
print(f"Total shapes: {len(shapes)}")

img_w, img_h = 1920, 1080

frame_files = sorted(FRAMES_DIR.iterdir())
print(f"Total frame files: {len(frame_files)}")

# Group shapes by frame
frame_shapes: dict[int, list] = {}
for s in shapes:
    frame_shapes.setdefault(s["frame"], []).append(s)

total_instances = sum(len(v) for v in frame_shapes.values())
print(f"Frames with annotations: {len(frame_shapes)}")
print(f"Total instances: {total_instances}")

# Count per class
class_counts = Counter()
for s_list in frame_shapes.values():
    for s in s_list:
        yolo_cls = label_to_yolo.get(s["label_id"])
        if yolo_cls is not None:
            class_counts[yolo_cls] += 1
for yc in sorted(class_counts):
    print(f"  {names_dict[yc]}: {class_counts[yc]} instances")

samples = []
for frame_idx, fpath in enumerate(frame_files):
    s_list = frame_shapes.get(frame_idx, [])
    label_lines = []
    for s in s_list:
        yolo_cls = label_to_yolo.get(s["label_id"])
        if yolo_cls is None:
            continue
        pts = s["points"]
        x1, y1, x2, y2 = pts
        cx = (x1 + x2) / 2 / img_w
        cy = (y1 + y2) / 2 / img_h
        w = (x2 - x1) / img_w
        h = (y2 - y1) / img_h
        label_lines.append(f"{yolo_cls} {cx:.6f} {cy:.6f} {w:.6f} {h:.6f}")
    target_name = fpath.name
    samples.append((str(fpath), target_name, label_lines))

print(f"Samples with annotations: {sum(1 for _, _, lbl in samples if lbl)}")
print(f"Samples without annotations: {sum(1 for _, _, lbl in samples if not lbl)}")

# Shuffle and split: 70/20/10 image-level
random.shuffle(samples)
n = len(samples)
train_end = max(1, round(n * 0.7))
val_end = max(2, round(n * 0.9))
splits = {
    "train": samples[:train_end],
    "val": samples[train_end:val_end],
    "test": samples[val_end:],
}

if OUTPUT_DIR.exists():
    shutil.rmtree(OUTPUT_DIR)

instance_counts = Counter()
for split_name, split_samples in splits.items():
    img_dir = OUTPUT_DIR / "images" / split_name
    lbl_dir = OUTPUT_DIR / "labels" / split_name
    img_dir.mkdir(parents=True, exist_ok=True)
    lbl_dir.mkdir(parents=True, exist_ok=True)

    for src_path, target_name, label_lines in split_samples:
        shutil.copy2(src_path, img_dir / target_name)
        stem = Path(target_name).stem
        (lbl_dir / f"{stem}.txt").write_text("\n".join(label_lines), encoding="utf-8")
        if label_lines:
            instance_counts[split_name] += len(label_lines)

for s, c in instance_counts.items():
    print(f"  {s}: {c} instances")

# Write dataset.yaml (Ultralytics YOLO format)
yaml_lines = [
    f"path: {OUTPUT_DIR.resolve()}",
    "train: images/train",
    "val: images/val",
    "test: images/test",
    "names:",
]
for idx in sorted(names_dict):
    yaml_lines.append(f"  {idx}: {names_dict[idx]}")
(OUTPUT_DIR / "dataset.yaml").write_text("\n".join(yaml_lines) + "\n", encoding="utf-8")

print(f"\nDone! Dataset at {OUTPUT_DIR}")
print(f"Train: {len(splits['train'])} images")
print(f"Val:   {len(splits['val'])} images")
print(f"Test:  {len(splits['test'])} images")
print(f"Total instances: {total_instances}")
