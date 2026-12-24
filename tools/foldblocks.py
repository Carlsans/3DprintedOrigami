#!/usr/bin/env python3
"""The base folds that tessellations are made of, each proved alone.

    python3 tools/foldblocks.py                     # every version of every block
    python3 tools/foldblocks.py triangle hexagon    # only these
    python3 tools/foldblocks.py triangle --only 2   # one version, with its log
    python3 tools/foldblocks.py --pairs             # which twists can be joined by a pleat

A block is one twist (or one vertex) with its creases running to the edge of a
small sheet. Every mountain/valley version that folds flat is tried: they are
few, nothing is random.

How a version folds is worked out before it is simulated. At a flat-foldable
vertex of four creases the tangents of the half fold angles keep fixed ratios
(tools/rigid.py): two opposite creases fold alike, the other two by mu times
as much. A small mu means "later"; mu = 0 means "only once the first two are
closed". recipe() turns these ratios into a delay for every crease. Round the
twist the delays may not add up: exp(what is left) is the version's mismatch,
1 for a twist whose panels could stay flat, more the more they have to bend.

The simulation then follows the recipe with contact on (tools/foldproof.py),
and the path is checked from scratch by the same verify() as the big sheets.
"""
import argparse
import itertools
import json
import math
import multiprocessing as mp
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import foldproof as fp  # noqa: E402
import numpy as np  # noqa: E402
import rigid  # noqa: E402
import verify_creases as vc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
LATE = 4.0            # the delay (log of the ratio) that stands for "only once the others are closed"


# ------------------------------------------------------------------ geometry
class Block:
    """sheet, creases [(p, q)], pairs (the two lines of a pleat: one mountain,
    one valley), sides (the creases round the twist, in order), C (its centre,
    radius and corners, for the check that it turned)."""

    def __init__(self, name, size, lines, pairs=(), sides=(), C=None):
        self.name, self.lines, self.pairs, self.sides = name, lines, list(pairs), list(sides)
        self.twists = [self.sides] if self.sides else []
        self.sheet = dict(w=np.broadcast_to(size, 2)[0].item(), h=np.broadcast_to(size, 2)[1].item(), creasewidth=0.5, holediameter=0, sheetthickness=0.4, creasethickness=0.2, params={})
        self.C = np.array(C if C is not None else np.zeros((0, 4)), float).reshape(-1, 4)

    def creases(self, mv):
        return [(tuple(p), tuple(q), int(m)) for (p, q), m in zip(self.lines, mv)]


def to_edge(p, d, size):
    """where the ray from p along d leaves the sheet (its size: one number, or two)"""
    size = np.broadcast_to(size, 2)
    t = [((size[k] if d[k] > 0 else 0) - p[k]) / d[k] for k in (0, 1) if abs(d[k]) > 1e-9]
    return p + min(t) * d


def twist(name, n, side, chi, size, tilt=7.3):
    """A regular n-gon with a pleat leaving each side at chi degrees to it."""
    r = side / (2 * math.sin(math.pi / n))
    c = np.array([size / 2 + 0.31, size / 2 - 0.17])     # no crease through a corner of the sheet
    a = np.radians(tilt + 360 * np.arange(n) / n)
    P = c + r * np.column_stack([np.cos(a), np.sin(a)])
    lines, pairs, sides = [], [], []
    for k in range(n):
        lines.append((P[k], P[(k + 1) % n]))
        sides.append(k)
    for k in range(n):
        d = P[(k + 1) % n] - P[k]
        g = math.atan2(d[1], d[0]) - math.radians(chi)
        d = np.array([math.cos(g), math.sin(g)])
        pairs.append((len(lines), len(lines) + 1))
        lines += [(P[k], to_edge(P[k], d, size)), (P[(k + 1) % n], to_edge(P[(k + 1) % n], d, size))]
    return Block(name, size, lines, pairs, sides, [(*c, r, n)])


def star(name, size, degrees):
    """One vertex with creases in these directions."""
    c = np.array([size / 2 + 0.31, size / 2 - 0.17])
    return Block(name, size, [(c, to_edge(c, np.array([math.cos(math.radians(a)), math.sin(math.radians(a))]), size)) for a in degrees])


