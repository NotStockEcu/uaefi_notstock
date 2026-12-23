"""Downpipe flange for the HX27 turbine outlet: DXF for the laser, a
dimensioned picture and a 1:1 paper check on one A4. Needs ezdxf, matplotlib.

    python gen_hx27.py [--od 76.2] [--width 45] [--gap 0.3] [--hole 9.0] [--scale 1.0]

The opening takes a round tube of the outer diameter --od pressed to an oval
with flat sides, --width wide; the circumference stays that of the tube. --gap
is the clearance per side. --scale corrects the photo scale (measured / drawn).

Frame of the pattern (mm): as seen from the downpipe, x right, y down.
"""
import argparse
import math
import os
import sys

import ezdxf
from ezdxf import path, units

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'exhaust-flange', 'cad'))
from flange_geom import C, L, chain, sweep  # lines and arcs with tangent joins

ap = argparse.ArgumentParser()
ap.add_argument('--od', type=float, default=76.2)
ap.add_argument('--width', type=float, default=45.0)
ap.add_argument('--gap', type=float, default=0.3)
ap.add_argument('--hole', type=float, default=9.0)
ap.add_argument('--scale', type=float, default=1.0)
ap.add_argument('--name', default='HX27-downpipe')
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
a = ap.parse_args()
K = a.scale
REV = 'zkouška 1, měřítko z fotky NEOVĚŘENÉ'

# M8 threads in the turbine housing, from three photos
BOLT = dict(A=(-57.75, -12.75), B=(14.15, -28.8), C=(66.2, 25.93), D=(-8.35, 45.17))
EAR = dict(A=9.6, B=10.5, C=10.5, D=10.5)
# opening in the casting and the wastegate flap, as seen in the photos
CAST = [(-46.6, 28), (-46.6, 2), (-45.6, -4), (-43, -8.8), (-38.5, -12.8), (-33, -15.4), (-27, -16.3), (-14, -16.6),
        (0, -17), (6, -15.6), (14, -13.3), (22, -11.6), (30, -10), (36, -7.4), (41, -3.2), (45, 2.4), (47.6, 8.6),
        (48.6, 15), (47.9, 21.3), (45.8, 26.4), (42.6, 31), (38, 34.9), (32, 37.6), (25, 38.4), (18, 37.3),
        (10, 34), (3, 31), (-4, 28.6), (-10, 28.2), (-15, 29.4), (-20, 32.8), (-23, 33.8), (-32, 34.3),
        (-41, 34.7), (-44.5, 33.4), (-46.2, 31)]
FLAP = (-25.4, 5.2, 16.5)
WHEEL = (19.6, 15.5, 18.6)

# ---- the oval ----
OVAL_C, TILT = (1.0, 10.0), math.radians(3.3)     # centre, right end down
OW = a.width
OL = OW + math.pi * (a.od - OW) / 2              # same circumference as the tube


def stadium(w, l):
    r, h = w / 2, (l - w) / 2
    c, s = math.cos(TILT), math.sin(TILT)
    t = lambda x, y: (OVAL_C[0] * K + x * c - y * s, OVAL_C[1] * K + x * s + y * c)
    return [(t(-h, -r), t(h, -r), None, 0), (t(h, -r), t(h, r), t(h, 0), 1),
            (t(h, r), t(-h, r), None, 0), (t(-h, r), t(-h, -r), t(-h, 0), 1)]


def outline():
    b = {n: (x * K, y * K) for n, (x, y) in BOLT.items()}
    k = lambda *p: tuple(v * K for v in p)
    (ax, ay), (bx, by), (cx, cy), (dx, dy) = (b[n] for n in 'ABCD')
    ax, ay = ax + 0.35, ay - 0.65        # ear A as on the casting: 6 mm of land at the top, free of the rod
    top, left, bot = ay - EAR['A'], -53.0 * K, 42.3 * K
    big = k(24, 15)
    return chain([
        L(0, top, 1, 0), (-1, 6, (bx - 14, top - 6)),
        C(bx, by, EAR['B']), (-1, 8, k(32, -27)),
        C(*big, 35 * K), (-1, 8, k(66.5, 7.4)),
        C(cx, cy, EAR['C']), (-1, 10, k(57, 45)),
        C(*big, 33.5 * K), (-1, 10, k(10, 56)),
        C(dx, dy, EAR['D']), (-1, 8, k(-26, 50)),
        L(0, bot, -1, 0), (1, 8, (left + 8, bot - 8)),
        L(left, 0, 0, -1), (-1, 5, (left - 5, ay + 14)),
        C(ax, ay, EAR['A']), ('X', (ax, top))])


shapes = [outline(), stadium(OW + 2 * a.gap, OL + 2 * a.gap)]


def poly(segs):
    return [(s[0][0], -s[0][1], 0.0 if s[2] is None else -math.tan(sweep(s) / 4)) for s in segs]


doc = ezdxf.new('R2000')
doc.units = units.MM
doc.header['$MEASUREMENT'] = 1
doc.layers.add('CUT', color=7)
ms = doc.modelspace()
at = {'layer': 'CUT'}
for s in shapes:
    ms.add_lwpolyline(poly(s), format='xyb', close=True, dxfattribs=at)
bolts = {n: (x * K, -y * K) for n, (x, y) in BOLT.items()}
for p in bolts.values():
    ms.add_circle(p, a.hole / 2, dxfattribs=at)
