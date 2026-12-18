"""Plates by periodic packing: many units of one outline on a square bed.

The units of a plate are one outline, turned but never mirrored (a mirrored
unit would not lock with the others). The search, in three parts:

1. Turns worth trying: the turns that lay an edge of a copy against an edge
   of the unit (edges antiparallel). For the 120 degree pyramid unit, whose
   outline is eight triangles of a triangular grid, these are the multiples
   of 60 degrees; for a square, none but 0.
2. Periodic packings: a motif (one unit, or two or three units at those turns
   pushed against each other from many directions) repeated along two
   vectors, each found by pushing a copy of the motif (or of a row of motifs)
   against the first until it is `gap` away. The densest are kept.
3. Windows: each packing is laid over the bed's usable square at many turns
   and offsets; the units wholly inside are counted. The window with the
   most units wins, then the one whose farthest point is nearest the centre.

    from packing import most_units
    count, placed = most_units(local, bed, margin, gap)   # placed: [(x, y, degrees)]
"""
import math

import numpy as np

from make_plates import clear, place, rot, symmetry


# ------------------------------------------------------------------ contacts
def contact(A, B, u, gap, step=1.5):
    """Push the polygons B in along -u (they start beyond A on the +u side)
    until they are gap away from A; returns t, B's shift along u."""
    XA, XB = np.vstack(A), np.vstack(B)
    t_free = float((XA @ u).max() - (XB @ u).min() + gap + 0.5)
    ok = lambda t: all(clear(Q + u * t, P, gap) for Q in B for P in A)
    t = t_free
    reach = t_free + float(np.ptp(XB @ u)) + float(np.ptp(XA @ u))
    while t > t_free - reach:
        t -= step
        if not ok(t):
            break
        t_free = t
    else:
        return None                      # B passes A without touching: no contact this way
    lo, hi = t, t_free
    for _ in range(12):
        mid = (lo + hi) / 2
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return hi


def unit(deg):
    r = math.radians(deg)
    return np.array([math.cos(r), math.sin(r)])


def edge_angles(P):
    d = np.roll(P, -1, 0) - P
    return np.degrees(np.arctan2(d[:, 1], d[:, 0])) % 360


def turns(local, most=8):
    """Turns (degrees, modulo the outline's own symmetry) that lay an edge of
    a copy against an edge of the unit, the best supported first."""
    sym = symmetry(local)
    E = edge_angles(local)
    L = np.linalg.norm(np.roll(local, -1, 0) - local, axis=1)
    score = {}
    for a, la in zip(E, L):
        for b, lb in zip(E, L):
            r = round(((a - b + 180) % sym) * 2) / 2 % sym
            score[r] = score.get(r, 0.0) + min(la, lb)
    order = sorted(score, key=lambda r: -score[r])
    return [r for r in order if r != 0][:most]


def hull_area(X):
    P = sorted(map(tuple, np.round(X, 9)))

    def half(pts):
        h = []
        for p in pts:
            while len(h) >= 2 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1])
                                   - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h
    H = np.array(half(P)[:-1] + half(P[::-1])[:-1])
    x, y = H[:, 0], H[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def motifs(local, gap, dir_step=15, keep=4):
    """One unit, and tight groups of two and three units at the useful turns:
    [(placements)]."""
    out = [[(0.0, 0.0, 0.0)]]
    base = [place(local, 0, 0, 0)]
    pairs = []
    for r in turns(local):
        cand = []
        Pr = place(local, 0, 0, r)
        for phi in np.arange(0, 360, dir_step):
            u = unit(phi)
            t = contact(base, [Pr], u, gap)
            if t is None:
                continue
            pl = [(0.0, 0.0, 0.0), (float(u[0] * t), float(u[1] * t), float(r))]
            cand.append((hull_area(np.vstack([place(local, *p) for p in pl])), pl))
        cand.sort(key=lambda c: c[0])
        pairs += cand[:keep]
    pairs.sort(key=lambda c: c[0])
    out += [pl for _, pl in pairs]
    # threes: a third unit pushed against the best pairs
    threes = []
    for _, pl in pairs[:3]:
        group = [place(local, *p) for p in pl]
        for r in [0.0] + turns(local):
            Pr = place(local, 0, 0, r)
            for phi in np.arange(0, 360, dir_step * 2):
                u = unit(phi)
                t = contact(group, [Pr], u, gap)
                if t is None:
                    continue
                p3 = pl + [(float(u[0] * t), float(u[1] * t), float(r))]
                threes.append((hull_area(np.vstack([place(local, *p) for p in p3])), p3))
    threes.sort(key=lambda c: c[0])
    out += [pl for _, pl in threes[:keep]]
    return out


# ------------------------------------------------------------------ lattices
def lattices(local, motif, gap, offsets=10):
    """Periodic packings of a motif: [(density, motif, v1, v2)], densest first."""
    M = [place(local, *p) for p in motif]
    area_unit = polygon_area(local)
    dirs = sorted({round(a % 180, 1) for P in M for a in edge_angles(P)} | set(np.arange(0, 180, 15.0)))
    out = []
    for d1 in dirs:
        u1 = unit(d1)
        t1 = contact(M, M, u1, gap)
        if t1 is None or t1 <= 0:
            continue
        v1 = u1 * t1
        w = unit(d1 + 90)
        rowB = lambda f: [Q + v1 * (i + f) for i in range(-3, 4) for Q in M]
        for f in np.arange(0, 1, 1 / offsets):
            t2 = contact(M, rowB(f), w, gap)
            if t2 is None or t2 <= 0:
                continue
            v2 = v1 * f + w * t2
            cell = abs(v1[0] * v2[1] - v1[1] * v2[0])
            out.append((len(motif) * area_unit / cell, motif, v1, v2))
    out.sort(key=lambda c: -c[0])
    return out


def polygon_area(P):
    x, y = P[:, 0], P[:, 1]
    return 0.5 * abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1)))


