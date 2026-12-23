"""Geometry of the exhaust flange: chains of lines and arcs, tangent joins.

Units are "photo units": the port pitch is 94. gen_flange.py scales them to
the real pitch. Frame as in the photo: x right, y down, the origin in the
centre of the first plain port (the one right under the long slot).
A chain runs with the metal (outline) or the opening (slot) on its left, so
a convex arc has s = +1 and a concave one s = -1.
"""
import math

P = 94.0

PAR = dict(
    # ports: a slot w x h with full round ends
    w=29.8, h=53.0,
    # bolt holes: left row on the port axes, right row between the ports
    xl=-30.5, yl=0.35, xr=31.3, yr=34.3, d=10.9, dl=8.5,
    # right hole next to the long slot (R1): under the caliper in the photo;
    # 94.0 mm from R2, measured on the gasket (the photo gave 95.7)
    x6=30.8, y6=-60.71,
    # R4, estimate: the end was bent up in the photo (221.9 as seen there)
    x10=31.0, y10=220.4,
    # top end: left hole L0, right (oblong) hole R0. R0: 94.0 mm from R1,
    # measured on the gasket. L0: about 61.5 mm from L1, measured
    x0=-20.0, y0=-154.92, x9=30.8, y9=-155.72, oblong=1.2,
    # outline, left side
    rl=9.1, sx=-0.4, sy=12.2, rs=21.6, f1=10.0, xw=5.6, f2=10.0,
    # outline, right side
    xe=26.8, xf=39.5, re=11.0, f3=9.5, f4=18.8,
    # top end
    r0=9.4, xs=-17.4, f5=8.5, f6=10.0, xc=30.6, yc=-156.4, rc=8.7, r9=12.2,
    # long slot
    xi=-11.2, yi=-113.5, ai=26.0, fi=6.0, yt=-157.8, rtl=11.5, rtr=6.5,
)


def L(x, y, dx, dy):
    n = math.hypot(dx, dy)
    return ('L', (x, y), (dx / n, dy / n))


def C(x, y, r, s=1):
    return ('C', (x, y), r, s)


def _locus(p, d):
    """Points at the signed distance d to the left of a primitive."""
    if p[0] == 'L':
        (x, y), (ux, uy) = p[1], p[2]
        return ('L', (x - uy * d, y + ux * d), p[2])
    return ('C', p[1], abs(p[2] - p[3] * d), p[3])


def _meet(a, b):
    if a[0] == 'L' and b[0] == 'L':
        (x1, y1), (ux, uy) = a[1], a[2]
        (x2, y2), (vx, vy) = b[1], b[2]
        det = ux * vy - uy * vx
        t = ((x2 - x1) * vy - (y2 - y1) * vx) / det
        return [(x1 + ux * t, y1 + uy * t)]
    if a[0] == 'C' and b[0] == 'L':
        a, b = b, a
    if a[0] == 'L':
        (x, y), (ux, uy) = a[1], a[2]
        cx, cy = b[1]
        t = (cx - x) * ux + (cy - y) * uy
        fx, fy = x + ux * t, y + uy * t
        q = b[2] ** 2 - (fx - cx) ** 2 - (fy - cy) ** 2
        if q < -1e-6:
            raise ValueError('no intersection')
        q = math.sqrt(max(q, 0.0))
        return [(fx + ux * q, fy + uy * q), (fx - ux * q, fy - uy * q)]
    (x1, y1), r1, (x2, y2), r2 = a[1], a[2], b[1], b[2]
    dd = math.hypot(x2 - x1, y2 - y1)
    m = (dd * dd + r1 * r1 - r2 * r2) / (2 * dd)
    q = r1 * r1 - m * m
    if q < -1e-6:
        raise ValueError('no intersection')
    q = math.sqrt(max(q, 0.0))
    ux, uy = (x2 - x1) / dd, (y2 - y1) / dd
    return [(x1 + ux * m - uy * k, y1 + uy * m + ux * k) for k in (q, -q)]


def _foot(p, m):
    """Tangent point of a fillet with the centre m on a primitive."""
    if p[0] == 'L':
        (x, y), (ux, uy) = p[1], p[2]
        t = (m[0] - x) * ux + (m[1] - y) * uy
        return (x + ux * t, y + uy * t)
    (cx, cy), r = p[1], p[2]
    dd = math.hypot(m[0] - cx, m[1] - cy)
    return (cx + (m[0] - cx) * r / dd, cy + (m[1] - cy) * r / dd)


def chain(items):
    """items: [prim, join, prim, join, ...], closed. A join is
    ('X', hint) for a corner or (s, r, hint) for a tangent arc.
    Returns segments (start, end, centre or None, s)."""
    prims, joins = items[0::2], items[1::2]
    n = len(prims)
    ends = []
    for i in range(n):
        a, b, j = prims[i], prims[(i + 1) % n], joins[i]
        hint = j[-1]
        if j[0] == 'X':
            m = min(_meet(a, b), key=lambda q: math.dist(q, hint))
            ends.append((m, m, None, 0))
        else:
            m = min(_meet(_locus(a, j[0] * j[1]), _locus(b, j[0] * j[1])),
                    key=lambda q: math.dist(q, hint))
            ends.append((_foot(a, m), _foot(b, m), m, j[0]))
    out = []
    for i in range(n):
        st, en = ends[i - 1][1], ends[i][0]
        p = prims[i]
        if math.dist(st, en) > 1e-6:
            out.append((st, en, None, 0) if p[0] == 'L'
                       else (st, en, p[1], p[3]))
        a, b, m, s = ends[i]
        if m is not None and math.dist(a, b) > 1e-6:
            out.append((a, b, m, s))
    return out


