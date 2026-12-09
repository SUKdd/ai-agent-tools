from PIL import Image
import numpy as np

im = Image.open('flag_lineart.png')
print(im.size, im.mode)
a = np.array(im.convert('L'))
print(a.shape, a.min(), a.max())
dark = a < 200
print('dark px', dark.sum())
ys, xs = np.nonzero(dark)
print('bbox', xs.min(), xs.max(), ys.min(), ys.max())
vals, cnts = np.unique(a, return_counts=True)
order = np.argsort(-cnts)[:12]
for i in order:
    print(int(vals[i]), int(cnts[i]))

rows = dark.sum(axis=1)
cols = dark.sum(axis=0)
print('rows nonzero range', np.nonzero(rows)[0].min(), np.nonzero(rows)[0].max())
print('cols nonzero range', np.nonzero(cols)[0].min(), np.nonzero(cols)[0].max())
