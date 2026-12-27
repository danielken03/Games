"""Draws the holographic dice (highfive/dice5.webp): blue, see-through, faces 1 to 6 side by side like the other sets.
    python3 tools/build_holo_dice.py        (needs cairocffi, numpy, opencv)"""
import os, math
import cairocffi as cairo, cv2, numpy as np

S = 192
PIPS = {1: [(1, 1)], 2: [(0, 0), (2, 2)], 3: [(0, 0), (1, 1), (2, 2)], 4: [(0, 0), (2, 0), (0, 2), (2, 2)],
        5: [(0, 0), (2, 0), (1, 1), (0, 2), (2, 2)], 6: [(0, 0), (0, 1), (0, 2), (2, 0), (2, 1), (2, 2)]}
AT = [.22, .5, .78]


def layer(draw):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, S, S); c = cairo.Context(s); draw(c); s.flush()
    return np.ndarray((S, S, 4), np.uint8, s.get_data()).astype(np.float32) / 255      # premultiplied BGRA


def rr(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def over(a, b): return b + a * (1 - b[..., 3:])
def glow(a, s, k): return np.clip(cv2.GaussianBlur(a, (0, 0), s) * k, 0, 1)


def die(n):
    m, r = 5, 25
    def body(c):
        rr(c, m, m, S - 2 * m, S - 2 * m, r)
        g = cairo.LinearGradient(0, 0, S, S)
        for o, rgba in ((0, (.45, .92, 1, .50)), (.38, (.10, .50, 1, .30)), (.62, (.16, .38, 1, .32)), (1, (.42, .55, 1, .52))): g.add_color_stop_rgba(o, *rgba)
        c.set_source(g); c.fill_preserve(); c.clip()
        for y in range(m, S, 5): c.rectangle(0, y, S, 1.6)          # scan lines
        c.set_source_rgba(.65, .95, 1, .15); c.fill()
        g = cairo.LinearGradient(20, 0, 120, S)                      # a band of light across the glass
        for o, a in ((.30, 0), (.42, .30), (.47, .05), (.52, .16), (.60, 0)): g.add_color_stop_rgba(o, .85, .98, 1, a)
        c.set_source(g); c.paint()
    def cube(c):                                                     # the far side, seen through the die
        q = 44; c.set_line_width(1.8); c.set_source_rgba(.55, .92, 1, .42)
        rr(c, q, q, S - 2 * q, S - 2 * q, 9); c.stroke()
        e = m + 7; k = q + 3
        for a, b, x, y in ((e, e, k, k), (S - e, e, S - k, k), (e, S - e, k, S - k), (S - e, S - e, S - k, S - k)): c.move_to(a, b); c.line_to(x, y)
        c.stroke()
    def edge(c):
        rr(c, m, m, S - 2 * m, S - 2 * m, r); c.set_line_width(3.4); c.set_source_rgba(.62, .95, 1, .95); c.stroke()
    def pips(c):
        for i, j in PIPS[n]: c.arc(AT[i] * S, AT[j] * S, 17, 0, 7); c.set_source_rgba(.93, 1, 1, 1); c.fill()
    e, p = layer(edge), layer(pips)
    blue = np.array([1, .72, .25, 1], np.float32)                    # BGRA tint of the glow
    out = layer(body); out = over(out, layer(cube))
    out = over(out, glow(e * blue, 6, 1.5)); out = over(out, e)
    out = over(out, glow(p * blue, 7, 1.5)); out = over(out, p)
    clip = layer(lambda c: (rr(c, 1, 1, S - 2, S - 2, r + 3), c.set_source_rgba(1, 1, 1, 1), c.fill()))[..., 3:]
    return out * clip


img = np.hstack([die(n) for n in range(1, 7)])
a = img[..., 3:]; img = np.dstack([np.clip(img[..., :3] / np.maximum(a, 1e-4), 0, 1), a])
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'highfive', 'dice5.webp')
cv2.imwrite(p, (img * 255 + .5).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 92])
print(p, os.path.getsize(p))
