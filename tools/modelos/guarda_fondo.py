"""python3 guarda_fondo.py ENTRADA.npy SALIDA.webp exposicion [calidad]: pasa un render lineal con transparencia a webp"""
import sys, numpy as np, os
from PIL import Image
a = np.load(sys.argv[1]).astype(np.float32); al = np.clip(a[..., 3:], 0, 1); c = np.where(al > .003, a[..., :3] / np.maximum(al, .003), 0) * float(sys.argv[3]); k = .72; c = np.where(c < k, c, k + (1 - k) * (1 - np.exp(-(c - k) / (1 - k)))); c = np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
c = (c * 255 + .5 + (np.random.rand(*c.shape) - .5) * .8).clip(0, 255).astype(np.uint8); im = Image.fromarray(np.dstack([c, (al * 255 + .5).astype(np.uint8)]) if al.min() < .99 else c); im.save(sys.argv[2], quality=int(sys.argv[4]) if len(sys.argv) > 4 else 84, method=6, exact=False); print(im.size, im.mode, os.path.getsize(sys.argv[2]) // 1024, 'KB')
