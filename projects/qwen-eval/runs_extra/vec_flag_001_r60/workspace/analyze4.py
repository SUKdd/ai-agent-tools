import cv2
import numpy as np

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
H, W = img.shape
ink = (img < 200).astype(np.uint8)

# fine ascii map: 10 px per char
rows, cols = H // 10, W // 10
print('ASCII map rows=%d cols=%d (10px per char)' % (rows, cols))
hdr = '     ' + ''.join(str((c * 10 // 100) % 10) for c in range(cols))
print(hdr)
hdr2 = '     ' + ''.join(str((c * 10 // 10) % 10) for c in range(cols))
print(hdr2)
for r in range(rows):
    line = ''
    for c in range(cols):
        blk = ink[r*10:(r+1)*10, c*10:(c+1)*10]
        f = blk.mean()
        line += ' ' if f < 0.02 else ('.' if f < 0.08 else ('-' if f < 0.18 else ('=' if f < 0.3 else '#')))
    print('%4d %s' % (r * 10, line))
