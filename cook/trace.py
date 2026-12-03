"""Vectorize the mascot: python -I cook/trace.py mascot.png logo.svg
Dark pixels become one currentColor path (light background dropped), so CSS color sets light/dark."""
import sys
import numpy as np
from PIL import Image
import potrace

src, out = sys.argv[1], sys.argv[2]
img = Image.open(src).convert("L")
a = np.asarray(img)
ink = a < 110  # mascot ink is near-black; the grey background (~215) is dropped
ys, xs = np.nonzero(ink)
assert len(xs) > 100, "no ink found - wrong threshold or file"
pad = 4
x0, y0 = max(xs.min() - pad, 0), max(ys.min() - pad, 0)
x1, y1 = min(xs.max() + pad, a.shape[1]), min(ys.max() + pad, a.shape[0])
ink = ink[y0:y1, x0:x1]

paths = potrace.Bitmap(ink).trace(turdsize=8, alphamax=1.0, opticurve=True, opttolerance=0.2)
d = []
for curve in paths:
    p = curve.start_point
    d.append(f"M{p.x:.1f} {p.y:.1f}")
    for seg in curve.segments:
        if seg.is_corner:
            d.append(f"L{seg.c.x:.1f} {seg.c.y:.1f}L{seg.end_point.x:.1f} {seg.end_point.y:.1f}")
        else:
            d.append(f"C{seg.c1.x:.1f} {seg.c1.y:.1f} {seg.c2.x:.1f} {seg.c2.y:.1f} {seg.end_point.x:.1f} {seg.end_point.y:.1f}")
    d.append("Z")
assert len(d) > 3, "trace produced no path"
w, h = x1 - x0, y1 - y0
svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" fill="currentColor" aria-hidden="true">'
       f'<path fill-rule="evenodd" d="{"".join(d)}"/></svg>\n')
open(out, "w").write(svg)
print(f"{out}: {len(paths)} curves, {len(svg)} bytes, {w}x{h}")