def packings(local, gap, keep=8):
    """The densest periodic packings over all motifs (distinct densities)."""
    allp = []
    for motif in motifs(local, gap):
        allp += lattices(local, motif, gap)[:3]
    allp.sort(key=lambda c: -c[0])
    out = []
    for p in allp:
        if all(abs(p[0] - q[0]) > 1e-4 for q in out):
            out.append(p)
        if len(out) == keep:
            break
    return out


# ------------------------------------------------------------------ windows
def windows(local, pack, bed, margin, psi_step=2.0, offsets=10):
    """Lay a periodic packing over the usable square: the most units wholly
    inside, then the smallest farthest distance from the centre.
    Returns (count, radius, placements)."""
    _, motif, v1, v2 = pack
    lo, hi = margin, bed - margin
    mid = bed / 2
    k = len(local)
    M = np.array([place(local, *p) for p in motif])                 # (m, k, 2)
    span = (hi - lo) * math.sqrt(2) / 2 + np.ptp(local, 0).max()
    Bm = np.array([v1, v2]).T
    inv = np.linalg.inv(Bm)
    # lattice indices that can reach the square around the centre
    corners = np.array([[sx, sy] for sx in (-span, span) for sy in (-span, span)])
    ij = corners @ inv.T
    i0, i1 = int(math.floor(ij[:, 0].min())) - 1, int(math.ceil(ij[:, 0].max())) + 1
    j0, j1 = int(math.floor(ij[:, 1].min())) - 1, int(math.ceil(ij[:, 1].max())) + 1
    I, J = np.meshgrid(np.arange(i0, i1 + 1), np.arange(j0, j1 + 1))
    L = np.stack([I.ravel(), J.ravel()], 1) @ Bm.T                  # lattice points (N, 2)
    pts = (L[:, None, None, :] + M[None]).reshape(-1, k, 2)          # (N*m, k, 2)
    which = np.repeat(np.arange(len(L)), len(motif))
    mi = np.tile(np.arange(len(motif)), len(L))
    best = None
    for psi in np.arange(0, 360, psi_step):
        R = rot(psi)
        P = pts @ R.T
        for a in np.arange(0, 1, 1 / offsets):
            for b in np.arange(0, 1, 1 / offsets):
                off = R @ (v1 * a + v2 * b)
                Q = P + off + mid
                ins = ((Q >= lo - 1e-9) & (Q <= hi + 1e-9)).all(axis=(1, 2))
                n = int(ins.sum())
                if n == 0 or (best is not None and n < best[0]):
                    continue
                rad = float(np.linalg.norm(Q[ins] - mid, axis=2).max())
                if best is None or n > best[0] or rad < best[1] - 1e-9:
                    sel = np.nonzero(ins)[0]
                    placed = []
                    for s in sel:
                        x0, y0, a0 = motif[mi[s]]
                        c = R @ (L[which[s]] + np.array([x0, y0]) + v1 * a + v2 * b) + mid
                        placed.append((float(c[0]), float(c[1]), float((a0 + psi) % 360)))
                    best = (n, rad, placed)
    return best


