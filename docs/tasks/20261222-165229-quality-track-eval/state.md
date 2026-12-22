# 数据集图片质量与追踪适用性评估交接

1. 目标：使用 vision-tools 评估 `hk-license-plate.v11i.yolov11` 图片质量，并给出是否适合车牌目标追踪的结论。验收：审计结果、量化证据、明确结论与建议。
2. 已完成：运行 vision-tools `dataset_audit.py` 审计 train/valid/test（均 exit 0，无 read/label/duplicate 异常，仅空标签 409/34/14）；新增 `tools/image_quality_audit.py`（Pillow 只读）统计全部 9883 图与 17095 框的亮度/清晰度代理/车牌尺寸；人工复核低清晰度样例；分析文件名/时间戳/序列连续性；写入评估报告。未修改数据、未训练模型。
3. 已验证：73.2% 车牌高<16px、87.7% 高<24px、79.2% 宽<40px、2.9% 贴边；全帧清晰度 hf<8 占 18.7%（train 19.9%）；仅 5 个 Video* 序列 175 图且帧号稀疏/跨 split，uuid 时间戳非连续，无 track ID；train 3x 独立增强破坏时序。证据：`debug_sum/2026-12-22/20261222-165229-quality-track-eval/diagnosis.md`、`quality-001.json`、`low-hf-examples-001.jpg`。
4. 已排除：直接用于追踪训练/评测（无连续帧/track ID，图片小且模糊）；仅检测可用作辅助数据。局限：系统 python 无 numpy/cv2/torch，未做 numpy/OpenCV 级模糊分类或模型推理；清晰度用 PIL 高频残差代理 + 抽样目检，阈值非严格标准。
5. 关键文件：`debug_sum/2026-12-22/20261222-165229-quality-track-eval/`；`tools/image_quality_audit.py`；`datasets/hk-license-plate.v11i.yolov11/README.md`。核验时间：2026-12-22 16:53 HKT。
6. 下一步/待决：若做追踪需采集 1080p+ 连续视频并标注轨迹；若继续检测训练先按源去重重划分并筛选大框子集评估。

## 历史
- 2026-12-22 16:53:21 香港时间，完成质量与追踪适用性评估建档。
