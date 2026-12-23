"""Exhaust flange on the bolt and port pattern of the gasket: DXF for the
laser and a dimensioned picture. Needs ezdxf and matplotlib.

    python gen_flange.py [--pitch 93.0] [--hole 10.8] [--wall 6.0]

--pitch is the real port pitch in mm (centre to centre of two neighbouring
ports). It scales the whole pattern; the photo alone gives it to about 1.5 %.
--hole and --wall (metal around a hole, at least) are real mm, not scaled.

The flange is a full plate: no cut-outs between the bolts, ten equal holes,
four equal ports. The EGR extension of the gasket's long slot stays solid.
"""
import argparse
import math
import os

import ezdxf
from ezdxf import units

import flange_geom as G

ap = argparse.ArgumentParser()
ap.add_argument('--pitch', type=float, default=93.0)
ap.add_argument('--hole', type=float, default=10.8)
ap.add_argument('--wall', type=float, default=6.0)
ap.add_argument('--name', default='C20LET')
ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
a = ap.parse_args()
K = a.pitch / G.P
q = G.PAR
M = a.hole / 2 + a.wall
R_BL, R_BR = 15.0, 42.0         # bottom corners, left and right

# The photo turned by 90 degrees: the length along X, the EGR end on the
# left; the origin in the bottom left corner of the plate.
raw = [(n, y * K, x * K) for n, x, y, d, e in G.holes(q)]
OX = min(x for _, x, _ in raw) - M
OY = min(y for _, _, y in raw) - M
holes = [(n, x - OX, y - OY) for n, x, y in raw]
LEN = max(x for _, x, _ in holes) + M
WID = max(y for _, _, y in holes) + M


def T(p):
    return (p[1] * K - OX, p[0] * K - OY)


def poly(segs):
    """Closed LWPOLYLINE points (x, y, bulge). Swapping x and y mirrors the
    sense of an arc against the y-down chain."""
    out = []
    for s in segs:
        b = 0.0 if s[2] is None else -math.tan(G.sweep(s) / 4)
        out.append((*T(s[0]), b))
    return out


B = math.tan(math.pi / 8)       # bulge of a quarter circle
plate = [(R_BL, 0, 0), (LEN - R_BR, 0, B), (LEN, R_BR, 0), (LEN, WID - M, B),
         (LEN - M, WID, 0), (M, WID, B), (0, WID - M, 0), (0, R_BL, B)]
ports = [G.port(q, i) for i in (-1, 0, 1, 2)]

doc = ezdxf.new('R2000')
doc.units = units.MM
doc.header['$MEASUREMENT'] = 1
doc.layers.add('CUT', color=7)
ms = doc.modelspace()
at = {'layer': 'CUT'}
ms.add_lwpolyline(plate, format='xyb', close=True, dxfattribs=at)
for s in ports:
    ms.add_lwpolyline(poly(s), format='xyb', close=True, dxfattribs=at)
for n, x, y in holes:
    ms.add_circle((x, y), a.hole / 2, dxfattribs=at)
os.makedirs(a.out, exist_ok=True)
doc.saveas(os.path.join(a.out, a.name + '.dxf'))

# ---- picture with dimensions, drawn from the saved DXF ----
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ezdxf import path

fig, ax = plt.subplots(figsize=(17, 7.2), dpi=130)
for s in (G.outline(q), G.slot(q)):
    p = [T(z) for z in G.sample(s, 0.2)]
    ax.plot(*zip(*(p + p[:1])), color='0.6', lw=.9, ls='--')
for e in ezdxf.readfile(os.path.join(a.out, a.name + '.dxf')).modelspace():
    p = [(v.x, v.y) for v in path.make_path(e).flattening(0.02)]
    ax.plot(*zip(*p), 'k', lw=1.5)
for n, x, y in holes:
    ax.plot([x - 8, x + 8], [y, y], 'b-.', lw=.5)
    ax.plot([x, x], [y - 8, y + 8], 'b-.', lw=.5)


def dim(p1, p2, off, txt, vert=False):
    ar = dict(arrowstyle='<->', color='r', lw=.8, shrinkA=0, shrinkB=0)
    if vert:
        for p in (p1, p2):
            ax.plot([p[0], off], [p[1]] * 2, 'r', lw=.4)
        ax.annotate('', (off, p1[1]), (off, p2[1]), arrowprops=ar)
        ax.text(off - 1, (p1[1] + p2[1]) / 2, txt, color='r', ha='right', va='center', rotation=90, fontsize=9)
    else:
        for p in (p1, p2):
            ax.plot([p[0]] * 2, [p[1], off], 'r', lw=.4)
        ax.annotate('', (p1[0], off), (p2[0], off), arrowprops=ar)
        ax.text((p1[0] + p2[0]) / 2, off + .8, txt, color='r', ha='center', va='bottom', fontsize=9)


H = {n: (x, y) for n, x, y in holes}
for r, y in ((['L0', 'L1', 'L2', 'L3', 'L4'], -9), (['R0', 'R1', 'R2', 'R3', 'R4'], WID + 7)):
    for i, j in zip(r, r[1:]):
        dim(H[i], H[j], y, '%.1f' % (H[j][0] - H[i][0]))
dim((0, 0), (LEN, 0), -19, 'celkem %.1f' % LEN)
dim((0, 0), (0, WID), -8, '%.1f' % WID, True)
dim(H['L4'], H['R4'], LEN + 9, '%.1f' % (H['R4'][1] - H['L4'][1]), True)
c = [T((0, G.P * i)) for i in (-1, 0, 1, 2)]
for p in c:
    ax.text(*p, 'kanál %.1f × %.1f\nR%.1f' % (q['h'] * K, q['w'] * K, q['w'] * K / 2), ha='center', va='center', fontsize=9)
for i in range(3):
    dim(c[i], c[i + 1], c[0][1] - 9, 'A = %.1f' % a.pitch)
for n, x, y in holes:
    lo = n[0] == 'L'
    ax.text(x, y + (a.hole / 2 + 1 if lo else -a.hole / 2 - 1), n, color='b', ha='center',
            va='bottom' if lo else 'top', fontsize=8)
ax.text(LEN - 13, 13, 'R%.0f' % R_BR, color='r', ha='right', fontsize=9)
ax.text(5.5, 4.5, 'R%.0f' % R_BL, color='r', fontsize=9)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title(a.name + ': příruba svodů, mm. Všech 10 děr ⌀%.1f. Čárkovaně obrys těsnění. '
             'Rozteč A = %.1f je z fotky, NEOVĚŘENÁ (±1,5 %%).' % (a.hole, a.pitch), fontsize=11)
fig.savefig(os.path.join(a.out, a.name + '.png'), bbox_inches='tight')
print('pitch %.2f  size %.1f x %.1f' % (a.pitch, LEN, WID))
for h in holes:
    print('%s  x %.2f  y %.2f' % h)
