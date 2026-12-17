#!/usr/bin/env python3
"""Fold a sheet flat, step by step, the way origami diagrams do.

The sheet is a set of convex paper facets. Each facet knows where it lies in
the folded model (an isometry, possibly a mirror) and which of its sides
faces the viewer. Every fold is a line in the folded model; the facets you
name are cut along it and the part on one side is turned over onto the rest:

    valley    toward the viewer, on top of what it lands on
    mountain  away from the viewer, under what it lands on
    tuck      toward the viewer, but slid under the facets you name (a tuck
              under a flap)

Overlapping facets keep a pairwise "above" relation, updated by every fold
(the turned layers reverse their order). That is all a flat fold needs.

After every step the sheet is checked: paper that is joined must stay
joined (a fold that leaves part of a layer behind is an error). At the end the
crease pattern is read off the folded state: two facets that meet along an
edge and lie on top of each other make a crease, a valley if their printed
faces meet inside the fold, a mountain if their backs do. This crease pattern
is compared with the one the .scad file makes, so the printed grooves are
exactly the ones the folding sequence needs.

Used by tools/make_modular_guides.py to draw the step diagrams.
"""
import math

import numpy as np

EPS = 1e-7


def cross2(a, b):
    return float(a[0] * b[1] - a[1] * b[0])


# ------------------------------------------------------------ 2D geometry
def area(P):
    P = np.asarray(P)
    return 0.5 * float(np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]))


def ccw(P):
    P = np.asarray(P, float)
    return P if area(P) > 0 else P[::-1].copy()


def side_of(p, a, d):
    """>0 left of the line through a with direction d."""
    return d[0] * (p[..., 1] - a[1]) - d[1] * (p[..., 0] - a[0])


def clip(P, a, d, keep=1):
    """Part of convex polygon P on one side of a line (keep=1 left, -1 right)."""
    out = []
    n = len(P)
    s = side_of(np.asarray(P), a, d) * keep
    for i in range(n):
        p, q = P[i], P[(i + 1) % n]
        sp, sq = s[i], s[(i + 1) % n]
        if sp >= -EPS:
            out.append(p)
        if (sp > EPS and sq < -EPS) or (sp < -EPS and sq > EPS):
            t = sp / (sp - sq)
            out.append(p + t * (q - p))
    if len(out) < 3:
        return None
    out = np.array(out)
    # drop repeated points
    keepi = [0] + [i for i in range(1, len(out)) if np.linalg.norm(out[i] - out[i - 1]) > 1e-9]
    out = out[keepi]
    if len(out) > 1 and np.linalg.norm(out[0] - out[-1]) < 1e-9:
        out = out[:-1]
    if len(out) < 3 or abs(area(out)) < 1e-9:
        return None
    return out


def intersect(P, Q):
    """Intersection of two convex CCW polygons (None if it has no area)."""
    R = np.asarray(P, float)
    for i in range(len(Q)):
        a, b = Q[i], Q[(i + 1) % len(Q)]
        R = clip(R, a, b - a, 1)
        if R is None:
            return None
    return R if abs(area(R)) > 1e-6 else None


