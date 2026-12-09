import numpy as np, cv2

img = cv2.imread('flag_lineart.png', cv2.IMREAD_GRAYSCALE)
mask = (img < 160).astype(np.uint8)
H, W = mask.shape

cols = 200
rows = 63
chars = ' .:-=+*#%@'
lines = []
lines.append('cols=%d rows=%d  cell=%.2f x %.2f px' % (cols, rows, W/cols, H/rows))
hdr1 = ''.join(str((c*W//cols)//100 % 10) for c in range(cols))
hdr2 = ''.join(str((c*W//cols)//10 % 10) for c in range(cols))
lines.append('     ' + hdr1)
lines.append('     ' + hdr2)
for r in range(rows):
    y0, y1 = int(r*H/rows), int((r+1)*H/rows)
    line = []
    for c in range(cols):
        x0, x1 = int(c*W/cols), int((c+1)*W/cols)
        d = mask[y0:y1, x0:x1].mean()
        line.append(chars[min(len(chars)-1, int(d*len(chars)*1.5))])
    lines.append('%4d %s' % (r, ''.join(line)))
open('ascii_fine.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('ok')
