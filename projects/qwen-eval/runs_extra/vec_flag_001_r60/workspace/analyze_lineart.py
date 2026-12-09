from PIL import Image
import numpy as np

im = Image.open('flag_lineart.png')
print('size', im.size, 'mode', im.mode)
a = np.array(im.convert('L'))
print('shape', a.shape, 'min', a.min(), 'max', a.max())
dark = a < 128
print('dark pixels', dark.sum(), 'ratio', round(float(dark.mean()), 5))
ys, xs = np.nonzero(dark)
print('bbox x', xs.min(), xs.max(), 'y', ys.min(), ys.max())
vals, cnts = np.unique(a, return_counts=True)
print('n unique', len(vals))
print('sample vals', list(zip(vals[:10].tolist(), cnts[:10].tolist())))
print('sample vals tail', list(zip(vals[-10:].tolist(), cnts[-10:].tolist())))

# coarse ascii map
H, W = dark.shape
rows, cols = 60, 120
bh, bw = H // rows, W // cols
print('ASCII map (%dx%d blocks of %dx%d):' % (rows, cols, bh, bw))
chars = ' .:-=+*#%@'
for r in range(rows):
    line = ''
    for c in range(cols):
        blk = dark[r*bh:(r+1)*bh, c*bw:(c+1)*bw]
        frac = blk.mean()
        idx = min(len(chars)-1, int(frac * len(chars) * 3))
        line += chars[idx]
    print('%3d|%s' % (r*bh, line))
