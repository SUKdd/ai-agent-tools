import cv2
import numpy as np

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
H, W = img.shape
ink = (img < 200).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(ink, 8)
big = (lab == 1)

# row profile of whole image
rowsum = ink.sum(axis=1)
print('row profile (row: count) every 10 rows:')
for y in range(0, H, 10):
    seg = rowsum[y:y+10]
    print('%4d %6d %s' % (y, seg.sum(), '#' * min(80, int(seg.sum() / 20))))

print()
print('empty row bands (count==0) longer than 15 rows:')
zero = rowsum == 0
start = None
for y in range(H + 1):
    if y < H and zero[y]:
        if start is None:
            start = y
    else:
        if start is not None and y - start >= 15:
            print('  band y=%d..%d (len %d)' % (start, y - 1, y - start))
        start = None
