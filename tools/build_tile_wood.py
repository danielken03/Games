"""Draws the wood for WordBox's Wood tiles (wordbox/wood.webp): smooth, straight grain; each tile shows its own part of it.
    python3 tools/build_tile_wood.py        (needs numpy, opencv)"""
import os, cv2, numpy as np
N = 480; rng = np.random.default_rng(12)
def noise(sx, sy):
    n = cv2.GaussianBlur(rng.normal(0, 1, (N * 2, N * 2)).astype(np.float32), (0, 0), sigmaX=sx, sigmaY=sy)[N // 2:N // 2 + N, N // 2:N // 2 + N]
    return n / n.std()
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
warp = noise(90, 22) * 9 + noise(40, 10) * 2
rings = .5 + .5 * np.sin((yy + warp) / 5.2 + noise(120, 30) * 1.2)          # soft growth rings running across
grain = noise(26, .8)
v = .62 * rings + .10 * grain + .10 * noise(60, 40)
lo, hi = np.array([106, 158, 204], np.float32), np.array([126, 178, 221], np.float32)   # BGR
img = lo + (hi - lo) * np.clip(v, 0, 1)[..., None]
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'wordbox', 'wood.webp')
cv2.imwrite(p, np.clip(img, 0, 255).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82]); print(p, os.path.getsize(p))
