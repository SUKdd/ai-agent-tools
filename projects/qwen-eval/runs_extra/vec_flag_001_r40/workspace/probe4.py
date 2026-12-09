import numpy as np
from PIL import Image
import cv2

A = np.array(Image.open('flag_lineart.png').convert('L'))
mask = (A < 200).astype(np.uint8) * 255
n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
print('n comps', n - 1)
big = [(stats[i][4], i) for i in range(1, n)]
big.sort(reverse=True)
for area, i in big:
    if area < 25:
        continue
    x, y, w, h, a = stats[i]
    print(f'comp{i:3d} area={a:6d} bbox=({x:4d},{y:4d},{w:4d},{h:4d}) centroid=({cent[i][0]:7.1f},{cent[i][1]:7.1f})')
