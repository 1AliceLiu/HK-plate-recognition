# HK 车牌数据集抽样与适用性评估交接

1. 目标：从 `datasets/hk-license-plate.v11i.yolov11/train/images` 抽样，判断车牌是否含四个角点；评估该数据集能否用于 YOLO11 检测香港车牌。验收：脚本抽样、视觉证据与明确结论。
2. 已完成：扩展 `tools/sample_plate_dataset.py` 支持 `--split`/`--by-class`，抽取 train 分层 25 张及 20 个放大车牌框；统计格式、类别、尺寸、去重/增强情况；写入评估报告；未训练模型。
3. 已验证：9883 图/17099 bbox/4 类/457 空标签；全部 5 列合法 bbox，无 keypoint；中位框 29×12 等，86.9% 面积<32×32；train 约 3 倍增广（2725 源/8625 图），73 源跨 split、3 组跨 split MD5 重复；放大样本近景牌可见四角但无角点标注，小框像素化无法可靠判角。证据：`debug_sum/2026-12-22/20261222-164138-hk-dataset-eval/diagnosis.md`、`train-samples-{raw,annotated}-001.jpg`、`plate-crops-{raw,annotated}-001.jpg`。
4. 已排除：直接用于 YOLO11-Pose（无 keypoint 且多数牌过小）；直接按现划分训练/评测而不去重（同源增强与跨 split 重复）。待验证：清洗后检测训练的实际指标与小牌召回。
5. 关键文件：`datasets/hk-license-plate.v11i.yolov11/`；`tools/sample_plate_dataset.py`；评估证据目录 `debug_sum/2026-12-22/20261222-164138-hk-dataset-eval/`。核验时间：2026-12-22 16:43 HKT。
6. 下一步/待决：确认是否仅保留 class0/1、是否重划分去重；如需 Pose 需另采近景四角点数据。

## 历史
- 2026-12-22 16:43:15 香港时间，完成抽样评估与建档。
