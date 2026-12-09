# -*- coding: utf-8 -*-
"""工业表面缺陷检测 Demo（传统图像处理，不依赖深度学习）

流程：读取 → 灰度 → 高斯滤波 → Otsu 阈值 → 形态学去噪 → 轮廓提取 → 面积过滤 → 框选输出

用法：
    python detect.py                     # 用自带示例图
    python detect.py --image 你的图.jpg   # 用自己的图
    python detect.py --min-area 40       # 调最小缺陷面积（越小越敏感）
"""
import argparse
import csv
import os

import cv2
import numpy as np


def find_contours_compat(mask):
    """兼容 OpenCV 4.x / 5.x：findContours 返回值个数不同。"""
    result = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    return result[-2]          # 倒数第二个永远是 contours


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--image', default=os.path.join('samples', 'plate_01.png'))
    ap.add_argument('--min-area', type=int, default=60, help='最小缺陷面积（像素）')
    ap.add_argument('--out', default='output')
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    # 1. 读取：先按彩色读，用来画框；再转灰度做处理
    img = cv2.imread(args.image)
    if img is None:
        raise SystemExit('读不到图片，检查路径是否正确：%s' % args.image)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    cv2.imwrite(os.path.join(args.out, '01_gray.png'), gray)

    # 2. 高斯滤波：压掉噪点，避免把噪点当成缺陷
    blur = cv2.GaussianBlur(gray, (5, 5), 0)
    cv2.imwrite(os.path.join(args.out, '02_blur.png'), blur)

    # 3. Otsu 阈值 + 反相：缺陷比背景暗，反相后缺陷变白色前景
    _, th = cv2.threshold(blur, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    cv2.imwrite(os.path.join(args.out, '03_threshold.png'), th)

    # 4. 形态学：先开运算去孤立噪点，再闭运算把断裂的划痕连起来
    kernel = np.ones((3, 3), np.uint8)
    opened = cv2.morphologyEx(th, cv2.MORPH_OPEN, kernel, iterations=1)
    closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel, iterations=2)
    cv2.imwrite(os.path.join(args.out, '04_morph.png'), closed)

    # 5. 轮廓 + 面积过滤
    contours = find_contours_compat(closed)
    result = img.copy()
    defects = []
    for c in contours:
        area = cv2.contourArea(c)
        if area < args.min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        defects.append({'id': len(defects) + 1, 'x': x, 'y': y,
                        'w': w, 'h': h, 'area': round(area, 1)})
        cv2.rectangle(result, (x, y), (x + w, y + h), (0, 0, 255), 2)
        cv2.putText(result, 'D%d' % len(defects), (x, max(y - 6, 12)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)

    cv2.imwrite(os.path.join(args.out, '05_result.png'), result)

    # 6. 输出统计：终端打印 + CSV，方便后面接自动化
    print('图片：%s' % args.image)
    print('检测到缺陷：%d 个（最小面积阈值 %d）' % (len(defects), args.min_area))
    for d in defects:
        print('  D%d  位置(%d,%d)  宽高(%d,%d)  面积%s' %
              (d['id'], d['x'], d['y'], d['w'], d['h'], d['area']))

    csv_path = os.path.join(args.out, 'defects.csv')
    with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['id', 'x', 'y', 'w', 'h', 'area'])
        writer.writeheader()
        writer.writerows(defects)
    print('结果图：%s' % os.path.join(args.out, '05_result.png'))
    print('明细表：%s' % csv_path)


if __name__ == '__main__':
    main()