#!/usr/bin/env python3
"""Does an assembled modular model stay in place?

    python3 tools/holds.py                          # every design, on its usual solids
    python3 tools/holds.py pyramid-unit cube        # one design on one solid
    python3 tools/holds.py snap-tiles icosahedron --friction 0.2
    python3 tools/holds.py snap-tiles --thick       # the 0.3 + 0.2 mm version

Three questions, in this order:

1. FIT. Is there room for the folds and for what slides into them? A fold round
   k layers of a sheet needs a hinge pi x (hinge + groove + layers) wide; and
   the tongues under one tile must not meet each other or stick out of it.
2. SPRINGBACK. Folded PETG pushes back open. Does something hold every panel
   against that, or do the pieces open by themselves?
3. LOADS. Each piece is pulled out, pushed in and lifted by one corner, the
   opposite piece held. The result is the largest force the assembly balances.

How: every panel is a rigid body. Hinges carry any force but turn freely, apart
from the springback. Touching parts can push, never pull; friction adds at most
(friction x push) sideways. A linear program looks for forces that balance every
panel. If there are none, the assembly moves: that is certain, whatever the
forces are. If there are some WITHOUT friction, its shape alone holds it. If
they exist only WITH friction, it may hold or may not (friction forces are not
unique): that is not counted as holding.

Panels are taken as stiff. Real ones bend, so read large forces as "far more than
needed", not as measurements.

The strength of a snap joint comes from tools/jointtest.py --save (joint.json;
joint-thick.json for --thick).
"""
import argparse
import json
import math
import os
import re
import sys

import numpy as np
import scipy.sparse as sp
from matplotlib.path import Path as Poly
from scipy.optimize import linprog

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import polyhedra as ph  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
E, YIELD = 2000.0, 50.0                     # PETG, MPa
SHEET, HINGE, GROOVE = 0.4, 0.2, 0.5        # mm
JOINT_FILE = "joint.json"
COVER_AT = 13.0                             # mm: a cover's tongue, past a quarter of the side (sj_cover_at)
COVER_HINGE = 2.4                           # mm (sj_cover_hinge)
ENOUGH = 5.0                                # N: a firm pull with two fingers on one piece

unit = lambda v: v / np.linalg.norm(v)


def springback(angle, length):
    """Moment (N mm) with which a hinge folded by angle (radians) pushes open."""
    return min(YIELD * HINGE ** 2 / 4, E * HINGE ** 3 / 12 / GROOVE * abs(angle)) * length