def blocks(grid=8.0, size=60.0):
    w = grid * math.sqrt(3) / 2                           # the pleats of the grid patterns
    out = [Block("pleat", size, [((size / 2 - w / 2, 0), (size / 2 - w / 2 + 3, size)), ((size / 2 + w / 2, 0), (size / 2 + w / 2 + 3, size))], [(0, 1)]),
           star("miura", size, (0, 70, 180, 290)),
           star("waterbomb", size, (3, 48, 93, 138, 183, 228, 273, 318)[0:1] + (48, 138, 183, 228, 318)),
           twist("triangle", 3, grid * math.sqrt(3), 30, size),
           twist("hexagon", 6, grid, 60, size),
           # the same pleats, on a hexagon turned off the grid (sides sqrt(3) long, like the triangle's)
           twist("hexagon-30", 6, grid * math.sqrt(3), 30, size + 20),
           twist("square", 4, w / math.sin(math.radians(45)), 45, size),
           # known not to work: a triangle on grid lines can't be stacked
           twist("triangle-60", 3, grid, 60, size)]
    return {b.name: b for b in out}


def pair(a, b, length, grid=8.0, tilt=7.3):
    """Twists a and b (name, corners, side, angle of the pleats) joined by one
    pleat at least length long, their other pleats running to the edge."""
    P, lines, pairs, twists, C = [], [], [], [], []
    rot = lambda v, deg: np.array([v[0] * math.cos(math.radians(deg)) - v[1] * math.sin(math.radians(deg)),
                                   v[0] * math.sin(math.radians(deg)) + v[1] * math.cos(math.radians(deg))])
    for i, (_, n, side, chi) in enumerate((a, b)):
        if i == 0:
            p, d = np.zeros(2), rot((1.0, 0.0), tilt)
        else:                                             # its first side takes the pleat from the first side of a
            g = rot(P[0][1] - P[0][0], -a[3])
            g = g / np.linalg.norm(g)
            d = rot(-g, chi)
            back = (P[0][1] - P[0][0]) @ g + side * (d @ g)      # the two lines aren't equally long
            p = P[0][1] + (length + max(0.0, -back)) * g
        Q = [p]
        for k in range(n - 1):
            Q.append(Q[-1] + side * rot(d, 360 * k / n))
        P.append(np.array(Q))
    lo = np.min(np.concatenate(P), 0)
    hi = np.max(np.concatenate(P), 0)
    # a low sheet: the pleats next to the shared one may run towards each other
    # (a third twist belongs there), so it ends before they meet
    first = P[0][1] - P[0][0]
    along = rot(first, -a[3])
    turn = -math.degrees(math.atan2(along[1], along[0]))
    P = [np.array([rot(q, turn + 1.7) for q in Q]) for Q in P]
    lo, hi = np.min(np.concatenate(P), 0), np.max(np.concatenate(P), 0)
    size = (hi - lo) + (34.0, 18.0)
    move = size / 2 - (lo + hi) / 2 + (0.31, -0.17)
    P = [q + move for q in P]
    for q, (_, n, side, chi) in zip(P, (a, b)):
        twists.append([len(lines) + k for k in range(n)])
        lines += [(q[k], q[(k + 1) % n]) for k in range(n)]
        c = q.mean(0)
        C.append((*c, np.linalg.norm(q[0] - c), n))
    pairs.append((len(lines), len(lines) + 1))
    lines += [(P[0][0], P[1][1]), (P[0][1], P[1][0])]
    for q, (_, n, side, chi) in zip(P, (a, b)):
        for k in range(1, n):
            g = rot(q[(k + 1) % n] - q[k], -chi)
            g = g / np.linalg.norm(g)
            pairs.append((len(lines), len(lines) + 1))
            lines += [(q[k], to_edge(q[k], g, size)), (q[(k + 1) % n], to_edge(q[(k + 1) % n], g, size))]
    out = Block(f"{a[0]}+{b[0]}", size, lines, pairs, (), C)
    out.twists = twists
    if len(vc.build_graph(out.sheet, out.creases([1] * len(lines))).edges) != len(lines) + 4 + sum(len(t) - 1 for t in twists) * 2:
        return None                                       # creases cross: too close together
    return out


def twists(grid=8.0):
    """The twists whose pleats are as wide as each other: they can share one."""
    w = grid * math.sqrt(3) / 2
    return [("triangle", 3, 2 * w, 30), ("square", 4, w * math.sqrt(2), 45), ("hexagon-30", 6, 2 * w, 30), ("hexagon", 6, grid, 60)]


