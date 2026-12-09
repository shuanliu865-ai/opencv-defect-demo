# 工业表面缺陷检测 Demo（OpenCV 传统图像处理）

用 Python + OpenCV 实现一条完整的缺陷检测流水线：**读取 → 灰度 → 高斯滤波 → Otsu 阈值 → 形态学 → 轮廓提取 → 面积过滤 → 框选与统计**。
不依赖深度学习模型，几秒钟跑通，适合作为机器视觉 / 算法测试岗位的入门项目。

## 效果

![检测结果](05_result.png)

左图为原图 `samples/plate_01.png`，右图是检测结果；红框为判定出的缺陷，编号与面积见 `defects.csv`。


检测到 3 处暗缺陷（划痕、暗斑、细划痕），输出位置、宽高、面积，并生成 `defects.csv` 明细。

## 运行（推荐：双击 `运行.bat`）

Windows 下直接双击 `运行.bat`。脚本会自动完成：创建 `.venv` 虚拟环境 → 安装依赖 → 生成示例图 → 跑检测。
第一次需要联网约 1 分钟，之后秒开。

手动方式：

```bash
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe make_sample.py
.venv\Scripts\python.exe detect.py
```

> 常见报错 `ModuleNotFoundError: No module named 'cv2'`：说明用的是系统 Python 而不是 `.venv` 里的 Python，改用 `运行.bat` 或 `.venv\Scripts\python.exe detect.py` 即可。

## 用自己的图片

```bash
.venv\Scripts\python.exe detect.py --image samples\my_part.jpg --min-area 40
```

输出目录 `output/`：

- `01_gray.png` 灰度图
- `02_blur.png` 滤波后
- `03_threshold.png` Otsu 阈值结果
- `04_morph.png` 形态学去噪后
- `05_result.png` 框选结果
- `defects.csv` 缺陷明细（编号、坐标、宽高、面积）

## 关键参数

| 参数 | 作用 | 调整建议 |
| --- | --- | --- |
| `--min-area` | 最小缺陷面积（像素） | 数值越小越敏感，也越容易把噪点当缺陷 |
| 高斯核 `(5,5)` | 抑制噪点 | 噪声大用 7×7，细节多用 3×3 |
| 形态学核 `(3,3)` | 去毛刺、连断线 | 划痕断裂明显时增大闭运算迭代次数 |

## 原理说明

1. **灰度**：缺陷检测只关心明暗差异，彩色信息先丢掉。
2. **高斯滤波**：把传感器噪点压下去，避免噪点被阈值判成缺陷。
3. **Otsu 阈值**：自动找全局最佳分割阈值，比手写固定阈值更抗光照变化；缺陷比背景暗，所以用 `THRESH_BINARY_INV` 反相，让缺陷成为白色前景。
4. **形态学**：开运算去掉孤立白点，闭运算把断裂的划痕连成一整条。
5. **轮廓 + 面积过滤**：面积小于阈值的轮廓判为噪声丢弃，剩下的就是候选缺陷。
6. **输出**：外接矩形框、编号、面积统计，导出 CSV 方便后续接产线系统。

## 已知局限

- 当前只检测**比背景暗的缺陷**，白色亮点（如本项目的亮点样本）不会被检出。可加一路 **顶帽变换（Top-Hat）** 专检亮点。
- 全局 Otsu 在光照不均时效果会下降，可改为分块阈值或自适应阈值。
- 只做定位不做分类，缺陷类型（划痕 / 凹坑 / 污渍）需要后续加特征判断或分类模型。

## 后续可扩展

- 顶帽变换检测亮点缺陷
- 按长宽比、圆形度区分划痕与斑点
- 批量处理文件夹并汇总良率
- 换成 YOLO / 缺陷分类模型做对比
