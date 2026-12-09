import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
mask = (img < 160).astype(np.uint8)
H, W = mask.shape

# close small gaps so regions are properly enclosed
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=2)

bg = (1 - closed).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(bg, 8)
out = []
out.append('background components: %d' % (n-1))
order = np.argsort(-stats[1:, cv2.CC_STAT_AREA]) + 1
for i in order:
    x, y, w, h, a = stats[i]
    if a < 60:
        continue
    out.append('  bg%3d x[%4d,%4d] y[%4d,%4d] w=%4d h=%4d area=%7d fill=%.2f cx=%6.1f cy=%6.1f' %
               (i, x, x+w-1, y, y+h-1, w, h, a, a/(w*h), cent[i][0], cent[i][1]))
open('regions.txt', 'w', encoding='utf-8').write('\n'.join(out))
print(len(out))
