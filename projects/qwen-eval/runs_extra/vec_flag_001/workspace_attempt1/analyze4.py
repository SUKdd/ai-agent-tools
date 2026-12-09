import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
mask = (img < 160).astype(np.uint8)
H, W = mask.shape
out = []

n, lab, stats, cent = cv2.connectedComponentsWithStats(mask, 8)
out.append('raw components: %d' % (n-1))
order = np.argsort(-stats[1:, cv2.CC_STAT_AREA]) + 1
for i in order[:40]:
    x, y, w, h, a = stats[i]
    out.append('  c%3d x[%4d,%4d] y[%4d,%4d] w=%4d h=%4d area=%6d fill=%.2f' %
               (i, x, x+w-1, y, y+h-1, w, h, a, a/(w*h)))

# --- long lines via probabilistic hough on the mask ---
edges = cv2.Canny(mask*255, 50, 150)
lines = cv2.HoughLinesP(mask*255, 1, np.pi/720, threshold=120, minLineLength=150, maxLineGap=8)
out.append('\nhough lines (len>150): %s' % ('none' if lines is None else len(lines)))
if lines is not None:
    segs = []
    for l in lines[:, 0]:
        x1, y1, x2, y2 = l
        L = np.hypot(x2-x1, y2-y1)
        ang = np.degrees(np.arctan2(y2-y1, x2-x1))
        segs.append((L, x1, y1, x2, y2, ang))
    segs.sort(reverse=True)
    for s in segs[:40]:
        out.append('  len=%6.1f (%4d,%4d)->(%4d,%4d) ang=%7.2f' % s)

open('analysis_comp.txt', 'w', encoding='utf-8').write('\n'.join(out))
print('ok')
