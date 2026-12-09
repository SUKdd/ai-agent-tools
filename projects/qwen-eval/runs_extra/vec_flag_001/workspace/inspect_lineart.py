"""检查线稿底图的基本信息：尺寸、灰度分布、内容包围盒。"""
import numpy as np
from PIL import Image

im = Image.open("flag_lineart.png")
print("size:", im.size, "mode:", im.mode)
g = np.array(im.convert("L"))
print("array:", g.shape, "min", g.min(), "max", g.max())

vals, cnts = np.unique(g, return_counts=True)
print("unique gray levels:", len(vals))
order = np.argsort(-cnts)[:12]
for i in order:
    print("  gray=%3d  count=%d" % (vals[i], cnts[i]))

dark = g < 200
ys, xs = np.nonzero(dark)
print("dark pixels:", dark.sum())
print("bbox x:", xs.min(), xs.max(), " y:", ys.min(), ys.max())

# 每行/每列的暗像素数，便于观察结构
rows = dark.sum(axis=1)
cols = dark.sum(axis=0)
print("row profile (every 40px):")
for y in range(0, g.shape[0], 40):
    print("  y=%4d %5d" % (y, rows[y]))
print("col profile (every 60px):")
for x in range(0, g.shape[1], 60):
    print("  x=%4d %5d" % (x, cols[x]))