def sweep(seg):
    """Signed angle of an arc segment."""
    a, b, c, s = seg
    t = math.atan2(b[1] - c[1], b[0] - c[0]) - math.atan2(a[1] - c[1], a[0] - c[0])
    t %= 2 * math.pi
    return t if s > 0 else t - 2 * math.pi


def sample(segs, step=0.25):
    pts = []
    for seg in segs:
        a, b, c, s = seg
        if c is None:
            n = max(1, int(math.dist(a, b) / step))
            pts += [(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n)]
        else:
            r, t = math.dist(a, c), sweep(seg)
            n = max(2, int(abs(t) * r / step))
            a0 = math.atan2(a[1] - c[1], a[0] - c[0])
            pts += [(c[0] + r * math.cos(a0 + t * k / n), c[1] + r * math.sin(a0 + t * k / n)) for k in range(n)]
    return pts


def outline(q):
    g = lambda k: q[k]
    xe, xf, re, f3, xr = g('xe'), g('xf'), g('re'), g('f3'), g('xr')
    # tangent over the two top lugs
    (ax, ay, ar), (bx, by, br) = (g('x0'), g('y0'), g('r0')), (g('xc'), g('yc'), g('rc'))
    dd = math.hypot(bx - ax, by - ay)
    base = math.atan2(by - ay, bx - ax)
    off = math.asin((br - ar) / dd)
    th = base - off                       # direction of the top edge
    nx, ny = math.sin(th), -math.cos(th)  # out of the metal (up)
    top = L(ax + nx * ar, ay + ny * ar, math.cos(th), math.sin(th))
    it = [top, ('X', (bx + nx * br, by + ny * br)),
          C(bx, by, br), ('X', (bx + br, by)),
          L(bx + br, by, 0, 1), ('X', (bx + br, g('y9') + 8)),
          C(g('x9'), g('y9'), g('r9')), (-1, f3, (xe + f3, g('y9') + 18)),
          L(xe, 0, 0, 1)]
    ears = [(g('x6'), g('y6'))] + [(xr, g('yr') + P * k) for k in (0, 1)] + [(g('x10'), g('y10'))]
    for i, (xr, y) in enumerate(ears):
        it += [(-1, f3, (xe + f3, y - 18)), C(xr, y, re), ('X', (xf, y - 8)),
               L(xf, y, 0, 1), ('X', (xf, y + 8)), C(xr, y, re)]
        if i < 3:
            it += [(-1, f3, (xe + f3, y + 18)), L(xe, y, 0, 1)]
    it += [(-1, g('f4'), (8, 188 + g('sy') + g('rs') + g('f4')))]
    rl, sx, sy, rs, f1, f2, xw = (g(k) for k in ('rl', 'sx', 'sy', 'rs', 'f1', 'f2', 'xw'))
    for i in (2, 1, 0, -1):
        y = P * i
        it += [C(sx, y + sy, rs), (-1, f1, (-30, y + 20)),
               C(g('xl'), y + g('yl'), rl), (-1, f1, (-30, y - 20)),
               C(sx, y - sy, rs)]
        if i > -1:
            it += [(-1, f2, (xw - f2, y - 40)), L(xw, y, 0, -1), (-1, f2, (xw - f2, y - 54))]
    it += [(-1, g('f6'), (g('xs') - g('f6'), -P - 32)), L(g('xs'), 0, 0, -1),
           (-1, g('f5'), (g('xs') - g('f5'), g('y0') + 16)),
           C(ax, ay, ar), ('X', (ax + nx * ar, ay + ny * ar))]
    return chain(it)


def slot(q):
    """Long opening: port no. 4 with its extension."""
    w, h = q['w'] / 2, q['h'] / 2
    y = -P
    a = math.radians(q['ai'])
    xm = (q['xi'] - w) / 2
    return chain([
        L(w, 0, 0, 1), ('X', (w, y + h - w)),
        C(0, y + h - w, w), ('X', (-w, y + h - w)),
        L(-w, 0, 0, -1), (1, q['fi'], (0, q['yi'] + 6)),
        L(xm, q['yi'], math.sin(a), -math.cos(a)), (-1, q['fi'], (q['xi'] - q['fi'], q['yi'] - 6)),
        L(q['xi'], 0, 0, -1), (1, q['rtl'], (q['xi'] + q['rtl'], q['yt'] + q['rtl'])),
        L(0, q['yt'], 1, 0), (1, q['rtr'], (w - q['rtr'], q['yt'] + q['rtr'])),
    ])


def port(q, i):
    w, h, y = q['w'] / 2, q['h'] / 2, P * i
    return chain([L(w, 0, 0, 1), ('X', (w, y + h - w)), C(0, y + h - w, w), ('X', (-w, y + h - w)),
                  L(-w, 0, 0, -1), ('X', (-w, y - h + w)), C(0, y - h + w, w), ('X', (w, y - h + w))])


def holes(q):
    """(name, x, y, d, extra length along y)"""
    o = [('L0', q['x0'], q['y0'], q['d'], 0)]
    o += [('L%d' % (i + 2), q['xl'], q['yl'] + P * i, q['d'], 0) for i in (-1, 0, 1, 2)]
    o += [('R0', q['x9'], q['y9'], q['dl'], q['oblong'])]
    o += [('R1', q['x6'], q['y6'], q['d'], 0)]
    o += [('R%d' % (i + 2), q['xr'], q['yr'] + P * i, q['dl'] if i == 1 else q['d'], 0) for i in (0, 1)]
    o += [('R4', q['x10'], q['y10'], q['d'], 0)]
    return o
