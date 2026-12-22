#!/usr/bin/env python3
"""Does a flat-foldable crease pattern fold rigidly (every panel staying flat)?

    python3 tools/rigid.py patterns/miura-ori/miuraori.scad [-D var=value ...]
    python3 tools/rigid.py <file.scad> --search [--period 75 75]

At a flat-foldable degree-4 vertex the tangents of the half fold angles keep
fixed ratios during the whole fold (Huffman; Evans, Lang, Magleby and Howell
2015): the two opposite creases of the same kind (the "major" pair) fold by
the same angle, the other two by tan(rho/2) = mu tan(rho_major/2) with
mu = |cos((a + b) / 2) / cos((a - b) / 2)|, a and b the sectors on both sides
of a minor crease. A sheet of such vertices folds rigidly, from flat to flat
in one motion, exactly when these ratios agree around every loop of creases.
The check walks the crease graph with those ratios and reports the worst
disagreement. That is enough for a sheet in one piece; a cut-out adds a loop
around it that must close up in space as well (the hypar's central hole is
why it can't fold rigidly), so sheets with cut-outs are not decided here, nor
patterns with other vertices (degree 6 and up): tools/foldsim.py folds
anything.

--search looks for every mountain/valley assignment (up to --limit) that
folds flat at each vertex AND rigidly; --period px py keeps only those that
repeat with that period. This is how the rigid square twist and flagstone
tessellations were found (patterns/rigid-*).
"""
import argparse
import itertools
import math
import os
import sys
import time
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify_creases as vc  # noqa: E402


def star(g):
    """interior vertex -> (its creases in angular order, the sectors between them);
    crease k lies between sector k-1 and sector k"""
    adj = defaultdict(list)
    for (i, j), mv in g.edges.items():
        adj[i].append((j, (i, j)))
        adj[j].append((i, (i, j)))
    out = {}
    for v, lst in adj.items():
        if g.on_boundary(v):
            continue
        p = g.pts[v]
        ang = sorted((math.atan2(g.pts[u][1] - p[1], g.pts[u][0] - p[0]), key) for u, key in lst)
        a = [x[0] for x in ang]
        sec = [(a[(k + 1) % len(a)] - a[k]) % (2 * math.pi) for k in range(len(a))]
        out[v] = ([x[1] for x in ang], sec)
    return out


class Ratios:
    """Union-find over creases holding log tan(rho/2) differences."""

    def __init__(self):
        self.par, self.off = {}, {}

    def find(self, x):
        if x not in self.par:
            self.par[x], self.off[x] = x, 0.0
        if self.par[x] == x:
            return x, 0.0
        r, o = self.find(self.par[x])
        self.par[x] = r
        self.off[x] += o
        return r, self.off[x]

    def link(self, x, y, d):
        """log t(y) - log t(x) = d; returns how far an existing link disagrees"""
        rx, ox = self.find(x)
        ry, oy = self.find(y)
        if rx == ry:
            return (oy - ox) - d
        self.par[ry] = rx
        self.off[ry] = ox + d - oy
        return 0.0


def vertex_relations(keys, sec, mvs):
    """[(crease, crease, log ratio)] at one vertex, or None if this vertex can't
    fold flat with these kinds (or isn't degree 4)."""
    if len(keys) == 2 and mvs[0] == mvs[1] and abs(sec[0] - math.pi) < 1e-6:
        return [(keys[0], keys[1], 0.0)]           # a crease passing straight through
    if len(keys) != 4 or not vc.crimp_foldable([math.degrees(x) for x in sec], mvs):
        return None
    major, minor = ((0, 2), (1, 3)) if mvs[0] == mvs[2] else ((1, 3), (0, 2))
    a, b = sec[minor[0] - 1], sec[minor[0]]
    mu = abs(math.cos((a + b) / 2) / math.cos((a - b) / 2))
    return [(keys[major[0]], keys[major[1]], 0.0), (keys[minor[0]], keys[minor[1]], 0.0),
            (keys[major[0]], keys[minor[0]], math.log(max(mu, 1e-300)))]


def check(g, mv=None):
    """(worst loop disagreement as a factor - 1, vertices not decided here)"""
    mv = mv or g.edges
    r = Ratios()
    worst, undecided = 0.0, []
    for v, (keys, sec) in star(g).items():
        rel = vertex_relations(keys, sec, [mv[k] for k in keys])
        if rel is None:
            undecided.append(v)
            continue
        for a, b, d in rel:
            worst = max(worst, abs(r.link(a, b, d)))
    return math.expm1(worst), undecided


def rigidity(scad, defines=()):
    """'rigid', 'not rigid' or None (not a flat-foldable degree-4 pattern), and the factor"""
    sheet, creases, holes = vc.run_openscad(scad, list(defines))
    if sheet.get("fold"):
        return None, 0.0
    g = vc.build_graph(sheet, creases)
    worst, undecided = check(g)
    if undecided or sheet.get("cutouts"):
        return None, worst
    return ("rigid" if worst < 1e-6 else "not rigid"), worst


