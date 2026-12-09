"""分析线稿笔画粗细（距离变换），为后续细化/描摹做准备。"""
import numpy as np
import cv2
from PIL import Image

g = np.array(Image.open("flag_lineart.png").convert("L"))
mask = (g < 160).astype(np.uint8) * 255
print("dark px:", (mask > 0).sum())

dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
vals = dist[dist > 0]
print("dist max %.2f  mean %.2f" % (vals.max(), vals.mean()))
for q in [50, 70, 80, 90, 95, 99]:
    print("  p%d = %.2f  -> 笔画宽约 %.1f px" % (q, np.percentile(vals, q), 2 * np.percentile(vals, q)))

# 连通域统计
n, lab, stats, cent = cv2.connectedComponentsWithStats((mask > 0).astype(np.uint8), 8)
print("components:", n - 1)
areas = stats[1:, cv2.CC_STAT_AREA]
print("area: min", areas.min(), "max", areas.max(), "median", np.median(areas))
small = (areas < 20).sum()
print("components with area<20:", small)
order = np.argsort(-areas)[:15]
for i in order:
    x, y, w, h, a = stats[i + 1]
    print("  comp area=%6d bbox=(%4d,%4d,%4d,%4d)" % (a, x, y, w, h))
