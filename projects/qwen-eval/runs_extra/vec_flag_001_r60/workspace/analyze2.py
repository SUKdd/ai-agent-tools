import cv2
import numpy as np

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
H, W = img.shape
print('shape', H, W)
ink = (img < 200).astype(np.uint8)
print('ink ratio', ink.mean())

n, lab, stats, cent = cv2.connectedComponentsWithStats(ink, 8)
print('components:', n - 1)
order = np.argsort(-stats[1:, cv2.CC_STAT_AREA]) + 1
print('%4s %6s %6s %5s %5s %7s %8s' % ('id', 'x', 'y', 'w', 'h', 'area', 'fill'))
for i in order[:45]:
    x, y, w, h, a = stats[i]
    print('%4d %6d %6d %5d %5d %7d %8.3f' % (i, x, y, w, h, a, a / (w * h)))
print('...')
small = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] < 30]
print('num tiny comps (<30px):', len(small))

# stroke width estimate via distance transform
dist = cv2.distanceTransform(ink, cv2.DIST_L2, 5)
print('max dist', dist.max(), 'mean dist over ink', dist[ink > 0].mean())
hist, edges = np.histogram(dist[ink > 0], bins=20, range=(0, 6))
for c, e0, e1 in zip(hist, edges[:-1], edges[1:]):
    print('  dist %.2f-%.2f : %d' % (e0, e1, c))