def translation_partners(g, periods, tol=1e-3):
    """crease -> the creases that are its translates by the periods"""
    import numpy as np
    P = np.array(g.pts)
    idx = {}
    for i, p in enumerate(P):
        idx.setdefault((round(p[0] / tol), round(p[1] / tol)), i)

    def vid(p):
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                i = idx.get((round(p[0] / tol) + dx, round(p[1] / tol) + dy))
                if i is not None and abs(P[i] - p).max() < tol:
                    return i

    out = {}
    n = int(max(np.ptp(P, axis=0)) / max(min(abs(c) for c in p if c) for p in periods)) + 1
    for (i, j), m in g.edges.items():
        if m == vc.BOUNDARY:
            continue
        lst = []
        for a in range(-n, n + 1):
            for b in range(-n, n + 1):
                if a or b:
                    d = a * np.array(periods[0]) + b * np.array(periods[1])
                    u, v = vid(P[i] + d), vid(P[j] + d)
                    if u is not None and v is not None and (min(u, v), max(u, v)) in g.edges:
                        lst.append((min(u, v), max(u, v)))
        out[(i, j)] = lst
    return out


def search(g, limit=1, timeout=1e9, partners=None):
    """Assignments {crease: mv} that fold flat at every vertex and rigidly
    (depth first over the vertices, breadth-first order)."""
    st = star(g)
    adjv = defaultdict(set)
    for v, (keys, _) in st.items():
        for k in keys:
            for u in k:
                if u != v and u in st:
                    adjv[v].add(u)
    key = lambda v: (g.pts[v][1], g.pts[v][0])
    seen, order = set(), []
    for s in sorted(st, key=key):
        if s in seen:
            continue
        seen.add(s)
        queue = [s]
        while queue:
            v = queue.pop(0)
            order.append(v)
            for u in sorted(adjv[v], key=key):
                if u not in seen:
                    seen.add(u)
                    queue.append(u)
    opts = {}
    for v in order:
        keys, sec = st[v]
        opts[v] = [(mvs, rel) for mvs in itertools.product((1, -1), repeat=len(keys))
                   for rel in [vertex_relations(keys, sec, list(mvs))] if rel is not None]
    sols, t0 = [], time.time()

    def rec(i, assign, rels):
        if len(sols) >= limit or time.time() - t0 > timeout:
            return
        if i == len(order):
            sols.append(dict(assign))
            return
        keys, _ = st[order[i]]
        for mvs, rel in opts[order[i]]:
            if any(k in assign and assign[k] != m for k, m in zip(keys, mvs)):
                continue
            if partners and any(q in assign and assign[q] != m
                                for k, m in zip(keys, mvs) for q in partners.get(k, ())):
                continue
            r = Ratios()
            if any(abs(r.link(a, b, d)) > 1e-7 for a, b, d in rels + rel):
                continue
            new = [k for k in keys if k not in assign]
            assign.update(zip(keys, mvs))
            rec(i + 1, assign, rels + rel)
            for k in new:
                del assign[k]

    rec(0, {}, [])
    return sols


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad")
    ap.add_argument("-D", dest="defines", action="append", default=[], help="var=value passed to openscad")
    ap.add_argument("--search", action="store_true", help="look for rigid mountain/valley assignments")
    ap.add_argument("--period", type=float, nargs=2, help="with --search: only assignments with this period (mm)")
    ap.add_argument("--limit", type=int, default=1000, help="with --search: stop after this many (1000)")
    args = ap.parse_args()
    sheet, creases, holes = vc.run_openscad(args.scad, args.defines)
    name = os.path.basename(args.scad)
    if sheet.get("fold"):
        print(f"{name}: a 3D pattern (creases stop part-way): use tools/foldsim.py")
        return
    g = vc.build_graph(sheet, creases)
    worst, undecided = check(g)
    if sheet.get("cutouts") and not undecided:
        print(f"{name}: the fold-angle ratios agree around every vertex"
              + (" but not around every loop" if worst >= 1e-6 else "")
              + "; the sheet has a cut-out, and the loop around it must also close up in space,"
              " which is not checked here (tools/foldsim.py)")
    elif undecided:
        print(f"{name}: {len(undecided)} vertices aren't flat-foldable degree-4 vertices with this "
              "assignment: not decided here (tools/foldsim.py folds anything)")
    elif worst < 1e-6:
        print(f"{name}: folds rigidly, from flat to flat (fold-angle ratios agree around every loop)")
    else:
        print(f"{name}: does NOT fold rigidly: going around a loop of creases the fold-angle ratios "
              f"come back off by a factor {1 + worst:.3g}; the panels must bend")
    if args.search:
        part = translation_partners(g, [(args.period[0], 0), (0, args.period[1])]) if args.period else None
        t = time.time()
        sols = search(g, limit=args.limit, partners=part)
        own = {e: m for e, m in g.edges.items() if m != vc.BOUNDARY}
        print(f"  search: {len(sols)}{'+' if len(sols) >= args.limit else ''} rigid flat-foldable "
              f"assignments{' with that period' if part else ''} ({time.time() - t:.0f} s)")
        for k, s in enumerate(sols[:5]):
            diff = sum(1 for e, m in own.items() if s.get(e, m) != m)
            print(f"    #{k}: {diff} of {len(own)} creases differ from the file's")


if __name__ == "__main__":
    main()
