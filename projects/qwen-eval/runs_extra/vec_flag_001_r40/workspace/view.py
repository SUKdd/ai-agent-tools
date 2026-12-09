"""ASCII viewer for the lineart (my 'eyes' since I can't see images)."""
import sys
import numpy as np
from PIL import Image

A = np.array(Image.open('flag_lineart.png').convert('L'))
H, W = A.shape


def view(x0, y0, x1, y1, cols=150, thresh=200, chars=' .:-=+*#%@'):
    x0, y0 = max(0, x0), max(0, y0)
    x1, y1 = min(W, x1), min(H, y1)
    rows = max(1, int(round(cols * (y1 - y0) / (x1 - x0) * 0.5)))
    sub = (A[y0:y1, x0:x1] < thresh)
    out = []
    for r in range(rows):
        yy0 = r * (y1 - y0) // rows
        yy1 = (r + 1) * (y1 - y0) // rows
        line = ''
        for c in range(cols):
            xx0 = c * (x1 - x0) // cols
            xx1 = (c + 1) * (x1 - x0) // cols
            blk = sub[yy0:max(yy1, yy0 + 1), xx0:max(xx1, xx0 + 1)]
            f = blk.mean()
            idx = min(len(chars) - 1, int(f * len(chars) * 2.2))
            line += chars[idx] if f > 0 else ' '
        out.append(f'{y0+yy0:4d}|' + line)
    print('\n'.join(out))


if __name__ == '__main__':
    args = [int(v) for v in sys.argv[1:5]]
    cols = int(sys.argv[5]) if len(sys.argv) > 5 else 150
    view(*args, cols=cols)