os.makedirs(a.out, exist_ok=True)
DXF = os.path.join(a.out, a.name + '.dxf')
doc.saveas(DXF)

# ---- drawings, from the saved DXF ----
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['pdf.fonttype'] = 42
curves = [[(v.x, v.y) for v in path.make_path(e).flattening(0.01)] for e in ezdxf.readfile(DXF).modelspace()]
X0, X1 = min(p[0] for p in curves[0]), max(p[0] for p in curves[0])
Y0, Y1 = min(p[1] for p in curves[0]), max(p[1] for p in curves[0])


def base(ax, lw):
    ax.plot(*zip(*[(x * K, -y * K) for x, y in CAST + CAST[:1]]), color='0.55', lw=lw * .7, ls=(0, (6, 4)))
    for x, y, r in (FLAP, WHEEL):
        ax.add_patch(plt.Circle((x * K, -y * K), r * K, fill=False, ec='0.7', lw=lw * .6, ls=(0, (2, 3))))
    for c in curves:
        ax.plot(*zip(*c), 'k', lw=lw)
    for n, (x, y) in bolts.items():
        ax.plot([x - 7, x + 7], [y, y], 'b', lw=.3)
        ax.plot([x, x], [y - 7, y + 7], 'b', lw=.3)


fig, ax = plt.subplots(figsize=(13, 9.5), dpi=130)
base(ax, 1.5)
P = [(i, j) for i, j in ('AB', 'BC', 'CD', 'DA', 'AC', 'BD')]
for i, j in P:
    (x1, y1), (x2, y2) = bolts[i], bolts[j]
    d = math.dist(bolts[i], bolts[j])
    ax.plot([x1, x2], [y1, y2], 'r-', lw=.5)
    an = math.degrees(math.atan2(y2 - y1, x2 - x1))
    an = an - 180 if an > 90 else an + 180 if an <= -90 else an
    t = .33 if i + j in ('AC', 'BD') else .5
    ax.text(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, '%s–%s %.1f' % (i, j, d), color='r', fontsize=10, rotation=an,
            ha='center', va='center', bbox=dict(fc='w', ec='none', pad=1))
for n, (x, y) in bolts.items():
    ax.text(x + 5.5, y + 5, n, color='b', fontsize=12, weight='bold')
ax.text(OVAL_C[0] * K + 3, -OVAL_C[1] * K - 9, 'ovál trubky %.1f × %.1f\nvýřez %.1f × %.1f' % (OL, OW, OL + 2 * a.gap, OW + 2 * a.gap),
        ha='left', va='center', fontsize=10, bbox=dict(fc='w', ec='none', pad=1))
ax.text(FLAP[0] * K, -FLAP[1] * K - 9, 'klapka WG', color='0.45', ha='center', fontsize=9)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title('%s: příruba na výstup turbíny, mm. Díry 4× ⌀%.1f (M8). Celkem %.1f × %.1f.\n'
             'Pohled od svodu na turbo. Čárkovaně otvor v odlitku. %s.' % (a.name, a.hole, X1 - X0, Y1 - Y0, REV), fontsize=11)
fig.savefig(os.path.join(a.out, a.name + '.png'), bbox_inches='tight')

PW, PH = 297.0, 210.0
fg = plt.figure(figsize=(PW / 25.4, PH / 25.4))
bg = fg.add_axes([0, 0, 1, 1]); bg.axis('off')
ox, oy = PW / 2 - (X0 + X1) / 2, 108 - (Y0 + Y1) / 2
bg.set_xlim(-ox, PW - ox); bg.set_ylim(-oy, PH - oy)
base(bg, .7)
for n, (x, y) in bolts.items():
    bg.text(x + 5, y + 4.5, n, color='b', fontsize=9)
tx = lambda x, y, s, **k: bg.text(x - ox, y - oy, s, **k)
ln = lambda x, y: bg.plot([v - ox for v in x], [v - oy for v in y], 'k', lw=.7)
ln([98, 198], [20, 20]); ln([22, 22], [55, 155])
for t in range(0, 101, 10):
    e = 4 if t % 50 == 0 else 2
    ln([98 + t] * 2, [20, 20 + e]); ln([22, 22 + e], [55 + t] * 2)
tx(148, 14, 'kontrola tisku: přesně 100 mm', ha='center', fontsize=9)
tx(18, 105, '100 mm', rotation=90, ha='center', va='center', fontsize=9)
tx(PW / 2, PH - 16, '%s 1:1, %s' % (a.name, REV), ha='center', fontsize=12)
tx(PW / 2, PH - 23, 'Tisknout na šířku, skutečná velikost (100 %). Pohled od svodu na turbo. '
   'Čárkovaně otvor v odlitku, tečkovaně klapka a kolo.', ha='center', fontsize=9)
fg.savefig(os.path.join(a.out, a.name + '-A4.pdf'))

print('tube %.1f -> oval %.1f x %.1f, circumference %.1f, area kept %.0f %%' % (
    a.od, OL, OW, 2 * (OL - OW) + math.pi * OW, 100 * (OW * (OL - OW) + math.pi * OW ** 2 / 4) / (math.pi * a.od ** 2 / 4)))
print('size %.1f x %.1f' % (X1 - X0, Y1 - Y0))
