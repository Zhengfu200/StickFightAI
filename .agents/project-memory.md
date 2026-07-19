# StickFight AI — 项目记忆

## 项目目标

本地实时识别《Stick Fight: The Game》画面中的四色火柴人（红/蓝/绿/黄），通过 HTTP API 输出坐标。不向游戏发送任何操作。

## 当前进度

- 已录制 `map01` 一个 session（`data/raw/map01/gameplay.mp4`）
- 已抽帧 273 张去重图片（`data/frames/map01/`）
- 已用本地 CVAT 完成 map01 的 **blue + yellow** 两类标注（共 491 实例，红/绿尚未标注）
- 已训练 YOLO11n 模型：mAP50=93.3%（blue=92.8%, yellow=93.9%），推理速度 8.6ms
- 模型权重：`runs/detect/runs/train/map01_v1/weights/best.pt`

## 目录结构

```
D:\Project\StickFightAI\
├── .agents/                         ← AI 助手项目记忆
├── .tools/cvat/                     ← CVAT 本地部署目录
│   ├── docker-compose.yml
│   ├── docker-compose.override.yml  ← 添加了本地 share 挂载
│   └── share/                       ← 宿主机共享目录，映射到容器 /home/django/share/
├── config/
│   ├── classes.yaml                 ← 类别定义 (0:red 1:blue 2:green 3:yellow)
│   └── botsort.yaml                 ← BoT-SORT 追踪器参数
├── data/
│   ├── raw/map01/gameplay.mp4       ← 原始录屏
│   ├── frames/map01/ (273 jpg)      ← 抽帧去重后的图片
│   ├── dataset/                     ← YOLO 训练数据集
│   │   ├── images/{train,val,test}
│   │   ├── labels/{train,val,test}
│   │   └── dataset.yaml
│   └── annotated/sessions/          ← build_dataset.py 所需的标注目录（尚未使用）
├── docs/
│   └── annotation.md                ← CVAT 标注规则
├── scripts/
│   ├── record_session.py            ← 录制 gameplay
│   ├── extract_frames.py            ← 抽帧去重
│   ├── build_dataset.py             ← 构建数据集（需 ≥3 个 session）
│   ├── train.py                     ← 训练
│   ├── evaluate.py                  ← 评估
│   ├── export_onnx.py               ← 导出 ONNX
│   └── export_yolo_from_cvat.py     ← 直接从 CVAT API 导标注（单 session 用）
├── src/stickfight_ai/               ← 核心 Python 包
│   ├── capture.py                   ← 窗口捕获（DXcam/PIL 双后端）
│   ├── detector.py                  ← YOLO 检测 + BoT-SORT 追踪
│   ├── api.py                       ← FastAPI (/health, /latest)
│   ├── overlay.py                   ← PySide6 透明绘制框
│   ├── runtime.py                   ← 多线程运行时协调器
│   ├── models.py                    ← Detection / FrameResult 数据模型
│   ├── state.py                     ← 线程安全状态存储
│   └── geometry.py                  ← 坐标转换 + YOLO 标签校验
├── tests/
│   ├── test_geometry.py
│   └── test_models_and_api.py
└── runs/detect/runs/
    ├── yellow_trial/                ← 首次试跑（仅 yellow）
    └── map01_v1/                    ← 第二轮训练（blue + yellow）
```

## CVAT 本地部署

- 启动：`cd .tools/cvat && docker compose up -d`
- 关闭：`cd .tools/cvat && docker compose down`
- 地址：http://localhost:8080
- 账号：admin / admin123
- 新建任务：图片放到 `.tools/cvat/share/` → 创建 Task → Server files 选文件
- `docker-compose.override.yml` 将宿主机 `.tools/cvat/share/` 挂载到所有容器 `/home/django/share/`
- API Token: `088a0071a7878777274290bda3c09dd2b723ca9b`

## 完整流水线

```
1. record_session.py  → data/raw/<session>/gameplay.mp4
2. extract_frames.py  → data/frames/<session>/ (去重 jpg)
3. Copy-Item 图片到 .tools\cvat\share\
4. CVAT 网页创建任务，标注四色
5. export_yolo_from_cvat.py (单 session) 或 build_dataset.py (≥3 session)
6. train.py
7. evaluate.py
8. export_onnx.py
9. python -m stickfight_ai.runtime --weights models/best.onnx
```

## 目标

- 至少 3 个 session，覆盖不同地图/颜色
- 总计至少 4000 个标注实例，四类尽量均衡
- 最终模型 mAP50 目标 >95%

## 关键命令速查

```powershell
# 录制
python scripts/record_session.py --session map02 --minutes 15

# 抽帧
python scripts/extract_frames.py data/raw/map02/gameplay.mp4 --session map02

# 训练
python scripts/train.py --data data/dataset/dataset.yaml --name v1 --epochs 100

# 评估
python scripts/evaluate.py --weights runs/detect/runs/v1/weights/best.pt

# 导出 ONNX
python scripts/export_onnx.py --weights runs/detect/runs/v1/weights/best.pt

# 实时运行
python -m stickfight_ai.runtime --window-title "Stick Fight" --weights models/best.onnx
```

## 注意事项

- 训练前激活 `.venv\Scripts\Activate.ps1`
- `build_dataset.py` 按 session 级别 70/20/10 切分，需要 ≥3 个 session
- `export_yolo_from_cvat.py` 是替代方案，做 image 级别切分，单 session 也能用
- 标注规则：只标存活完整火柴人，不标尸体/武器/特效/UI（详见 `docs/annotation.md`）
- 模型默认用 yolo11n.pt，GPU RTX 3050 4GB 可用，推理约 8-15ms/张