# ------------------------------------------------------------------ versions
def corners(b):
    """At every vertex inside the sheet: its creases in order (as numbers of
    the block's lines) and the angles between them."""
    g = vc.build_graph(b.sheet, b.creases([1] * len(b.lines)))
    line_of = {tuple(sorted((g.vertex(p), g.vertex(q)))): k for k, (p, q) in enumerate(b.lines)}
    return [([line_of[tuple(sorted(e))] for e in keys], sec) for keys, sec in rigid.star(g).values()]


def best_ways(b, want=3, budget=400000):
    """The versions of a bigger block with the least mismatch round its twists,
    found twist by twist."""
    at = corners(b)
    partner = {x: y for a, c in b.pairs for x, y in ((a, c), (c, a))}
    options = []
    for t in b.twists:                                    # every way to fold this twist alone, best first
        here = [(ks, sec) for ks, sec in at if set(ks) & set(t)]
        free = sorted({k for ks, _ in here for k in ks if partner.get(k, 1e9) > k})
        got = []
        for bits in itertools.product((1, -1), repeat=len(free)):
            mv = {}
            for k, m in zip(free, bits):
                mv[k] = m
                if k in partner:
                    mv[partner[k]] = -m
            left, ok = {}, True
            for ks, sec in here:
                rel = rigid.vertex_relations(ks, sec, [mv[k] for k in ks])
                if rel is None:
                    ok = False
                    break
                (x, y, _), (u, v, _), (_, _, d) = rel
                val = {x: 0.0, y: 0.0, u: max(d, -LATE), v: max(d, -LATE)}
                i, j = (k for k in ks if k in t)
                if (t.index(i) + 1) % len(t) != t.index(j):
                    i, j = j, i
                left[i] = val[j] - val[i]
            if ok:
                got.append((abs(sum(left.values())), sum(m < 0 for k, m in mv.items() if k in t), sorted(mv.items())))
        got.sort()
        options.append(got)
    out = []
    for combo in sorted(itertools.islice(itertools.product(*options), budget), key=lambda c: (max(o[0] for o in c), sum(o[0] for o in c), sum(o[1] for o in c))):
        mv = {}
        if all(mv.setdefault(k, m) == m for o in combo for k, m in o[2]):
            v = [mv[k] for k in range(len(b.lines))]
            if v not in out and [-m for m in v] not in out:
                out.append(v)
                if len(out) >= want:
                    break
    return out, at


def ways(b):
    """Every mountain/valley version that folds flat at each vertex, one of
    each kind: turned round, or seen from the back (all creases swapped), it is
    the same fold."""
    g = vc.build_graph(b.sheet, b.creases([1] * len(b.lines)))
    st = rigid.star(g)
    line_of = {}
    for k, (p, q) in enumerate(b.lines):
        line_of[tuple(sorted((g.vertex(p), g.vertex(q))))] = k
    at = [([line_of[tuple(sorted(e))] for e in keys], sec) for keys, sec in st.values()]
    n, out, seen = len(b.lines), [], set()
    partner = {x: y for a, c in b.pairs for x, y in ((a, c), (c, a))}
    free = [k for k in range(n) if partner.get(k, n) > k]
    for bits in itertools.product((1, -1), repeat=len(free)):
        mv = [0] * n
        for k, m in zip(free, bits):
            mv[k] = m
            if k in partner:
                mv[partner[k]] = -m
        if any(not vc.crimp_foldable([math.degrees(x) for x in sec], [mv[k] for k in ks]) for ks, sec in at):
            continue
        s = len(b.sides)
        same = []
        for sign in (1, -1):
            for r in range(max(s, 1)):
                if s:
                    t = [mv[(k + r) % s] for k in range(s)]
                    for j in range(s):
                        a, c = b.pairs[(j + r) % s]
                        t += [mv[a], mv[c]]
                else:
                    t = mv
                same.append(tuple(sign * m for m in t))
        key = max(same)
        if key not in seen:
            seen.add(key)
            out.append(list(key))
    return sorted(out, reverse=True), at


