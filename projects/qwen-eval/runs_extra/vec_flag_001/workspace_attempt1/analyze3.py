import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
mask = (img < 160).astype(np.uint8)
H, W = mask.shape
out = []

cols, rows = 150, 47
chars = ' .:-=+*#%@'
out.append('--- density map (150x47), col width = %.1f px, row height = %.1f px ---' % (W/cols, H/rows))
for r in range(rows):
    y0, y1 = int(r*H/rows), int((r+1)*H/rows)
    line = []
    for c in range(cols):
        x0, x1 = int(c*W/cols), int((c+1)*W/cols)
        d = mask[y0:y1, x0:x1].mean()
        line.append(chars[min(len(chars)-1, int(d*len(chars)*1.6))])
    out.append('%3d %s' % (r, ''.join(line)))

k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))
d = cv2.dilate(mask, k, iterations=2)
n, lab, stats, cent = cv2.connectedComponentsWithStats(d, 8)
out.append('\ncomponents (dilated): %d' % (n-1))
order = np.argsort(-stats[1:, cv2.CC_STAT_AREA]) + 1
for i in order:
    x, y, w, h, a = stats[i]
    out.append('  comp %2d bbox x[%4d,%4d] y[%4d,%4d] w=%4d h=%4d area=%6d' % (i, x, x+w-1, y, y+h-1, w, h, a))

open('analysis_density.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('done', n-1)