def most_units(local, bed, margin, gap, packs=None):
    """The most units of outline local that fit the bed's usable square, as
    (count, radius, placements); packs: precomputed packings(local, gap)."""
    packs = packs if packs is not None else packings(local, gap)
    best = None
    for pack in packs:
        w = windows(local, pack, bed, margin)
        if w and (best is None or w[0] > best[0] or (w[0] == best[0] and w[1] < best[1])):
            best = w
    return best


# ------------------------------------------------------------------ raster nesting
RES = 0.5                                   # mm per pixel
HALF = RES * math.sqrt(2) / 2               # a point lies within HALF of its pixel's centre


def near_mask(P, xs, ys, d):
    """Pixels (centres xs, ys) inside polygon P or within d of its outline."""
    X, Y = np.meshgrid(xs, ys)
    pts = np.stack([X.ravel(), Y.ravel()], 1)
    A, B = P, np.roll(P, -1, 0)
    e = B - A
    L = (e * e).sum(1)
    t = np.clip(((pts[:, None, :] - A[None]) * e[None]).sum(2) / L[None], 0, 1)
    dist = np.linalg.norm(pts[:, None, :] - (A[None] + t[..., None] * e[None]), axis=2).min(1)
    # inside: crossing number
    x, y = pts[:, 0:1], pts[:, 1:2]
    y1, y2 = A[None, :, 1], B[None, :, 1]
    x1, x2 = A[None, :, 0], B[None, :, 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        cross = ((y1 > y) != (y2 > y)) & (x < x1 + (y - y1) * (x2 - x1) / (y2 - y1))
    inside = cross.sum(1) % 2 == 1
    return (inside | (dist <= d)).reshape(X.shape)


class Raster:
    """The bed's usable square as pixels, with the units placed so far grown
    by the gap; finds every position where one more unit fits."""

    def __init__(self, local, bed, margin, gap, angles):
        self.local, self.bed, self.margin, self.gap = local, bed, margin, gap
        self.n = int(round((bed - 2 * margin) / RES))
        self.grid = np.zeros((self.n, self.n), bool)
        self.centres = margin + (np.arange(self.n) + 0.5) * RES
        self.placed, self.polys = [], []
        self.kernels = {}
        self._G = None
        r = np.linalg.norm(local, axis=1).max() + RES
        m = int(math.ceil(r / RES)) + 1
        self.size = self.n + 2 * m + 1
        for a in angles:
            P = place(local, 0, 0, a)
            off = np.arange(-m, m + 1) * RES
            k = near_mask(P, off, off, HALF)
            rows, cols = np.nonzero(k)
            k = k[rows.min():rows.max() + 1, cols.min():cols.max() + 1]
            ref = (m - rows.min(), m - cols.min())           # the unit's origin, in kernel pixels
            K = np.fft.rfft2(k.astype(float), s=(self.size, self.size))
            self.kernels[a] = (k, ref, np.conj(K))

    def add(self, x, y, a):
        P = place(self.local, x, y, a)
        self.placed.append((x, y, a))
        self.polys.append(P)
        d = self.gap + HALF
        lo = np.clip(((P.min(0) - d - self.margin) / RES).astype(int) - 1, 0, self.n)
        hi = np.clip(((P.max(0) + d - self.margin) / RES).astype(int) + 2, 0, self.n)
        sub = near_mask(P, self.centres[lo[0]:hi[0]], self.centres[lo[1]:hi[1]], d)
        self.grid[lo[1]:hi[1], lo[0]:hi[0]] |= sub
        self._G = None

    def free(self, a):
        """Positions (x, y) of the unit's origin, turned by a, that fit."""
        k, (ry, rx), Kc = self.kernels[a]
        h, w = k.shape
        if h > self.n or w > self.n:
            return np.zeros((0, 2))
        if self._G is None:
            self._G = np.fft.rfft2(self.grid.astype(float), s=(self.size, self.size))
        C = np.fft.irfft2(self._G * Kc, s=(self.size, self.size))[: self.n - h + 1, : self.n - w + 1]
        dy, dx = np.nonzero(C < 0.5)
        return np.stack([self.centres[dx + rx], self.centres[dy + ry]], 1)

    def fits(self, x, y, a):
        """Exact check: inside the usable square and gap away from every unit."""
        P = place(self.local, x, y, a)
        lo, hi = self.margin, self.bed - self.margin
        if (P < lo - 1e-9).any() or (P > hi + 1e-9).any():
            return False
        return all(clear(P, Q, self.gap) for Q in self.polys)


def fill(local, bed, margin, gap, angles, seed=(), rule=("gravity", 270.0), most=None):
    """Add units one at a time where they fit, by a rule: ("gravity", degrees)
    puts each unit as far as it goes that way (then sideways); ("centre",)
    as close to the bed's centre as it goes. Returns the placements."""
    R = Raster(local, bed, margin, gap, angles)
    for p in seed:
        R.add(*p)
    mid = np.array([bed / 2, bed / 2])
    if rule[0] == "gravity":
        # how far the unit reaches against gravity (lowest top first), then sideways
        g, side = unit(rule[1]), unit(rule[1] + 90)
        score = lambda X, V: (-(X @ g) + (-(V @ g)).max()) * 1000 + (-(X @ side) + (-(V @ side)).max())
    else:
        c = mid if rule[0] == "centre" else np.array(rule[1:3])
        # how far the unit reaches from the point
        score = lambda X, V: np.linalg.norm(X[:, None, :] + V[None] - c, axis=2).max(1)
    while most is None or len(R.placed) < most:
        best = None
        for a in angles:
            X = R.free(a)
            if len(X) == 0:
                continue
            s = score(X, place(local, 0, 0, a))
            for k in np.argsort(s)[:5]:
                if best is not None and s[k] >= best[0]:
                    break
                if R.fits(X[k, 0], X[k, 1], a):
                    best = (s[k], float(X[k, 0]), float(X[k, 1]), float(a))
                    break
        if best is None:
            break
        R.add(*best[1:])
    return R.placed


def angle_set(local, step=15.0):
    sym = symmetry(local)
    return sorted({round(a % sym, 1) for a in [0.0] + turns(local) + list(np.arange(0, sym, step))})


def nest_most(local, bed, margin, gap, most=None, packs=None, iters=120, log=None):
    """The most units that fit (periodic windows, then filled by raster nesting
    from them and from scratch). Returns (count, placements)."""
    angles = angle_set(local)
    runs = []
    w = most_units(local, bed, margin, gap, packs)
    seeds = [list(w[2])] if w else []
    rules = [("gravity", g) for g in range(0, 360, 45)] + [("centre",)]
    for seed in seeds:
        if most is not None and len(seed) >= most:
            seed = sorted(seed, key=lambda p: np.hypot(p[0] - bed / 2, p[1] - bed / 2))[:most]
            runs.append(seed)
            continue
        runs.append(fill(local, bed, margin, gap, angles, seed, ("centre",), most))
    for rule in rules:
        runs.append(fill(local, bed, margin, gap, angles, (), rule, most))
    best = max(runs, key=len)
    best = improve(local, bed, margin, gap, angles, best, iters=iters, most=most, log=log)
    return len(best), best


def refill(local, bed, margin, gap, angles, placed, rng, most=None):
    """Ruin and refill: take out the units in a random patch of the plate and
    fill it again towards a random point (as many as now fit)."""
    lo, hi = margin, bed - margin
    c = rng.uniform(lo, hi, 2)
    r = rng.uniform(0.6, 1.4) * np.ptp(local, 0).max()
    keep = [p for p in placed if math.hypot(p[0] - c[0], p[1] - c[1]) > r]
    if rng.random() < 0.5:
        rule = ("point", float(c[0]), float(c[1]))
    else:
        rule = ("gravity", float(rng.choice(np.arange(0, 360, 45))))
    return fill(local, bed, margin, gap, angles, keep, rule, most)


def improve(local, bed, margin, gap, angles, placed, iters=120, seed=0, most=None, log=None):
    """Large-neighbourhood search: refill patches, keep any layout with as many
    units or more; stop at `most`."""
    rng = np.random.default_rng(seed)
    best = list(placed)
    cur = list(placed)
    for it in range(iters):
        if most is not None and len(best) >= most:
            break
        new = refill(local, bed, margin, gap, angles, cur, rng, most)
        if len(new) >= len(cur):
            cur = new
        if len(cur) > len(best):
            best = list(cur)
            if log:
                log(f"    search: {len(best)} units after {it + 1} refills")
    return best