def recipe(b, mv, at):
    """(delay of every crease in log tan(angle / 2), at most 0; the mismatch
    round the twist; does a crease have to wait for another?)"""
    rows, val, order = [], [], False
    step = {}
    for ks, sec in at:
        here = {ks[0]: 0.0}
        if len(ks) == 4:
            (a, c, _), (e, f, _), (_, _, d) = rigid.vertex_relations(ks, sec, [mv[k] for k in ks])
            if d < -LATE:
                order, d = True, -LATE
            here = {a: 0.0, c: 0.0, e: d, f: d}
        else:
            here = {k: 0.0 for k in ks}
        for x, y in itertools.combinations(ks, 2):        # every pair alike, so that a regular twist gets regular delays
            rows.append((x, y))
            val.append(here[y] - here[x])
        step[frozenset(k for k in ks if any(k in t for t in b.twists))] = here
    n = len(b.lines)
    A = np.zeros((len(rows) + 1, n))
    for r, (a, c) in enumerate(rows):
        A[r, a], A[r, c] = -1, 1
    A[-1] = 1e-3
    off = np.linalg.lstsq(A, np.r_[val, 0.0], rcond=None)[0]
    worst = 0.0
    for sides in b.twists:
        left = 0.0
        for k, x in enumerate(sides):
            y = sides[(k + 1) % len(sides)]
            here = step[frozenset((x, y))]
            left += here[y] - here[x]
        worst = max(worst, abs(left))
    return off - off.max(), math.exp(worst), order


# ----------------------------------------------------------------- the fold
def follow(sh, delay, C, membrane=100.0, crease=3.0, panel=0.05, turn=5.0, limit=60.0, path=fp.Path, el=None, most=0.03, log=None):
    """Fold the flat sheet along the recipe (delay per hinge), no crease more
    than turn degrees further at a time. Every shape on the way."""
    el = el or fp.Elastic(sh, membrane)
    el.soft, el.stiff, el.right = 1.2, 1.0, 30.0
    cr, full = sh.s.crease, sh.s.full
    el.k = np.where(cr, crease * sh.s.kp, panel * sh.s.kp)
    P = path(sh, el, drag=1e-6)
    P.ip.set_num_threads(1)
    X = np.column_stack([sh.V, np.zeros(sh.n)])
    P.trail = [X]
    fp.live.begin(sh, C)
    fp.live.stage = "following the recipe"
    share = lambda s: 2 / math.pi * np.arctan(np.exp(np.minimum(s + delay, 50.0)))
    s, last, t0 = -4.5, np.zeros(len(cr)), time.time()
    last = share(s) * cr
    while s < 5.0 - delay[cr].min() and time.time() - t0 < limit:
        ds = 0.5
        while ds > 0.01 and 180 * np.abs(share(s + ds) - last)[cr].max() > turn:
            ds *= 0.8
        s += ds
        last = share(s) * cr
        el.target = full * last
        X = P.step(X, iters=12, tol=2e-3)
        el.ref = el.phi(X)
        a = np.degrees(el.ref * np.sign(full))[cr]
        fp.live.detail = f"{180 * last[cr].mean():.0f} wanted, stretch {100 * el.stretch(X).max():.1f} %"
        if log:
            log(f"    wanted {180 * last[cr].mean():4.0f}, is {a.mean():4.0f}, least {a.min():4.0f}, stretch {100 * el.stretch(X).max():.2f} %")
    if a.min() < 170:                                     # what the recipe left open: pushed shut, harder and harder
        fp.live.stage = "closing"
        el.target = full.copy()
        for push in (2, 4, 8, 16, 32) if most < 0.1 else (2, 4, 8, 16, 32, 64, 128, 32, 8, 2):
            el.k = np.where(cr, push * crease * sh.s.kp, panel * sh.s.kp)
            for _ in range(4):
                X = P.step(X, iters=12, tol=2e-3)
                el.ref = el.phi(X)
            a = np.degrees(el.ref * np.sign(full))[cr]
            if log:
                log(f"    closing x{push}: {a.mean():4.0f}, least {a.min():4.0f}, stretch {100 * el.stretch(X).max():.2f} %")
            if a.min() > 170 or el.stretch(X).max() > most or time.time() - t0 > limit:
                break
    return np.array(P.trail), a


def bending(sh, K):
    """How much the panels bend at worst on the way: the surface strain in
    percent of a 0.4 mm sheet."""
    worst = 0.0
    for X in K[::3]:
        worst = max(worst, float(np.percentile(sh.s.fields(X)["bend"], 98)))
    return 100 * worst


