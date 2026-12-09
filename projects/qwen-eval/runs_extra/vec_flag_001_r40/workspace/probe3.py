from PIL import Image
import numpy as np
import cv2

a = np.array(Image.open('flag_lineart.png').convert('L'))
H, W = a.shape
mask = (a < 200).astype(np.uint8) * 255

# stroke width estimate via distance transform
dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
print('max dist', dist.max())
vals = dist[dist > 0]
print('dist percentiles', np.percentile(vals, [50, 75, 90, 95, 99, 99.9]))
# histogram of local max widths
print('count dist>1.5', (dist > 1.5).sum(), 'dist>2.5', (dist > 2.5).sum(), 'dist>3.5', (dist > 3.5).sum())

n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
print('components', n - 1)
areas = stats[1:, cv2.CC_STAT_AREA]
order = np.argsort(-areas)
for i in order[:40]:
    x, y, w, h, ar = stats[i + 1]
    print(f'comp {i}: bbox=({x},{y},{w},{h}) area={ar}')
print('small comps (<50px area):', (areas < 50).sum(), ' (<20):', (areas < 20).sum())

print('has ximgproc:', hasattr(cv2, 'ximgproc'))
