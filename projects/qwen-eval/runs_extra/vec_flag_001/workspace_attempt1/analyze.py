import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
print('shape', img.shape, 'min', img.min(), 'max', img.max(), 'mean', round(img.mean(),2))

# histogram of gray values (coarse)
hist = np.bincount(img.ravel(), minlength=256)
nz = [(i, int(hist[i])) for i in range(256) if hist[i] > 0]
print('distinct gray levels:', len(nz))
print('top levels:', sorted(nz, key=lambda t: -t[1])[:12])

th = 160
mask = (img < th).astype(np.uint8)
print('ink pixels:', mask.sum(), 'ratio %.4f' % (mask.sum()/mask.size))

ys, xs = np.nonzero(mask)
print('ink bbox x[%d,%d] y[%d,%d]' % (xs.min(), xs.max(), ys.min(), ys.max()))

# ascii art overview
H, W = mask.shape
cols, rows = 110, 46
cell = np.zeros((rows, cols), np.uint8)
for r in range(rows):
    for c in range(cols):
        y0, y1 = int(r*H/rows), int((r+1)*H/rows)
        x0, x1 = int(c*W/cols), int((c+1)*W/cols)
        cell[r, c] = 1 if mask[y0:y1, x0:x1].mean() > 0.03 else 0
print('--- ascii overview (# = ink) ---')
for r in range(rows):
    print(''.join('#' if cell[r, c] else '.' for c in range(cols)))