def prove(b, mv, at, log=None):
    """Fold one version along its recipe and check it."""
    t0 = time.time()
    delay, off, order = recipe(b, mv, at)
    r = dict(block=b.name, mv="".join("M" if m > 0 else "V" for m in mv), sides="".join("MV"[mv[k] < 0] for k in b.sides),
             mismatch=round(off, 3), order=order)
    try:
        sh = fp.Sheet((b.sheet, b.creases(mv)), refine=2)
    except SystemExit as e:
        return dict(r, passed=False, why="can't be stacked: " + str(e)), None, None
    line = np.zeros(len(sh.s.crease))                     # which line of the block each crease hinge lies on
    mid = 0.5 * (sh.V[sh.s.hj] + sh.V[sh.s.hk])
    d = np.array([[fp._segdist(m, np.array(p), np.array(q)) for p, q in b.lines] for m in mid])
    line = np.where(sh.s.crease, delay[d.argmin(1)], 0.0)
    K, a = follow(sh, line, b.C, log=log)
    done = float(a.min())
    P = fp.Path(sh, fp.Elastic(sh))
    P.ip.set_num_threads(1)
    if done > 140:
        K = np.concatenate([K, np.array(fp.press(sh, K[-1], log=None)[::-1][1:]).reshape(-1, sh.n, 3)])
    K, _ = fp.thin(P, K, np.zeros(len(K)), 0.6)       # short steps: turning parts shrink on longer ones
    raw = max(float(P.el.stretch(X).max()) for X in K)
    if raw > 0.02 and raw < 0.12:
        K = fp.polish(sh, K[::-1], limit=0.02, rounds=3, jobs=1, log=None)[::-1]
    v = fp.verify(sh, K, 1, b.C)
    r.update(passed=fp.passed(v), why="; ".join(fp.failures(v)), closed=v["closed"], least=round(v["end_min"], 1), mean=round(v["end_mean"], 1),
             stretch=round(100 * v["stretch_max"], 2), stretch_first=round(100 * raw, 2), bend=round(bending(sh, K), 2),
             turn=round(v.get("twist_least", 1.0), 2), steps=v["steps"], seconds=round(time.time() - t0, 1))
    return r, sh, K


def _one(job):
    name, i, length = job
    if length is None:
        b = blocks()[name]
        mvs, at = ways(b)
    else:
        T = {t[0]: t for t in twists()}
        b = pair(*(T[x] for x in name.split("+")), length)
        mvs, at = best_ways(b)
    fp.live.name = f"{name}_{i}" + (f"_{length:g}mm" if length else "")
    r, _, K = prove(b, mvs[i], at)
    if length:
        r["length"] = length
        r["sides"] = "+".join("".join("MV"[mvs[i][k] < 0] for k in t) for t in b.twists)
    return dict(r, version=i), K


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", help="blocks (default: all)")
    ap.add_argument("--only", type=int, help="one version, with its log")
    ap.add_argument("--pairs", action="store_true", help="join the twists two by two instead")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--out", help="write the results to this .json file")
    a = ap.parse_args()
    B = blocks()
    names = a.names or list(B)
    if a.only is not None:
        b = B[names[0]]
        mvs, at = ways(b)
        r, _, _ = prove(b, mvs[a.only], at, log=print)
        print(r)
        return
    jobs = [(n, i, None) for n in names for i in range(len(ways(B[n])[0]))]
    if a.pairs:
        T = [t[0] for t in twists() if not a.names or t[0] in a.names]
        names = [f"{x}+{y}" for i, x in enumerate(T) for y in T[i:]]
        jobs = [(n, i, 8.0 * k) for n in names for i in range(2) for k in (1, 2, 4, 6)
                if pair(*(t for w in n.split('+') for t in twists() if t[0] == w), 8.0 * k) is not None]
    print(f"{len(jobs)} versions")
    got = []
    with ProcessPoolExecutor(a.jobs, mp_context=mp.get_context("fork")) as pool:      # (its workers may have children)
        for f in as_completed([pool.submit(_one, j) for j in jobs]):
            r, _ = f.result()
            got.append(r)
            print(f"{r['block']:{25 if a.pairs else 11}s} {r['version']:2d} {(r['sides'] or r['mv']) + (f" {r['length']:g} mm" if 'length' in r else ''):7s} mismatch x{r['mismatch']:<7.3g}{'order ' if r['order'] else '      '}",
                  "PASSED" if r["passed"] else "failed", " ".join(f"{k} {r[k]}" for k in ("closed", "least", "turn", "stretch_first", "stretch", "bend", "seconds") if k in r),
                  "" if r["passed"] else "| " + r["why"][:150], flush=True)
    got.sort(key=lambda r: (names.index(r["block"]), r["version"]))
    if a.out:
        json.dump(got, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
