"""Exhaust flange on the bolt and port pattern of the gasket: DXF for the
laser and a dimensioned picture. Needs ezdxf and matplotlib.

    python gen_flange.py [--pitch 93.0] [--hole 10.8] [--wall 6.0]

--pitch is the real port pitch in mm (centre to centre of two neighbouring
ports). It scales the whole pattern; 93.0 is verified on paper.
--hole and --wall (metal around a hole, at least) are real mm, not scaled.

The flange is a full plate: no cut-outs between the bolts, ten equal holes,
four equal ports. The top edge is flush with the flats of the gasket's ears, so
--wall does not hold there. The EGR extension of the gasket's long slot stays solid.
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
ap.add_argument('--name', default='Z20LET')
ap.add_argument('--out', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out'))
a = ap.parse_args()
K = a.pitch / G.P
q = G.PAR
M = a.hole / 2 + a.wall
R_BL, R_BR = 15.0, 42.0         # bottom corners, left and right
R_TL, R_TR = 10.0, 5.0          # top corners
REV = 'díry a kanály ověřené na papíře'
EST = ()                        # holes not verified yet, marked in the prints

# The photo turned by 90 degrees: the length along X, the EGR end on the
# left; the origin in the bottom left corner of the plate.
raw = [(n, y * K, x * K) for n, x, y, d, e in G.holes(q)]
OX = min(x for _, x, _ in raw) - M
OY = min(y for _, _, y in raw) - M
holes = [(n, x - OX, y - OY) for n, x, y in raw]
LEN = max(x for _, x, _ in holes) + M
WID = q['xf'] * K - OY          # flush with the flats over the top holes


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
plate = [(R_BL, 0, 0), (LEN - R_BR, 0, B), (LEN, R_BR, 0), (LEN, WID - R_TR, B),
         (LEN - R_TR, WID, 0), (R_TL, WID, B), (0, WID - R_TL, 0), (0, R_BL, B)]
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
    ax.text(x, y + (a.hole / 2 + 1 if lo else -a.hole / 2 - 1), n + (' ?' if n in EST else ''), color='b', ha='center',
            va='bottom' if lo else 'top', fontsize=8)
ax.text(LEN - 13, 13, 'R%.0f' % R_BR, color='r', ha='right', fontsize=9)
ax.text(5.5, 4.5, 'R%.0f' % R_BL, color='r', fontsize=9)
ax.text(-1, WID + 1, 'R%.0f' % R_TL, color='r', ha='right', fontsize=9)
ax.text(LEN + 1, WID + 1, 'R%.0f' % R_TR, color='r', fontsize=9)
ax.set_aspect('equal'); ax.axis('off')
ax.set_title(a.name + ': příruba svodů, mm. Všech 10 děr ⌀%.1f. Čárkovaně obrys těsnění. '
             'Rozteč A = %.1f, %s.' % (a.hole, a.pitch, REV), fontsize=11)
fig.savefig(os.path.join(a.out, a.name + '.png'), bbox_inches='tight')
print('pitch %.2f  size %.1f x %.1f' % (a.pitch, LEN, WID))
for h in holes:
    print('%s  x %.2f  y %.2f' % h)

# ---- 1:1 paper check: two A4 pages, joined between ports 2 and 3 ----
from matplotlib.backends.backend_pdf import PdfPages

plt.rcParams['pdf.fonttype'] = 42
PW, PH, LAP = 297.0, 210.0, 10.0
JOIN = (c[1][0] + c[2][0]) / 2
YB = 62.0                       # bottom of the plate on the paper


def page(pdf, no, x0, x1):
    fg = plt.figure(figsize=(PW / 25.4, PH / 25.4))
    bg = fg.add_axes([0, 0, 1, 1]); bg.set_xlim(0, PW); bg.set_ylim(0, PH); bg.axis('off')
    left = (PW - (x1 - x0)) / 2
    y0, y1 = -4.0, WID + 4.0
    dr = fg.add_axes([left / PW, (YB + y0) / PH, (x1 - x0) / PW, (y1 - y0) / PH])
    dr.set_xlim(x0, x1); dr.set_ylim(y0, y1); dr.axis('off')
    for s in (G.outline(q), G.slot(q)):
        p = [T(z) for z in G.sample(s, 0.1)]
        dr.plot(*zip(*(p + p[:1])), color='0.55', lw=.5, ls=(0, (6, 4)))
    for e in ezdxf.readfile(os.path.join(a.out, a.name + '.dxf')).modelspace():
        p = [(v.x, v.y) for v in path.make_path(e).flattening(0.01)]
        dr.plot(*zip(*p), 'k', lw=.7)
    for n, x, y in holes:
        dr.plot([x - 8, x + 8], [y, y], 'b', lw=.3); dr.plot([x, x], [y - 8, y + 8], 'b', lw=.3)
        if x0 + 5 < x < x1 - 5:
            dr.text(x + 6.5, y + 4, n + (' ?' if n in EST else ''), color='b', fontsize=8)
    dr.plot([JOIN, JOIN], [y0, y1], 'r', lw=.5)
    for y in (12.0, WID - 12.0):
        dr.plot([JOIN - 6, JOIN + 6], [y, y], 'r', lw=.5)
        dr.add_patch(plt.Circle((JOIN, y), 3, fill=False, ec='r', lw=.5))
    # scale check
    bx, by = 60.0, 22.0
    bg.plot([bx, bx + 100], [by, by], 'k', lw=.7)
    for t in range(0, 101, 10):
        bg.plot([bx + t] * 2, [by, by + (4 if t % 50 == 0 else 2)], 'k', lw=.7)
    bg.text(bx + 50, by - 5, 'kontrola tisku: přesně 100 mm', ha='center', fontsize=9)
    bg.plot([20, 20], [by, by + 100], 'k', lw=.7)
    for t in range(0, 101, 10):
        bg.plot([20, 20 + (4 if t % 50 == 0 else 2)], [by + t] * 2, 'k', lw=.7)
    bg.text(16, by + 50, '100 mm', rotation=90, va='center', ha='center', fontsize=9)
    bg.text(PW / 2, PH - 18, '%s, příruba svodů 1:1, %s, list %d ze 2' % (a.name, REV, no), ha='center', fontsize=13)
    bg.text(PW / 2, PH - 26, 'Tisknout na šířku, skutečná velikost (100 %), ne „přizpůsobit stránce“.',
            ha='center', fontsize=10)
    bg.text(PW / 2, PH - 33, ('Odstřihnout podél červené čáry a přiložit na list 1, kroužky na sebe.' if no == 2
                              else 'Červená čára je spoj, list 2 se přiloží sem.')
            + ' Čárkovaně obrys těsnění.', ha='center', fontsize=10)
    pdf.savefig(fg); plt.close(fg)


with PdfPages(os.path.join(a.out, a.name + '-A4.pdf')) as pdf:
    page(pdf, 1, -1.0, JOIN + LAP)
    page(pdf, 2, JOIN - LAP, LEN + 1.0)
print('A4 join at x = %.2f' % JOIN)
