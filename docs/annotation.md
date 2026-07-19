# CVAT 标注规则

在本地 CVAT 创建 Object Detection 任务，标签依次为 red、blue、green、yellow。将每个录制会话的抽帧图像作为独立任务或独立子集导入。

- 只标注存活、可操作的角色。
- 矩形框应覆盖可见角色的整体外轮廓；不要把武器或弹道纳入框中。
- 遮挡时，角色主体仍可明确辨认才标注；不能辨认就不标。
- 尸体、断肢、血液、爆炸、武器、地图机关、UI 与观战提示都是背景。
- 导出时选择 Ultralytics YOLO。把每个会话整理为 data/annotated/sessions/<session>/images/ 和同名的 labels/，再运行 scripts/build_dataset.py。

抽查每个 split 的至少 50 张图，特别检查：角色很小、同色背景、重叠、持枪、爆炸和地图边缘。

