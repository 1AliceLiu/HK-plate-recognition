# 数据集解压与香港车牌适用性评估交接

1. 目标：解压 `datasets/Car-plate detection.v1i.yolov11.zip` 并删除压缩包；抽样判断车牌是否含四个角点；综合评估该数据集能否用于 YOLO11 训练香港车牌目标检测/四角点模型。验收：解压完整、zip 已删、有抽样证据与明确结论。
2. 已完成：zip 校验并解压到 `datasets/Car-plate detection.v1i.yolov11/`，核对全部条目后删除 zip；新增 `tools/sample_plate_dataset.py`，生成 24 张分层抽样及 6 张空标签抽样；完成标签格式、重复、几何与域差异统计；写入数据集处理记录与评估结论。未训练任何模型。
3. 已验证：zip 内文件均存在（缺失 0）后删除；数据集 7210 图/6301 目标；标签 bbox 52.7%、四点多边形 17.4%、5+点 29.9%、无 keypoint；MD5 唯一图 5972，76 组跨 split 重复；抽样图均为中国大陆蓝牌、多数可见四角但无 pose 标签。证据：`debug_sum/2026-12-22/20261222-161358-car-plate-dataset-review/`（`diagnosis.md`、`sample-raw-001.jpg`、`sample-annotated-001.jpg`、`empty-samples-001.jpg`）。
4. 已排除：该数据集可直接用于 HK 车牌训练/验收（无 HK 样本与测试集）；可直接用于 YOLO11-Pose（无四点 keypoint 标注）；可直接用于 detect 训练（polygon 与 bbox 标签混用、跨 split 重复）。未验证：清洗后作为辅助预训练的实际增益。
5. 关键文件/状态：`datasets/Car-plate detection.v1i.yolov11/`（已解压，无 zip）；`datasets/Car-plate detection.v1i.yolov11/README.md`；`tools/sample_plate_dataset.py`；`debug_sum/2026-12-22/20261222-161358-car-plate-dataset-review/diagnosis.md`。核验时间：2026-12-22 16:16 HKT。
6. 下一步/待决：确认是否仅需 HK 车牌检测还是四角点 Pose；确认后采集/标注 HK 前白后黄车牌并划分独立测试集；如决定复用该数据集作辅助预训练，需先转 bbox、去重并核实 CCPD 上游许可。

## 历史
- 2026-12-22 16:16:03 香港时间，完成解压、删除压缩包、抽样评估与结论建档。
