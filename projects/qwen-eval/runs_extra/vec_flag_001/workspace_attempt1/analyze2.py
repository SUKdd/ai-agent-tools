import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
mask = (img < 160).astype(np.uint8)
H, W = mask.shape

# ---- finer ascii with density levels ----
cols, rows = 150, 47
chars = ' .:-=+*#%@'
print('--- density map (150x47) ---')
print('    ' + ''.join(str((c*W//cols)//100 % 10) for c in range(cols)))
for r in range(rows):
    y0, y1 = int(r*H/rows), int((r+1)*H/rows)
    line = []
    for c in range(cols):
        x0, x1 = int(c*W/cols), int((c+1)*W/cols)
        d = mask[y0:y1, x0:x1].mean()
        line.append(chars[min(len(chars)-1, int(d*len(chars)*1.6))])
    print('%3d %s' % (r, ''.join(line)))

# ---- stroke width via distance transform ----
dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
vals = dist[mask > 0]
print('\ndist on ink: max %.2f mean %.2f' % (vals.max(), vals.mean()))
print('percentiles of 2*dist (approx stroke width):',
      np.percentile(2*vals, [50, 75, 90, 95, 99]).round(2))

# ---- connected components on dilated mask (group strokes) ----
k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
d = cv2.dilate(mask, k, iterations=2)
n, lab, stats, cent = cv2.connectedComponentsWithStats(d, 8)
print('\ncomponents (dilated):', n-1)
order = np.argsort(-stats[1:, cv2.CC_STAT_AREA]) + 1
for i in order[:25]:
    x, y, w, h, a = stats[i]
    print('  comp %2d bbox x[%4d,%4d] y[%4d,%4d] w=%4d h=%4d area=%6d' % (i, x, x+w-1, y, y+h-1, w, h, a))
