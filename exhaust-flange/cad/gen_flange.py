"""Exhaust flange from the gasket photo: DXF for the laser and a dimensioned
picture. Needs ezdxf and matplotlib.

    python gen_flange.py [--pitch 93.0]

--pitch is the real port pitch in mm (centre to centre of two neighbouring
ports). It scales everything; the photo alone gives it to about 1.5 %.
"""
import argparse
import math
import os

import ezdxf
from ezdxf import units

import flange_geom as G

ap = argparse.ArgumentParser()
ap.add_argument('--pitch', type=float, default=93.0)
ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
a = ap.parse_args()
K = a.pitch / G.P
q = G.PAR

# The photo turned by 90 degrees: the length along X, the long slot on the
# left; the origin in the bottom left corner of the bounding box.
_pts = G.sample(G.outline(q), 0.05)
OX, OY = min(p[1] for p in _pts), min(p[0] for p in _pts)
LEN, WID = (max(p[1] for p in _pts) - OX) * K, (max(p[0] for p in _pts) - OY) * K


def T(p):
    return ((p[1] - OX) * K, (p[0] - OY) * K)


def poly(segs):
    """Closed LWPOLYLINE points (x, y, bulge). Swapping x and y mirrors the
    sense of an arc against the y-down chain."""
    out = []
    for s in segs:
        b = 0.0 if s[2] is None else -math.tan(G.sweep(s) / 4)
        out.append((*T(s[0]), b))
    return out


def oblong(x, y, d, e):
    r = d / 2
    return [((x + r, y - e / 2), (x + r, y + e / 2), None, 0),
            ((x + r, y + e / 2), (x - r, y + e / 2), (x, y + e / 2), 1),
            ((x - r, y + e / 2), (x - r, y - e / 2), None, 0),
            ((x - r, y - e / 2), (x + r, y - e / 2), (x, y - e / 2), 1)]


doc = ezdxf.new('R2000')
doc.units = units.MM
doc.header['$MEASUREMENT'] = 1
doc.layers.add('CUT', color=7)
ms = doc.modelspace()
at = {'layer': 'CUT'}
shapes = [G.outline(q), G.slot(q)] + [G.port(q, i) for i in range(3)]
for s in shapes:
    ms.add_lwpolyline(poly(s), format='xyb', close=True, dxfattribs=at)
table = []
for n, x, y, d, e in G.holes(q):
    c = T((x, y))
    table.append((n, *c, d * K, e * K))
    if e:
        ms.add_lwpolyline(poly(oblong(x, y, d, e)), format='xyb', close=True, dxfattribs=at)
    else:
        ms.add_circle(c, d * K / 2, dxfattribs=at)
os.makedirs(a.out, exist_ok=True)
doc.saveas(os.path.join(a.out, 'flange.dxf'))

# ---- picture with dimensions ----
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

fig, ax = plt.subplots(figsize=(17, 7.2), dpi=130)


def draw(segs, **k):
    p = [T(z) for z in G.sample(segs, 0.2)]
    p.append(p[0])
    ax.plot(*zip(*p), 'k', lw=1.3, **k)


for s in shapes:
    draw(s)
for (n, x, y, d, e), t in zip(G.holes(q), table):
    draw(oblong(x, y, d, e or 1e-9))
    ax.plot([t[1] - 8, t[1] + 8], [t[2]] * 2, 'b-.', lw=.5)
    ax.plot([t[1]] * 2, [t[2] - 8, t[2] + 8], 'b-.', lw=.5)


def dim(p1, p2, off, txt, vert=False):
    if vert:
        x = off
        ax.plot([p1[0], x], [p1[1]] * 2, 'r', lw=.4); ax.plot([p2[0], x], [p2[1]] * 2, 'r', lw=.4)
        ax.annotate('', (x, p1[1]), (x, p2[1]), arrowprops=dict(arrowstyle='<->', color='r', lw=.8, shrinkA=0, shrinkB=0))
        ax.text(x - 1, (p1[1] + p2[1]) / 2, txt, color='r', ha='right', va='center', rotation=90, fontsize=9)
    else:
        y = off
        ax.plot([p1[0]] * 2, [p1[1], y], 'r', lw=.4); ax.plot([p2[0]] * 2, [p2[1], y], 'r', lw=.4)
        ax.annotate('', (p1[0], y), (p2[0], y), arrowprops=dict(arrowstyle='<->', color='r', lw=.8, shrinkA=0, shrinkB=0))
        ax.text((p1[0] + p2[0]) / 2, y + .8, txt, color='r', ha='center', va='bottom', fontsize=9)


H = {t[0]: t for t in table}
low = ['L0', 'L1', 'L2', 'L3', 'L4']
up = ['R0', 'R1', 'R2', 'R3', 'R4']
for r, y in ((low, -11), (up, WID + 9)):
    for i, j in zip(r, r[1:]):
        dim(H[i][1:3], H[j][1:3], y, '%.1f' % (H[j][1] - H[i][1]))
dim((0, 0), (LEN, 0), -21, 'celkem %.1f' % LEN)
dim((0, 0), (0, WID), -8, '%.1f' % WID, True)
dim(H['L4'][1:3], H['R4'][1:3], LEN + 9, '%.1f' % (H['R4'][2] - H['L4'][2]), True)
c = [T((0, G.P * i)) for i in range(3)]
for i in range(3):
    ax.text(*c[i], 'kanál %.1f × %.1f\nR%.1f' % (q['h'] * K, q['w'] * K, q['w'] * K / 2), ha='center', va='center', fontsize=9)
dim(c[0], c[1], c[0][1] - 9, 'A = %.1f' % (G.P * K))
dim(c[1], c[2], c[0][1] - 9, 'A = %.1f' % (G.P * K))
for t in table:
    s = '%s ⌀%.1f' % (t[0], t[3]) + (' × %.1f' % (t[3] + t[4]) if t[4] else '') + (' ?' if t[0] == 'R1' else '')
    ax.text(t[1], t[2] + (t[3] / 2 + 1 if t[0][0] == 'L' else -t[3] / 2 - 1), s, color='b', ha='center',
            va='bottom' if t[0][0] == 'L' else 'top', fontsize=8)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('Příruba svodů podle těsnění, mm. Měřítko z fotky: rozteč A = %.1f je NEOVĚŘENÁ (±1,5 %%). '
             'R1 byla na fotce pod šuplerou.' % (G.P * K), fontsize=11)
fig.savefig(os.path.join(a.out, 'flange.png'), bbox_inches='tight')
print('pitch %.2f  size %.1f x %.1f' % (a.pitch, LEN, WID))
for t in table:
    print('%s  x %.2f  y %.2f  d %.2f%s' % (*t[:4], '  +%.2f along X' % t[4] if t[4] else ''))
