"""Draw hueknew/card.webp, the background of Hue Knew?'s card on the hub: the turquoise, aquamarine and sky blue
swirl of the first share picture (Dec 25, 2026), at a card's shape. Needs numpy and Pillow."""
import os
import numpy as np
from PIL import Image
W, H = 1200, 480
P = np.array([[30,170,190],[64,224,208],[127,255,212],[178,246,240],[135,206,235],[74,168,226],[30,170,190]], float)
x, y = np.meshgrid(np.arange(W) / W, np.arange(H) / W)
u, v = x * 2.5 - .55, y * 2.5 - .12
for cx, cy, a, r in ((.95, .42, 3.6, .62), (-.35, .95, -3.8, .7)):
    p, q = u - cx, v - cy; t = a * np.exp(-(p * p + q * q) / (r * r)); C, N = np.cos(t), np.sin(t)
    u, v = cx + p * C - q * N, cy + p * N + q * C
a = u + .22 * np.sin(2.3 * v + 1.1) + .1 * np.sin(4.7 * v - 2 * u); b = v + .2 * np.sin(2.1 * u + .4)
m = np.clip(.5 + .5 * np.sin(2.5 * a + 1.5 * b + .6 * np.sin(2.2 * b - a)), 0, .9999) * (len(P) - 1)
n = m.astype(int); f = m - n; s = (f * f * (3 - 2 * f))[..., None]
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'hueknew/card.webp')
Image.fromarray((P[n] + (P[n + 1] - P[n]) * s).round().astype('uint8')).save(out, quality=88, method=6)
print(out, os.path.getsize(out), 'bytes')