def reflect_matrix(a, d):
    """3x3 matrix of the reflection across the line through a, direction d."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    R = np.array([[d[0] ** 2 - d[1] ** 2, 2 * d[0] * d[1]], [2 * d[0] * d[1], d[1] ** 2 - d[0] ** 2]])
    t = np.asarray(a, float) - R @ a
    M = np.eye(3)
    M[:2, :2], M[:2, 2] = R, t
    return M


def apply(M, P):
    P = np.asarray(P, float)
    return P @ M[:2, :2].T + M[:2, 2]


# ----------------------------------------------------------------- facets
class Facet:
    __slots__ = ("paper", "M", "id")

    def __init__(self, paper, M, fid):
        self.paper = ccw(paper)
        self.M = M
        self.id = fid

    @property
    def side(self):
        """+1: the printed face is toward the viewer."""
        return 1 if np.linalg.det(self.M[:2, :2]) > 0 else -1

    def folded(self):
        return ccw(apply(self.M, self.paper))

    def centroid(self):
        return self.paper.mean(0)


class Step:
    """A snapshot for the diagrams: the state before a fold and the fold itself."""

    def __init__(self, facets, above, fold, caption):
        self.facets = [(f.folded(), f.side, f.id) for f in facets]
        self.above = set(above)
        self.fold = fold          # dict(line=(p, q), kind, move=point) or None
        self.caption = caption


class Sheet:
    def __init__(self, pieces):
        """pieces: convex polygons (paper coordinates) that together make the
        sheet; the printed face is toward the viewer to begin with."""
        self.facets = []
        self.next_id = 0
        for P in pieces:
            self.facets.append(Facet(np.asarray(P, float), np.eye(3), self._id()))
        self.above = set()        # (a, b): facet a lies on b (ids), for overlapping facets
        self.steps = []
        self.joins = self._joins()

    def _id(self):
        self.next_id += 1
        return self.next_id - 1

    def by_id(self):
        return {f.id: f for f in self.facets}

    # ------------------------------------------------------------- topology
    def _joins(self):
        """Pairs of facets that share part of an edge in the paper (joined paper)."""
        out = []
        F = self.facets
        segs = []
        for f in F:
            P = f.paper
            for i in range(len(P)):
                segs.append((f.id, P[i], P[(i + 1) % len(P)]))
        for i in range(len(segs)):
            fa, a0, a1 = segs[i]
            d = a1 - a0
            L = np.linalg.norm(d)
            u = d / L
            for j in range(i + 1, len(segs)):
                fb, b0, b1 = segs[j]
                if fb == fa:
                    continue
                if abs(cross2(u, b0 - a0)) > 1e-6 or abs(cross2(u, b1 - a0)) > 1e-6:
                    continue
                t0, t1 = sorted((float(u @ (b0 - a0)), float(u @ (b1 - a0))))
                lo, hi = max(0.0, t0), min(L, t1)
                if hi - lo > 1e-6:
                    out.append((fa, fb, a0 + lo * u, a0 + hi * u))
        return out

    def check_joined(self, where=""):
        fid = self.by_id()
        for a, b, p, q in self.joins:
            A, B = fid[a], fid[b]
            for x in (p, q):
                if np.linalg.norm(apply(A.M, x) - apply(B.M, x)) > 1e-6:
                    raise ValueError(f"{where}: paper torn between facets {a} and {b} at {x}")

    # ---------------------------------------------------------------- folds
    def fold(self, p, q, move, kind="valley", select=None, under=None, caption="", record=True):
        """Fold along the line p-q (folded-model coordinates). move: a point on
        the side that turns over. select(facet) picks the layers that fold
        (default: all); under(facet) names the facets a tuck slides under."""
        p, q, move = (np.asarray(v, float) for v in (p, q, move))
        d = q - p
        sgn = 1 if side_of(move, p, d) > 0 else -1
        if record:
            self.steps.append(Step(self.facets, self.above, dict(line=(p, q), kind=kind, move=move), caption))
        R = reflect_matrix(p, d)
        new, moved, parent = [], set(), {}
        region = []                    # the moving paper, before it moves (for the arrow)
        for f in self.facets:
            if select is not None and not select(f):
                new.append(f)
                parent[f.id] = f.id
                continue
            Minv = np.linalg.inv(f.M)
            pp, qq = apply(Minv, p), apply(Minv, q)
            dd = qq - pp
            # sign convention in paper coordinates: same side as in the folded model
            flip = 1 if f.side == 1 else -1
            on_move = clip(f.paper, pp, dd, sgn * flip)
            stay = clip(f.paper, pp, dd, -sgn * flip)
            if on_move is None:
                new.append(f)
                parent[f.id] = f.id
                continue
            region.append(apply(f.M, on_move))
            if stay is None:
                f.M = R @ f.M
                new.append(f)
                moved.add(f.id)
                parent[f.id] = f.id
                continue
            a = Facet(stay, f.M.copy(), self._id())
            b = Facet(on_move, R @ f.M, self._id())
            new += [a, b]
            moved.add(b.id)
            parent[a.id] = parent[b.id] = f.id
        if record:
            self.steps[-1].fold["region"] = region
        # layer relation: inherit from parents, then update
        old_above = self.above
        self.facets = new
        fid = self.by_id()
        poly = {f.id: f.folded() for f in new}
        above = set()
        ids = [f.id for f in new]
        under_ids = {f.id for f in new if under is not None and f.id not in moved and under(f)}
        mixed = []
        for i in range(len(ids)):
            for j in range(i + 1, len(ids)):
                a, b = ids[i], ids[j]
                if intersect(poly[a], poly[b]) is None:
                    continue
                pa, pb = parent[a], parent[b]
                ma, mb = a in moved, b in moved
                if ma == mb:
                    if pa == pb:
                        raise ValueError(f"{caption}: facet {pa} overlaps itself")
                    if (pa, pb) in old_above:
                        rel = (a, b)
                    elif (pb, pa) in old_above:
                        rel = (b, a)
                    else:
                        raise ValueError(f"{caption}: facets {a} and {b} overlap with no order")
                    if ma:                      # turned over together: order reverses
                        rel = rel[::-1]
                    above.add(rel)
                else:
                    mixed.append((a, b) if ma else (b, a))
        if kind == "tuck":
            # whatever lies on a facet the tuck slides under, where the tucked
            # layer is too, is also above the tucked layer
            changed = True
            while changed:
                changed = False
                for (x, y) in list(above):
                    if y in under_ids and x not in under_ids and x not in moved:
                        for m, s in mixed:
                            if s == x:
                                mx = intersect(poly[m], poly[x])
                                if mx is not None and intersect(mx, poly[y]) is not None:
                                    under_ids.add(x)
                                    changed = True
                                    break
        for m, s in mixed:
            if kind == "valley":
                above.add((m, s))
            elif kind == "mountain":
                above.add((s, m))
            elif kind == "tuck":
                above.add((s, m) if s in under_ids else (m, s))
            else:
                raise ValueError(kind)
        self.above = above
        # joins: recompute (cheap) and check the paper didn't tear
        self.joins = self._joins()
        self.check_joined(caption or "fold")
        self.check_order(caption)
        return self

    def turn_over(self, caption="Turn over"):
        """Turn the model over, left to right."""
        self.steps.append(Step(self.facets, self.above, None, caption))
        Fx = np.diag([-1.0, 1.0, 1.0])
        for f in self.facets:
            f.M = Fx @ f.M
        self.above = {(b, a) for a, b in self.above}
        return self

    def rotate(self, degrees):
        """Rotate the model in its plane (no diagram step)."""
        c, s = math.cos(math.radians(degrees)), math.sin(math.radians(degrees))
        Rm = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        for f in self.facets:
            f.M = Rm @ f.M
        return self

    def mark(self, lines, caption):
        """A diagram step that only shows fold lines [(p, q, kind)] (folds to
        crease and open again), without folding."""
        self.steps.append(Step(self.facets, self.above,
                               dict(lines=[(np.asarray(p, float), np.asarray(q, float), k) for p, q, k in lines]),
                               caption))
        return self

    def finish(self, caption):
        self.steps.append(Step(self.facets, self.above, None, caption))
        return self

    def check_order(self, where=""):
        """Wherever facets overlap, their order there must have no cycle (a
        cycle between facets that never all meet at one point is fine: the
        pinwheel locks of modular units are like that)."""
        cells(self.facets, self.above, where)

    # ----------------------------------------------------------- read-out
    def creases(self):
        """The crease pattern of the folded state: [(p, q, mv)] in paper
        coordinates, mv +1 mountain / -1 valley seen from the printed face.
        Collinear touching pieces are merged."""
        fid = self.by_id()
        raw = []
        for a, b, p, q in self.joins:
            A, B = fid[a], fid[b]
            if np.abs(A.M - B.M).max() < 1e-6:
                continue                                    # same layer, flat
            if (a, b) in self.above:
                top, bot = A, B
            elif (b, a) in self.above:
                top, bot = B, A
            else:
                raise ValueError(f"crease between facets {a} and {b} without a layer order")
            if top.side == -1 and bot.side == 1:
                mv = -1
            elif top.side == 1 and bot.side == -1:
                mv = 1
            else:
                raise ValueError(f"facets {a} and {b} meet at a crease with the same side up")
            raw.append((p, q, mv))
        return merge_segments(raw)

    def outline(self):
        """Edges of the paper (not shared by two facets), merged."""
        segs = []
        shared = [(p, q) for _, _, p, q in self.joins]
        for f in self.facets:
            P = f.paper
            for i in range(len(P)):
                a, b = P[i], P[(i + 1) % len(P)]
                # remove the parts covered by joins
                rest = [(0.0, 1.0)]
                d = b - a
                L2 = float(d @ d)
                for p, q in shared:
                    if abs(cross2(d, p - a)) > 1e-6 * math.sqrt(L2) or abs(cross2(d, q - a)) > 1e-6 * math.sqrt(L2):
                        continue
                    t0, t1 = sorted((float(d @ (p - a)) / L2, float(d @ (q - a)) / L2))
                    nxt = []
                    for lo, hi in rest:
                        if t1 <= lo + 1e-9 or t0 >= hi - 1e-9:
                            nxt.append((lo, hi))
                            continue
                        if t0 > lo + 1e-9:
                            nxt.append((lo, t0))
                        if t1 < hi - 1e-9:
                            nxt.append((t1, hi))
                    rest = nxt
                for lo, hi in rest:
                    segs.append((a + lo * d, a + hi * d, 9))
        return merge_segments(segs)


def merge_segments(raw):
    """Merge collinear overlapping/touching segments with the same mv."""
    out = []
    used = [False] * len(raw)
    for i, (p, q, mv) in enumerate(raw):
        if used[i]:
            continue
        used[i] = True
        d = (q - p) / np.linalg.norm(q - p)
        lo, hi = 0.0, float(np.linalg.norm(q - p))
        grown = True
        while grown:
            grown = False
            for j, (p2, q2, mv2) in enumerate(raw):
                if used[j] or mv2 != mv:
                    continue
                if abs(cross2(d, p2 - p)) > 1e-6 or abs(cross2(d, q2 - p)) > 1e-6:
                    continue
                t0, t1 = sorted((float(d @ (p2 - p)), float(d @ (q2 - p))))
                if t0 <= hi + 1e-6 and t1 >= lo - 1e-6:
                    lo, hi = min(lo, t0), max(hi, t1)
                    used[j] = True
                    grown = True
        out.append((p + lo * d, p + hi * d, mv))
    return out


def same_pattern(a, b, tol=1e-4):
    """Compare two crease lists [(p, q, mv)] (as sets of merged segments).
    Returns a list of differences (empty when equal)."""
    def key(s):
        p, q, mv = s
        p, q = np.asarray(p, float), np.asarray(q, float)
        if (p[0], p[1]) > (q[0], q[1]):
            p, q = q, p
        return p, q, mv
    A = [key(s) for s in merge_segments([(np.asarray(p, float), np.asarray(q, float), m) for p, q, m in a])]
    B = [key(s) for s in merge_segments([(np.asarray(p, float), np.asarray(q, float), m) for p, q, m in b])]
    diffs = []
    left = list(B)
    for p, q, mv in A:
        hit = None
        for k, (p2, q2, mv2) in enumerate(left):
            if np.linalg.norm(p - p2) < tol and np.linalg.norm(q - q2) < tol:
                hit = k
                break
        if hit is None:
            diffs.append(f"only in the folding sequence: {p.round(3)}-{q.round(3)} {'M' if mv > 0 else 'V'}")
            continue
        if left[hit][2] != mv:
            diffs.append(f"{p.round(3)}-{q.round(3)}: sequence says {'M' if mv > 0 else 'V'}, scad says {'M' if left[hit][2] > 0 else 'V'}")
        left.pop(hit)
    for p, q, mv in left:
        diffs.append(f"only in the scad file: {p.round(3)}-{q.round(3)} {'M' if mv > 0 else 'V'}")
    return diffs



def inside_convex(c, P):
    n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]
        if cross2(b - a, c - a) < -1e-9:
            return False
    return True


def cells(facets, above, where=""):
    """Split the facets where other facets' edges cross them and find, for
    every piece, the facets covering it and which one is on top.
    facets: Facet objects or (polygon, side, id) tuples.
    Returns [(piece polygon, facet id, side, on top)]."""
    items = []
    for f in facets:
        if isinstance(f, Facet):
            items.append((f.folded(), f.side, f.id))
        else:
            items.append((ccw(f[0]), f[1], f[2]))
    out = []
    for P, side, fid in items:
        pieces = [P]
        for Q, _, gid in items:
            if gid == fid or intersect(P, Q) is None:
                continue
            for i in range(len(Q)):
                a, b = Q[i], Q[(i + 1) % len(Q)]
                nxt = []
                for X in pieces:
                    l, r = clip(X, a, b - a, 1), clip(X, a, b - a, -1)
                    nxt += [Y for Y in (l, r) if Y is not None]
                pieces = nxt
        for X in pieces:
            c = X.mean(0)
            cover = [gid for Q, _, gid in items if gid != fid and inside_convex(c, Q)]
            top = True
            for g in cover:
                if (g, fid) in above:
                    top = False
                elif (fid, g) not in above:
                    raise ValueError(f"{where}: facets {fid} and {g} overlap with no order")
            if top:
                # the others there must be ordered without a cycle
                group = cover + [fid]
                below = {i: {j for j in group if (i, j) in above} for i in group}
                seen, stack = set(), set()

                def dfs(i):
                    if i in stack:
                        raise ValueError(f"{where}: the layers at {c.round(3)} have a cycle")
                    if i in seen:
                        return
                    stack.add(i)
                    for j in below[i]:
                        dfs(j)
                    stack.discard(i)
                    seen.add(i)
                for i in group:
                    dfs(i)
            out.append((X, fid, side, top))
    return out


# ---------------------------------------------------------------- drawing
def draw_step(ax, step, sheet_order, lw=0.6, front="1.0", back="0.72", arrows=True, view=None):
    """One diagram panel: the model (layers painted bottom to top, printed
    face white, back grey) and the next fold line with its arrow."""
    from matplotlib.patches import Polygon, FancyArrowPatch
    facets = step.facets
    pieces = cells(facets, step.above, step.caption)
    for X, fid, side, top in pieces:
        if top:
            ax.add_patch(Polygon(X, closed=True, facecolor=front if side == 1 else back,
                                 edgecolor="none", linewidth=0))
    # edges: a facet's outline wherever that facet is the top layer
    segs = []
    for X, fid, side, top in pieces:
        if not top:
            continue
        P = dict((f[2], ccw(f[0])) for f in facets)[fid]
        for i in range(len(X)):
            a, b = X[i], X[(i + 1) % len(X)]
            m = (a + b) / 2
            for j in range(len(P)):
                u, v = P[j], P[(j + 1) % len(P)]
                if abs(cross2(v - u, m - u)) < 1e-7 * np.linalg.norm(v - u) and \
                        abs(cross2(v - u, b - a)) < 1e-7 * np.linalg.norm(v - u) * np.linalg.norm(b - a):
                    segs.append([a, b])
                    break
    from matplotlib.collections import LineCollection
    ax.add_collection(LineCollection(segs, colors="black", linewidths=lw, capstyle="round"))
    pts = np.vstack([P for P, _, _ in facets])
    lo, hi = pts.min(0), pts.max(0)
    span = float(max(hi - lo))
    if step.fold is not None and "lines" in step.fold:
        for p, q, kind in step.fold["lines"]:
            d = (q - p) / np.linalg.norm(q - p)
            a, b = p - 0.04 * span * d, q + 0.04 * span * d
            style = (0, (5, 3)) if kind == "valley" else (0, (6, 2, 1.2, 2, 1.2, 2))
            ax.plot([a[0], b[0]], [a[1], b[1]], color="black", lw=lw * 1.5, ls=style, solid_capstyle="butt")
    elif step.fold is not None:
        p, q = step.fold["line"]
        d = (q - p) / np.linalg.norm(q - p)
        n = np.array([-d[1], d[0]])
        region = step.fold.get("region") or [pts]
        R = np.vstack(region)
        if n @ (step.fold["move"] - p) < 0:
            n = -n
        # the line across the moving paper (and the paper it lands on), a little longer
        near = R[np.abs((R - p) @ n) < 1e-6 * span + 1e-9]
        ts = (near - p) @ d if len(near) >= 2 else (R - p) @ d
        t0, t1 = float(ts.min()) - 0.07 * span, float(ts.max()) + 0.07 * span
        a, b = p + t0 * d, p + t1 * d
        style = (0, (5, 3)) if step.fold["kind"] in ("valley", "tuck") else (0, (6, 2, 1.2, 2, 1.2, 2))
        ax.plot([a[0], b[0]], [a[1], b[1]], color="black", lw=lw * 1.5, ls=style, solid_capstyle="butt")
        if arrows:
            # from the middle of the moving paper to where it lands
            area_w = [abs(area(P)) for P in region]
            c = sum(w * P.mean(0) for w, P in zip(area_w, region)) / sum(area_w)
            foot = p + d * float(d @ (c - p))
            dist = max(float(n @ (c - p)), 0.12 * span)
            src = foot + n * dist * 0.75
            dst = foot - n * dist * 0.75
            mountain = step.fold["kind"] == "mountain"
            ax.add_patch(FancyArrowPatch(src, dst, connectionstyle=f"arc3,rad={0.4 if not mountain else -0.4}",
                                         arrowstyle="-|>", mutation_scale=9, lw=0.9, color="black",
                                         linestyle="-" if not mountain else (0, (2, 1.5))))
    pad = 0.08 * span
    if view is None:
        ax.set_xlim(lo[0] - pad, hi[0] + pad)
        ax.set_ylim(lo[1] - pad, hi[1] + pad)
    else:
        ax.set_xlim(*view[0])
        ax.set_ylim(*view[1])
    ax.set_aspect("equal")
    ax.axis("off")
