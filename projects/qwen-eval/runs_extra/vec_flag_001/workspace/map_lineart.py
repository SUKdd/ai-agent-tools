"""把线稿按块统计暗像素，输出文本地图，用来了解构图（旗杆/旗面/云/花的位置）。"""
import numpy as np
from PIL import Image

g = np.array(Image.open("flag_lineart.png").convert("L"))
H, W = g.shape
dark = (g < 160).astype(np.uint8)

ROWS, COLS = 40, 64
bh, bw = H // ROWS, W // COLS
print("block size", bw, "x", bh)
chars = " .:-=+*#%@"
for r in range(ROWS):
    line = ""
    for c in range(COLS):
        blk = dark[r * bh:(r + 1) * bh, c * bw:(c + 1) * bw]
        v = blk.mean()
        idx = min(len(chars) - 1, int(v * 90))
        line += chars[idx]
    print("%3d|%s" % (r * bh, line))
print("    " + "".join("%d" % ((c * bw // 100) % 10) for c in range(COLS)))
print("     x/100")
