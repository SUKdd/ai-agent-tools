"""按区域输出高分辨率 ASCII 地图，用来"看"线稿内容。
用法: python ascii_view.py x0 y0 x1 y1 [step]
"""
import sys
import numpy as np
from PIL import Image

g = np.array(Image.open("flag_lineart.png").convert("L"))
H, W = g.shape

x0 = int(sys.argv[1]) if len(sys.argv) > 1 else 0
y0 = int(sys.argv[2]) if len(sys.argv) > 2 else 0
x1 = int(sys.argv[3]) if len(sys.argv) > 3 else W
y1 = int(sys.argv[4]) if len(sys.argv) > 4 else H
step = int(sys.argv[5]) if len(sys.argv) > 5 else 8

sub = g[y0:y1, x0:x1]
chars = " .:-=+*#%@"
out = []
for r in range(0, sub.shape[0], step):
    line = ""
    for c in range(0, sub.shape[1], step):
        blk = sub[r:r + step, c:c + step]
        v = (blk < 160).mean()
        line += chars[min(len(chars) - 1, int(v * 9.99))]
    out.append("%4d|%s" % (y0 + r, line))
print("\n".join(out))
print("     x from %d step %d" % (x0, step))
