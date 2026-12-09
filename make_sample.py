# -*- coding: utf-8 -*-
"""生成一张用于演示的"金属表面"假图片，避免依赖外部素材。
运行：python make_sample.py
输出：samples/plate_01.png
"""
import os
import cv2
import numpy as np

rng = np.random.default_rng(42)
H, W = 640, 960

# 1) 亮色底 + 轻微亮度渐变，模拟打光不均
base = np.linspace(200, 235, W, dtype=np.float32)
img = np.tile(base, (H, 1))

# 2) 加高斯噪声，模拟相机噪点
noise = rng.normal(0, 4, (H, W))
img = img + noise

img = np.clip(img, 0, 255).astype(np.uint8)
img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)

# 3) 造三个缺陷：划痕、暗斑、亮点
cv2.line(img, (180, 420), (430, 250), (70, 70, 70), 5)          # 划痕
cv2.circle(img, (660, 300), 34, (80, 80, 80), -1)               # 暗斑
cv2.circle(img, (780, 470), 16, (255, 255, 255), -1)            # 亮点
cv2.line(img, (150, 150), (300, 160), (95, 95, 95), 2)          # 细划痕

# 4) 轻微模糊，让边缘更接近真实
img = cv2.GaussianBlur(img, (3, 3), 0)

os.makedirs('samples', exist_ok=True)
out = os.path.join('samples', 'plate_01.png')
cv2.imwrite(out, img)
print('已生成示例图片：', out)