"""列出白色区域（被线条包围的空白块），帮助理解构图与后续上色分区。"""
import numpy as np
import cv2
from PIL import Image

g = np.array(Image.open("flag_lineart.png").convert("L"))
mask = (g < 160).astype(np.uint8)

# 白色区域：用 floodFill 从边界外开始，剩下的就是被封闭的区域
h, w = mask.shape
work = (1 - mask) * 255
ff = np.zeros((h + 2, w + 2), np.uint8)
tmp = work.copy()
cv2.floodFill(tmp, ff, (0, 0), 128)
outside = tmp == 128
holes = (work > 0) & (~outside)
n, lab, stats, cent = cv2.connectedComponentsWithStats(holes.astype(np.uint8), 8)
print("封闭白色区域数量:", n - 1)
rows = []
for i in range(1, n):
    x, y, ww, hh, a = stats[i]
    if a < 60:
        continue
    rows.append((a, x, y, ww, hh, cent[i][0], cent[i][1]))
rows.sort(key=lambda r: -r[0])
print("面积>=60 的区域 %d 个:" % len(rows))
for a, x, y, ww, hh, cx, cy in rows:
    print("  area=%6d bbox=(%4d,%4d) size=%4dx%4d center=(%7.1f,%7.1f)" % (a, x, y, ww, hh, cx, cy))
