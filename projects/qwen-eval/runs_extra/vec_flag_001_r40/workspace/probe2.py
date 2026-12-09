from PIL import Image
import numpy as np

a = np.array(Image.open('flag_lineart.png').convert('L'))
H, W = a.shape
dark = (a < 200).astype(np.uint8)

# coarse ascii map
rows, cols = 60, 120
out = []
for r in range(rows):
    line = ''
    y0 = r * H // rows
    y1 = (r + 1) * H // rows
    for c in range(cols):
        x0 = c * W // cols
        x1 = (c + 1) * W // cols
        blk = dark[y0:y1, x0:x1]
        frac = blk.mean()
        if frac > 0.25:
            line += '#'
        elif frac > 0.08:
            line += '+'
        elif frac > 0.015:
            line += '.'
        else:
            line += ' '
    out.append(line)
print('\n'.join(out))