# ----------------------------------------------------------- rigid assemblies
class Assembly:
    def __init__(self, name):
        self.name = name
        self.body, self.piece = [], []      # panels: points; the printed piece each belongs to
        self.push, self.link, self.spring = [], [], []

    def panel(self, X, piece):
        self.body.append(np.asarray(X, float))
        self.piece.append(piece)
        return len(self.body) - 1

    def contact(self, a, b, x, n, most=np.inf):
        """b can push a along n at x, by at most this many N."""
        self.push.append((a, b, np.asarray(x, float), unit(np.asarray(n, float)), most))

    def hinge(self, a, b, p, q, angle=None):
        """a and b joined along p-q. angle: how far it is folded (None: measured)."""
        p, q = np.asarray(p, float), np.asarray(q, float)
        tear = np.linalg.norm(q - p) / 2 * HINGE * YIELD / math.sqrt(3)     # each end carries half of it
        self.link += [(a, b, p, tear), (a, b, q, tear)]
        u, m = unit(q - p), (p + q) / 2
        side = lambda k: (lambda d: unit(d - (d @ u) * u))(self.body[k].mean(0) - m)
        sa, sb = side(a), side(b)
        fold = math.pi - math.acos(np.clip(sa @ sb, -1, 1)) if angle is None else angle
        t = u * np.sign(u @ np.cross(sa, sb)) * springback(fold, np.linalg.norm(q - p))
        self.spring += [(b, t), (a, -t)]

    def solve(self, load=None, friction=0.0, folded=False):
        """Largest multiple of load that is balanced (load None: largest part of
        the springback, 1 = all of it). None: no balance at all. folded: the folds
        have set, like paper's: they resist opening and closing instead of pushing."""
        n, rows, cols, vals, hi, lo = len(self.body), [], [], [], [], []
        ref = [X.mean(0) for X in self.body]
        L = max(np.ptp(X, axis=0).max() for X in self.body)

        def add(col, k, f, x):
            w = np.r_[f, np.cross(x - ref[k], f) / L]
            for i in range(6):
                if abs(w[i]) > 1e-12:
                    rows.append(6 * k + i); cols.append(col); vals.append(w[i])
        c, cone = 0, []
        for a, b, x, nn, most in self.push:
            add(c, a, nn, x); add(c, b, -nn, x)
            lo.append(0); hi.append(None if np.isinf(most) else most)
            N, c = c, c + 1
            if friction:
                t1 = unit(np.cross(nn, [1, 0, 0] if abs(nn[0]) < 0.8 else [0, 1, 0]))
                t2 = np.cross(nn, t1)
                own = []
                for t in (t1, -t1, t2, -t2):
                    add(c, a, t, x); add(c, b, -t, x)
                    lo.append(0); hi.append(None); own.append(c); c += 1
                cone.append((N, own))
        for a, b, x, tear in self.link:
            for t in np.eye(3):
                add(c, a, t, x); add(c, b, -t, x)
                lo.append(-tear); hi.append(tear); c += 1
        S = np.zeros(6 * n)
        for i, (k, t) in enumerate(self.spring):          # two in a row: a hinge's moment on either side
            if folded:
                for q in range(3):
                    if abs(t[q]) > 1e-12:
                        rows.append(6 * k + 3 + q); cols.append(c + i // 2); vals.append(t[q] / L)
            else:
                S[6 * k + 3:6 * k + 6] += t / L
        if folded:
            lo += [-1] * (len(self.spring) // 2); hi += [1] * (len(self.spring) // 2)
            c += len(self.spring) // 2
        if load is None:
            col, rhs, top = S, np.zeros(6 * n), 1.0
        else:
            col, rhs, top = np.zeros(6 * n), -S, 1000.0
            for k, f, x in load:
                col[6 * k:6 * k + 6] += np.r_[f, np.cross(x - ref[k], f) / L]
        for i in np.flatnonzero(np.abs(col) > 1e-12):
            rows.append(i); cols.append(c); vals.append(col[i])
        lo.append(0); hi.append(top)
        A = sp.coo_matrix((vals, (rows, cols)), shape=(6 * n, c + 1)).tocsr()
        G = None
        if cone:
            r = [(i, k, v) for i, (N, own) in enumerate(cone) for k, v in [(N, -friction)] + [(o, 1.0) for o in own]]
            r = list(zip(*r))
            G = sp.coo_matrix((r[2], (r[0], r[1])), shape=(len(cone), c + 1)).tocsr()
        cost = np.zeros(c + 1)
        cost[-1] = -1
        for method, presolve in (("highs-ipm", True), ("highs-ds", True), ("highs-ipm", False), ("highs-ds", False)):
            R = linprog(cost, A_ub=G, b_ub=None if G is None else np.zeros(len(cone)), A_eq=A, b_eq=rhs,
                        bounds=list(zip(lo, hi)), method=method, options=dict(presolve=presolve, time_limit=20))
            if R.status == 0:
                return max(0.0, float(R.x[-1]))
            if R.status == 2 and rhs.any():               # certain: no balance (without rhs, 0 always is one)
                return None
        raise ArithmeticError("the linear program could not be solved")      # never reported as "0 N"

    def loads(self, most=6, kind=None):
        """(name, load) of 1 N on some of the pieces, the piece opposite held.
        kind "cover": on the covers; otherwise on everything else."""
        X = np.vstack(self.body)
        mid = X.mean(0)
        main = {}
        for k, p in enumerate(self.piece):
            if (p[0] == "cover") != (kind == "cover"):
                continue
            # a piece is handled by its largest panel
            size = np.linalg.norm(np.ptp(self.body[k], axis=0))
            if p not in main or size > main[p][1] + 1e-6:
                main[p] = (k, size)
        ks = [v[0] for v in main.values()]
        for k in ks[::max(1, len(ks) // most)][:most]:
            c = self.body[k].mean(0)
            o = max(ks, key=lambda q: np.linalg.norm(self.body[q].mean(0) - c))
            co = self.body[o].mean(0)
            d = unit(c - co)
            yield "pulled out", [(k, d, c), (o, -d, co)]
            yield "pushed in", [(k, -d, c), (o, d, co)]
            v = max(self.body[k], key=lambda x: np.linalg.norm(x - co))
            d = unit(v - co)
            yield "lifted by a corner", [(k, d, v), (o, -d, co)]

    def worst(self, friction, folded=False, most=6, kind=None):
        w = {}
        for name, load in self.loads(most, kind):
            w[name] = min(w.get(name, np.inf), self.solve(load, friction, folded) or 0.0)
        return w

    def report(self, friction=(0.0, 0.2, 0.4), log=print):
        out = {}
        for mu in friction:
            s = self.solve(friction=mu)
            rec = dict(springback=s)
            if s > 0.999:
                rec["loads"] = self.worst(mu)
            out[mu] = rec
            log(f"    friction {mu:g}: " + (f"springs open by itself (balances {100 * s:.0f} % of the springback)" if "loads" not in rec
                else "stays closed; " + ", ".join(f"{k} {v:.1f} N" for k, v in rec["loads"].items())))
            if "loads" not in rec:                        # were the folds set, like paper's
                rec["set"] = self.worst(mu, True, 2)
                log("        if its folds were set, like paper's: " + ", ".join(f"{k} {v:.1f} N" for k, v in rec["set"].items()))
        return out


# ------------------------------------------------------------ friction units
def pyramid_unit(solid="cube", edge=40.0, apex=None):
    """The pyramid unit (a Sonobe unit cut to its outline): on every face
    triangle the unit's base, the next unit's tab with its folded flap under
    it, and the two halves of the base's own flaps closing the pocket."""
    V, F = ph.solid(solid, edge)
    T = ph.tips(V, F, apex or {len(f): 360 / len(f) for f in F})
    T = np.array(T)
    A = Assembly(f"pyramid unit, {solid}")
    face = {(f[i], f[(i + 1) % len(f)]): (k, f[i - 1]) for k, f in enumerate(F) for i in range(len(f))}
    inward = {k: -ph.face_normal(V, f) for k, f in enumerate(F)}
    tops, at = {}, {}
    for (a, b) in [e for e in face if e[0] < e[1]]:
        k1, p1 = face[(a, b)]
        k2, p2 = face[(b, a)]
        t1, t2, O = T[k1], T[k2], (V[a] + V[b]) / 2
        n1, n2 = inward[k1], inward[k2]
        tri = lambda P, n, layer: A.panel(np.array(P) + n * layer * SHEET, (a, b))
        b1, b2 = tri([V[a], V[b], t1], n1, 0), tri([V[b], V[a], t2], n2, 0)
        A.hinge(b1, b2, V[a], V[b])
        tops[(a, b)], tops[(b, a)] = b1, b2
        for base, other, u, w, t, to, n, no, prev in ((b1, b2, a, b, t1, t2, n1, n2, V[p1]), (b2, b1, b, a, t2, t1, n2, n1, V[p2])):
            tab, fa = tri([prev, V[u], t], n, 1), tri([prev, V[u], t], n, 2)
            fb, fc = tri([V[u], t, O], n, 3), tri([V[u], O, to], no, 3)
            A.hinge(base, tab, V[u], t, 0.0)
            A.hinge(tab, fa, prev, V[u], math.pi)
            A.hinge(fa, fb, V[u], t, 0.0)
            A.hinge(fb, fc, V[u], O)
            at[(u, w)] = (tab, fa, fb, fc)
    for (u, w), base in tops.items():
        k = face[(u, w)][0]
        nxt = F[k][(F[k].index(w) + 1) % len(F[k])]
        tab, fa = at[(w, nxt)][:2]              # the next unit round the face
        fb, fc = at[(u, w)][2], at[(w, u)][3]
        n = inward[k]
        full = [0.8 * x + 0.2 * A.body[base].mean(0) for x in A.body[base]]
        for x in full:
            A.contact(tab, base, x, n)
            A.contact(fa, tab, x, n)
        for h in (fb, fc):
            c = A.body[h].mean(0)
            for x in A.body[h]:
                A.contact(h, fa, 0.8 * x + 0.2 * c, n)
    layers = 2                                            # the tab and its own flap, inside the pocket's fold
    return A, dict(kind="friction", inside=layers)


# ---------------------------------------------------------------- snap joints
def joint(cover=False):
    """The tested joint. The pieces must be drawn with the same sizes."""
    with open(os.path.join(HERE, JOINT_FILE.replace("joint", "joint-cover") if cover else JOINT_FILE)) as f:
        J = json.load(f)
    with open(os.path.join(HERE, "..", "lib", "snapjoint.scad")) as f:
        text = f.read()
    drawn = {k: float(v) for k, v in re.findall(r"^sj_(\w+) = ([\d.]+);", text, re.M)}
    drawn["slit"] = float(re.search(r"sj_slit_length\(\) = ([\d.]+)", text).group(1))
    if cover:
        for k in ("slit", "gap"):
            drawn[k] += drawn["cover_loose"]
        drawn.update({k: drawn["cover_" + k] for k in ("rim", "necklen")})
    for k, v in J["joint"].items():
        if abs(drawn[k] - v) > 1e-9:
            raise SystemExit(f"lib/snapjoint.scad draws {k} = {drawn[k]:g}, but the joint tested has {v:g}: run tools/jointtest.py --save" + (" --cover" if cover else ""))
    return J


def tongue_at(P, i, where, j, grow=0.0):
    """Outline of a tongue lying under the tile P (corners, counter-clockwise),
    coming in over side i at the distance where from its start."""
    import jointtest as jt
    a, b = P[i], P[(i + 1) % len(P)]
    u = unit(b - a)
    n = np.array([-u[1], u[0]])
    Q = jt.tongue_outline(j, -grow if grow else 0.0)
    return a + u * where - Q[:, :1] * u + Q[:, 1:] * n


def fit(P, joined, j, two=True, covers=False):
    """Tongues under one tile: smallest distance to each other and to the
    tile's other sides (mm, negative: they stick out)."""
    n, tongues = len(P), []
    for i in joined:
        L = np.linalg.norm(P[(i + 1) % n] - P[i])
        tongues.append((i, tongue_at(P, i, L * (0.75 if two else 0.5), j)))
        if covers:
            tongues.append((i, tongue_at(P, i, L / 4 + COVER_AT, j)))
    gap = np.inf
    dense = lambda Q: np.vstack([a + (b - a) * np.linspace(0, 1, 30, endpoint=False)[:, None] for a, b in zip(Q, np.roll(Q, -1, 0))])
    for k, (i, Q) in enumerate(tongues):
        for m in range(n):
            if m != i:
                a, u = P[m], unit(P[(m + 1) % n] - P[m])
                gap = min(gap, ((Q - a) @ np.array([-u[1], u[0]])).min())
        for _, R in tongues[k + 1:]:
            D = dense(Q)
            if Poly(R).contains_points(D).any():
                gap = min(gap, -1.0)
            gap = min(gap, np.linalg.norm(D[:, None] - dense(R)[None], axis=2).min())
    return gap


def snap(V, F, name, creases=(), two=True, J=None, pieces=None, covers=False):
    """Flat tiles F joined along their sides: folded (creases) or snapped, by
    a tongue of each tile into the other (two) or by one loose clip. covers:
    with a smooth cover snapped onto every tile, one tongue per side."""
    J = J or joint()
    j, hold = J["joint"], J["hold"]
    A = Assembly(name)
    tile = [A.panel(V[f], ("tile", pieces[k] if pieces else k)) for k, f in enumerate(F)]
    out = [ph.face_normal(V, f) for f in F]
    side = {(f[i], f[(i + 1) % len(f)]): k for k, f in enumerate(F) for i in range(len(f))}
    creases = {frozenset(c) for c in creases}
    k2, y1 = j["neck"] / 2, j["rim"] - j["gap"] / 2
    ys, yt, h2 = j["rim"] + j["sag"], j["necklen"] + j["headlen"], j["slit"] / 2
    for (a, b), g in side.items():
        if (b, a) not in side:
            continue
        f = side[(b, a)]
        if frozenset((a, b)) in creases:
            if a < b:
                A.hinge(tile[f], tile[g], V[a], V[b])
            continue
        e, L = unit(V[b] - V[a]), np.linalg.norm(V[b] - V[a])
        dg, df = np.cross(out[g], e), np.cross(out[f], -e)  # into each tile
        if a < b:                                         # the edges butt against each other
            for s in (0.05, 0.95):
                A.contact(tile[g], tile[f], V[a] + s * (V[b] - V[a]), dg - df)
        if not two and a > b:
            continue
        m = V[a] + e * L * (0.75 if two else 0.5)

        def lock(tongue, g, d, m=m, e=e, J=J):            # a tongue in the slit of tile g
            n, j, hold = out[g], J["joint"], J["hold"]
            k2, y1, ys, h2 = j["neck"] / 2, j["rim"] - j["gap"] / 2, j["rim"] + j["sag"], j["slit"] / 2
            for s in (-1, 1):
                A.contact(tongue, tile[g], m + s * k2 * e + 0.3 * d, n)                     # over the rim
                A.contact(tongue, tile[g], m + s * k2 * e + y1 * d, n)
                A.contact(tongue, tile[g], m + s * h2 * e + (ys + 1) * d, -n, hold["up"] / 2)  # head under the tile
                A.contact(tongue, tile[g], m + s * h2 * e + ys * d, d, hold["out"] / 2)      # shoulders in the slit
                A.contact(tongue, tile[g], m - s * h2 * e + ys * d, s * e, hold["side"])
        reach = lambda d: np.array([m - k2 * e, m + k2 * e, m + k2 * e + yt * d, m - k2 * e + yt * d])
        if two:
            t = A.panel(reach(dg), ("tile", pieces[f] if pieces else f))
            A.hinge(tile[f], t, m - k2 * e, m + k2 * e)
            lock(t, g, dg)
        else:
            t1, t2 = A.panel(reach(dg), ("clip", a, b)), A.panel(reach(df), ("clip", a, b))
            A.hinge(t1, t2, m - k2 * e, m + k2 * e)
            lock(t1, g, dg)
            lock(t2, f, df)
    if covers:
        C = joint(True)
        ct = C["joint"]["necklen"] + C["joint"]["headlen"]
        lift = 2 * SHEET                                  # on its tile and on the necks that pass over it
        for g, f in enumerate(F):
            up = lift * out[g]
            top = A.panel(V[f] + up, ("cover", g))
            for x in V[f]:
                A.contact(top, tile[g], 0.97 * x + 0.03 * V[f].mean(0), out[g])
            for a, b in zip(f, np.roll(f, -1)):
                e, L = unit(V[b] - V[a]), np.linalg.norm(V[b] - V[a])
                d, m = np.cross(out[g], e), V[a] + e * (L / 4 + COVER_AT)
                t = A.panel(np.array([m - k2 * e + up, m + k2 * e + up, m + k2 * e + ct * d - SHEET * out[g], m - k2 * e + ct * d - SHEET * out[g]]), ("cover", g))
                A.hinge(top, t, m - COVER_HINGE / 2 * e + up, m + COVER_HINGE / 2 * e + up)
                lock(t, g, d, m, e, C)
    gaps = []
    for k, f in enumerate(F):
        P3 = V[f]
        u = unit(P3[1] - P3[0]); w = np.cross(out[k], u)
        P = np.column_stack([(P3 - P3[0]) @ u, (P3 - P3[0]) @ w])
        gaps.append(fit(P, [i for i in range(len(f)) if frozenset((f[i], f[(i + 1) % len(f)])) not in creases], j, two, covers))
    return A, dict(kind="snap", gap=min(gaps))


def pyramids(V, F, apex):
    """A pyramid on every face: triangles, their ridges, one of each pyramid's
    ridges snapped, the others folded."""
    T = np.array(ph.tips(V, F, apex))
    W, tri, crease, piece = np.vstack([V, T]), [], [], []
    for k, f in enumerate(F):
        for i in range(len(f)):
            tri.append([f[i], f[(i + 1) % len(f)], len(V) + k])
            piece.append(k)
            if i:
                crease.append((f[i], len(V) + k))
    return W, tri, crease, piece


def build(design, solid):
    if design == "pyramid-unit":
        return pyramid_unit(solid)
    if design == "snap-tiles":
        V, F = ph.solid(solid, 50.0)
        return snap(V, F, f"snap tiles, {solid}")
    if design == "covered-tiles":
        V, F = ph.solid(solid, 60.0)
        return snap(V, F, f"covered tiles, {solid}", covers=True)
    if design == "plain-tabs":                            # control: the same tiles, nothing that locks
        V, F = ph.solid(solid, 50.0)
        J = joint()
        return snap(V, F, f"tiles with plain tabs, {solid}", J=dict(joint=J["joint"], hold=dict(up=0.0, out=0.0, side=J["hold"]["side"])))
    if design == "clip-tiles":
        V, F = ph.solid(solid, 40.0)
        return snap(V, F, f"clip tiles, {solid}", two=False)
    if design == "snap-pyramids":
        V, F = ph.solid(solid, 50.0)
        W, tri, crease, piece = pyramids(V, F, 60.0)
        return snap(W, tri, f"snap pyramids, {solid}", crease, pieces=piece)
    raise SystemExit(f"no design {design}: " + ", ".join(DESIGNS))


DESIGNS = {"pyramid-unit": ("octahedron", "cube", "icosahedron"),
           "plain-tabs": ("cube", "octahedron"),
           "snap-tiles": ("tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron", "cuboctahedron"),
           "covered-tiles": ("tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron", "cuboctahedron"),
           "clip-tiles": ("tetrahedron", "cube", "octahedron", "dodecahedron", "icosahedron", "cuboctahedron"),
           "snap-pyramids": ("tetrahedron", "cube", "octahedron", "dodecahedron")}


def judge(design, solid, friction, log=print):
    A, info = build(design, solid)
    log(f"{A.name}: {len(set(A.piece))} pieces, {len(A.body)} panels")
    if info["kind"] == "friction":
        need = math.pi * (SHEET - HINGE / 2 + SHEET * info["inside"] / 2)
        ok = GROOVE >= need
        log(f"    fit: the pocket's fold goes round {info['inside']} layers: hinge needed {need:.1f} mm wide, printed {GROOVE:g}: " + ("fits" if ok else "TOO TIGHT"))
    else:
        ok = info["gap"] > 0.3
        log(f"    fit: tongues at least {info['gap']:.1f} mm from each other and from the other sides: " + ("fits" if ok else "NO ROOM"))
    r = A.report(friction, log)
    free = r[friction[0]].get("loads", {})
    worst = min(free.values()) if free else 0.0
    good = ok and worst >= ENOUGH
    if free and any(p[0] == "cover" for p in A.piece):    # a cover carries nothing: it may lift a little before it is caught
        w, C = A.worst(friction[0], kind="cover"), joint(True)
        good = good and C["hold"]["up"] >= ENOUGH
        log(f"    a cover: lifts at {min(w['pulled out'], w['lifted by a corner']):.1f} N, up to {C['play']:.1f} mm; then each tongue holds {C['hold']['up']:.1f} N")
    log(f"    => {'STAYS IN PLACE' if good else 'DOES NOT STAY'} (by shape alone: {worst:.1f} N; asked: {ENOUGH:g} N)")
    return dict(design=design, solid=solid, fit=bool(ok), worst=worst, holds=bool(good))


def told(job):
    lines = []
    try:
        r = judge(*job, log=lines.append)
    except ArithmeticError as e:
        r = dict(design=job[0], solid=job[1], fit=None, worst=None, holds=False)
        lines.append(f"    => NOT DECIDED: {e}")
    return "\n".join(lines), r


def thicker(thick):
    """In every worker process too: they don't inherit what main() sets."""
    global SHEET, HINGE, JOINT_FILE
    if thick:
        SHEET, HINGE, JOINT_FILE = 0.5, 0.3, "joint-thick.json"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("design", nargs="?", choices=list(DESIGNS))
    ap.add_argument("solid", nargs="?")
    ap.add_argument("--friction", type=float, action="append", help="also with this friction (default 0.2 and 0.4)")
    ap.add_argument("--jobs", type=int, default=2, help="cases worked on at the same time")
    ap.add_argument("--thick", action="store_true", help="the thicker version: 0.3 mm smooth layer, 0.2 mm grooved layer")
    a = ap.parse_args()
    mus = [0.0] + (a.friction or [0.2, 0.4])
    jobs = [(d, s, mus) for d in ([a.design] if a.design else DESIGNS) for s in ([a.solid] if a.solid else DESIGNS[d])]
    from multiprocessing import Pool
    res = []
    with Pool(min(a.jobs, len(jobs)), thicker, (a.thick,)) as pool:
        for text, r in pool.imap(told, jobs):
            print(text, flush=True)
            res.append(r)
    print(f"\n{sum(r['holds'] for r in res)} of {len(res)} stay in place")


if __name__ == "__main__":
    main()
