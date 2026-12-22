#!/usr/bin/env python3
"""Check that a crease-pattern .scad file (one using creasesheet.scad) folds flat.

    python3 tools/verify_creases.py miuraori.scad [-D columns=12 ...] [--png out.png] [--solve]

OpenSCAD is run with verify=true, which makes crease_sheet() echo every crease
(already clipped to the sheet), every hole, every cut-out and the sheet size.
The script then:

  * builds the planar crease graph, splitting creases wherever they cross or
    touch, so a crease that crosses another without a proper vertex is caught;
    the sheet outline and cut-outs are free paper edges;
  * at every interior vertex checks
      - even degree (a crease that stops in the middle of the sheet fails),
      - Kawasaki: alternate angles sum to 180 degrees,
      - the mountain/valley assignment, with the crimp test (Maekawa and the
        big-little-big lemma together decide if one vertex can fold flat);
  * folds the whole sheet (each face reflected across the creases from a root
    face) and checks every crease agrees with that fold, i.e. the flat-folded
    state exists and is unique (this also covers sheets with cut-outs, where
    Kawasaki alone isn't enough);
  * with --solve, searches for any mountain/valley assignment that works at
    every vertex, independently of the file's own: "NO" proves the pattern
    can't fold flat whatever you do;
  * reports physical limits: narrowest panel, smallest corner angle, holes that
    miss a vertex or overlap each other;
  * optionally draws the crease pattern and the folded state to a PNG.

3D patterns (creases with a fourth value, the part of a full fold they stop
at: CP_FOLD lines) aren't meant to fold flat: for them only the structure is
checked (no loose crease ends, no conflicting overlaps); tools/foldsim.py
folds them into their shape.

Exit status is 0 when the pattern passes, 1 otherwise. Local and fold-map checks
do not prove the layers can be stacked without the paper passing through
itself (that is NP-hard in general). Most patterns here are classic ones whose
layer order is known to work; for the others only a fold will tell.
"""
import argparse
import math
import os
import subprocess
import sys
import tempfile
import itertools
from collections import defaultdict, deque

import numpy as np

MERGE_TOL = 1e-4      # mm: points closer than this are the same vertex
ANGLE_TOL = 1e-3      # degrees
BOUNDARY = 9          # mv code used for the sheet outline


# --------------------------------------------------------------------- input
def num(s):
    f, a, b = s.split(":")
    return float(f) + float(a) / 1e6 + float(b) / 1e12


def run_openscad(scad, defines):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "out.echo")
        cmd = ["openscad", "-o", out, "-D", "verify=true"]
        for x in defines:
            cmd += ["-D", x]
        cmd.append(scad)
        r = subprocess.run(cmd, capture_output=True, text=True)
        text = open(out).read() if os.path.exists(out) else ""
    # OpenSCAD 2021 writes assert failures into the echo file, other versions to stderr
    problems = [l for l in (r.stderr + "\n" + text).splitlines() if l.startswith(("WARNING", "ERROR"))]
    if r.returncode != 0 or problems:
        sys.exit("OpenSCAD failed:\n" + "\n".join(problems or [r.stderr]))
    sheet, creases, holes, params = None, [], [], {}
    for line in text.splitlines():
        if not line.startswith('ECHO: "CP_'):
            if line.startswith("ECHO:"):
                print("  openscad:", line[6:])
            continue
        f = line[len('ECHO: "'):-1].split(";")
        if f[0] == "CP_SHEET":
            sheet = dict(w=num(f[1]), h=num(f[2]), creasewidth=num(f[3]), holediameter=num(f[4]),
                         sheetthickness=num(f[5]) if len(f) > 6 else 0.4,
                         creasethickness=num(f[6]) if len(f) > 6 else 0.2)
        elif f[0] == "CP_CREASE":
            creases.append(((num(f[1]), num(f[2])), (num(f[3]), num(f[4])), int(f[5])))
        elif f[0] == "CP_FOLD":                      # 3D pattern: the part of a full fold a crease ends at
            sheet.setdefault("fold", []).append(((num(f[1]), num(f[2])), (num(f[3]), num(f[4])), num(f[5])))
        elif f[0] == "CP_CUT":
            v = [num(x) for x in f[1:]]
            sheet.setdefault("cutouts", []).append(list(zip(v[0::2], v[1::2])))
        elif f[0] == "CP_OUTLINE":                   # sheet outline, when it isn't the rectangle
            v = [num(x) for x in f[1:]]
            params["_outline"] = list(zip(v[0::2], v[1::2]))
        elif f[0] == "CP_PARAM":                     # pattern parameters for the other tools
            params[f[1]] = num(f[2])
        elif f[0] == "CP_HOLE":
            holes.append((num(f[1]), num(f[2])))
    if sheet is None:
        sys.exit("no CP_SHEET line: does the file call crease_sheet(..., verify = verify)?")
    if "_outline" in params:
        sheet["outline"] = params.pop("_outline")
    sheet["params"] = params
    return sheet, creases, holes


# --------------------------------------------------------------------- graph
class Graph:
    def on_boundary(self, v):
        """True for vertices on the sheet outline or a cut-out (free paper edge)."""
        if not hasattr(self, "_bnd"):
            self._bnd = {i for e, mv in self.edges.items() if mv == BOUNDARY for i in e}
        return v in self._bnd

    def __init__(self):
        self.pts = []
        self.grid = {}
        self.edges = {}       # (i, j) with i < j -> mv
        self.line = {}        # (i, j) -> the full input segment it lies on (precise direction)
        self.src = {}         # (i, j) -> indices of the input segments covering it
        self.conflicts = []

    def vertex(self, p):
        kx, ky = int(math.floor(p[0] / MERGE_TOL)), int(math.floor(p[1] / MERGE_TOL))
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for i in self.grid.get((kx + dx, ky + dy), ()):
                    q = self.pts[i]
                    if abs(q[0] - p[0]) <= MERGE_TOL and abs(q[1] - p[1]) <= MERGE_TOL:
                        return i
        self.pts.append((float(p[0]), float(p[1])))
        self.grid.setdefault((kx, ky), []).append(len(self.pts) - 1)
        return len(self.pts) - 1

    def add_edge(self, i, j, mv, line, src=None):
        if i == j:
            return
        key = (min(i, j), max(i, j))
        if src is not None:
            self.src.setdefault(key, []).append(src)
        if mv == BOUNDARY or key not in self.line:
            self.line[key] = line
        old = self.edges.get(key)
        if old is not None and old != mv:
            if BOUNDARY in (old, mv):
                mv = BOUNDARY          # a crease along the paper's edge folds nothing
            else:
                self.conflicts.append((key, old, mv))
        self.edges[key] = mv


def build_graph(sheet, creases):
    w, h = sheet["w"], sheet["h"]
    segs = list(creases) + [((0, 0), (w, 0), BOUNDARY), ((w, 0), (w, h), BOUNDARY),
                            ((w, h), (0, h), BOUNDARY), ((0, h), (0, 0), BOUNDARY)]
    for poly in sheet.get("cutouts", []):          # cut-out edges are free paper edges too
        segs += [(poly[k], poly[(k + 1) % len(poly)], BOUNDARY) for k in range(len(poly))]
    return arrangement(segs)


def arrangement(segs, track=False):
    """Planar graph of segments [(p, q, mv)], split wherever they cross or touch.
    track=True records in g.src which input segments cover each edge."""
    P = np.array([s[0] for s in segs], float)
    Q = np.array([s[1] for s in segs], float)
    D = Q - P
    L = np.linalg.norm(D, axis=1)
    n = len(segs)
    params = [[0.0, 1.0] for _ in range(n)]
    eps = MERGE_TOL
    for start in range(0, n, 400):
        sl = slice(start, min(n, start + 400))
        Pi, Di, Li = P[sl, None, :], D[sl, None, :], L[sl, None]
        Pj, Dj = P[None, :, :], D[None, :, :]
        r = Pj - Pi
        den = Di[..., 0] * Dj[..., 1] - Di[..., 1] * Dj[..., 0]
        crs = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
        with np.errstate(divide="ignore", invalid="ignore"):
            t = crs(r, Dj) / den
            u = crs(r, Di) / den
        nonpar = np.abs(den) > 1e-12 * Li * L[None, :]
        hit = nonpar & (t * Li >= -eps) & (t * Li <= Li + eps) & (u * L[None, :] >= -eps) & (u * L[None, :] <= L[None, :] + eps)
        ii, jj = np.nonzero(hit)
        for a, b in zip(ii, jj):
            params[start + a].append(float(t[a, b]))
        # endpoints of segment j lying on segment i (covers collinear overlaps)
        for end in (P, Q):
            e = end[None, :, :] - Pi
            tt = (e[..., 0] * Di[..., 0] + e[..., 1] * Di[..., 1]) / (Li * Li)
            dist = np.abs(crs(Di, e)) / Li
            on = (dist <= eps) & (tt * Li >= -eps) & (tt * Li <= Li + eps)
            ii, jj = np.nonzero(on)
            for a, b in zip(ii, jj):
                params[start + a].append(float(tt[a, b]))
    g = Graph()
    for k, (p, q, mv) in enumerate(segs):
        ts = sorted(min(1.0, max(0.0, x)) for x in params[k])
        ids = []
        for x in ts:
            i = g.vertex(P[k] + x * D[k])
            if not ids or ids[-1] != i:
                ids.append(i)
        for a, b in zip(ids, ids[1:]):
            g.add_edge(a, b, mv, (tuple(P[k]), tuple(Q[k])), k if track else None)
    return g


# --------------------------------------------------------------- local checks
def crimp_foldable(sectors, mvs):
    """Single-vertex flat-foldability: crease i sits between sectors i-1 and i."""
    sectors, mvs = list(sectors), list(mvs)
    while len(mvs) > 2:
        n = len(mvs)
        for i in range(n):
            a = sectors[i]
            if a <= sectors[i - 1] + ANGLE_TOL and a <= sectors[(i + 1) % n] + ANGLE_TOL \
                    and mvs[i] != mvs[(i + 1) % n]:
                merged = sectors[i - 1] - a + sectors[(i + 1) % n]
                # remove creases i and i+1 and sectors i-1, i, i+1, insert merged sector
                keep_c = [c for c in range(n) if c not in (i, (i + 1) % n)]
                new_mvs = [mvs[c] for c in keep_c]
                new_sec = []
                for c in keep_c:
                    if (c + 1) % n == i:      # the sector following c is the crimped region
                        new_sec.append(merged)
                    else:
                        new_sec.append(sectors[c])
                sectors, mvs = new_sec, new_mvs
                break
        else:
            return False
    return len(mvs) == 2 and mvs[0] == mvs[1] and abs(sectors[0] - sectors[1]) < 10 * ANGLE_TOL


def check_vertices(g, sheet):
    w, h = sheet["w"], sheet["h"]
    adj = defaultdict(list)
    for (i, j), mv in g.edges.items():
        adj[i].append((j, mv))
        adj[j].append((i, mv))
    errors, info = [], dict(vertices=0, real=[], min_sector=360.0, degrees=defaultdict(int), unassigned=0)
    for v, nbrs in adj.items():
        x, y = g.pts[v]
        if g.on_boundary(v):
            continue
        creases = [(math.degrees(math.atan2(g.pts[j][1] - y, g.pts[j][0] - x)) % 360, mv)
                   for j, mv in nbrs if mv != BOUNDARY]
        creases.sort()
        deg = len(creases)
        ang = [c[0] for c in creases]
        sectors = [(ang[(k + 1) % deg] - ang[k]) % 360 or 360 for k in range(deg)]
        straight = deg == 2 and abs(sectors[0] - 180) < ANGLE_TOL
        where = f"({x:.3f}, {y:.3f})"
        if deg % 2:
            errors.append(f"odd degree {deg} at {where} (a crease ends inside the sheet?)")
            continue
        if not straight:
            info["vertices"] += 1
            info["real"].append(v)
            info["degrees"][deg] += 1
            info["min_sector"] = min(info["min_sector"], min(sectors))
        alt = sum(sectors[0::2])
        if abs(alt - 180) > ANGLE_TOL:
            errors.append(f"Kawasaki fails at {where}: alternate sectors sum to {alt:.4f}")
            continue
        mvs = [c[1] for c in creases]
        if 0 in mvs:
            info["unassigned"] += 1
            continue
        m = mvs.count(1)
        if abs(m - (deg - m)) != 2:
            errors.append(f"Maekawa fails at {where}: {m} mountains, {deg - m} valleys")
        elif not crimp_foldable(sectors, mvs):
            errors.append(f"mountain/valley assignment can't fold flat at {where} (big-little-big)")
    return errors, info


# ------------------------------------------------------------ MV solver
def solve_mv(g, sheet, prefer=None):
    """Search for any mountain/valley assignment that lets every vertex fold flat.

    Each interior vertex allows only the assignments that pass the crimp test;
    the search propagates those constraints and backtracks when stuck.
    Returns {edge: mv} or None when no assignment exists."""
    w, h = sheet["w"], sheet["h"]
    adj = defaultdict(list)
    for (i, j), mv in g.edges.items():
        if mv != BOUNDARY:
            adj[i].append((j, (i, j)))
            adj[j].append((i, (i, j)))
    cons, var_cons = [], defaultdict(list)
    for v, nbrs in adj.items():
        x, y = g.pts[v]
        if g.on_boundary(v):
            continue
        cr = sorted(((math.degrees(math.atan2(g.pts[j][1] - y, g.pts[j][0] - x)) % 360, e) for j, e in nbrs))
        d = len(cr)
        ang = [c[0] for c in cr]
        sectors = [(ang[(k + 1) % d] - ang[k]) % 360 or 360 for k in range(d)]
        allowed = [t for t in itertools.product((1, -1), repeat=d) if crimp_foldable(sectors, t)]
        if not allowed:
            return None
        for _, e in cr:
            var_cons[e].append(len(cons))
        cons.append(([e for _, e in cr], allowed))
    prefer = prefer or {}
    sys.setrecursionlimit(100000)

    def propagate(assign, queue):
        while queue:
            vars_, allowed = cons[queue.pop()]
            ok = [t for t in allowed if all(assign.get(x, t[i]) == t[i] for i, x in enumerate(vars_))]
            if not ok:
                return False
            for i, x in enumerate(vars_):
                if x not in assign:
                    vals = {t[i] for t in ok}
                    if len(vals) == 1:
                        assign[x] = vals.pop()
                        queue.extend(var_cons[x])
        return True

    order = sorted(var_cons, key=lambda e: (g.pts[e[0]][0], g.pts[e[0]][1]))

    def search(assign):
        free = next((e for e in order if e not in assign), None)
        if free is None:
            return assign
        first = prefer.get(free, 1) or 1
        for val in (first, -first):
            a = dict(assign)
            a[free] = val
            if propagate(a, list(var_cons[free])):
                r = search(a)
                if r is not None:
                    return r
        return None

    start = {}
    if not propagate(start, list(range(len(cons)))):
        return None
    sol = search(start)
    if sol is None:
        return None
    for e in g.edges:                       # creases touching no interior vertex
        if g.edges[e] != BOUNDARY and e not in sol:
            sol[e] = prefer.get(e, 1) or 1
    return sol


# ------------------------------------------------------------------ fold map
def faces_of(g):
    out = defaultdict(list)
    for (i, j) in g.edges:
        out[i].append(j)
        out[j].append(i)
    order = {}
    for v, nb in out.items():
        x, y = g.pts[v]
        nb.sort(key=lambda j: math.atan2(g.pts[j][1] - y, g.pts[j][0] - x))
        order[v] = {j: k for k, j in enumerate(nb)}
    face_of = {}
    faces = []
    for (i, j) in list(g.edges) + [(j, i) for (i, j) in g.edges]:
        if (i, j) in face_of:
            continue
        loop, he = [], (i, j)
        while he not in face_of:
            face_of[he] = len(faces)
            loop.append(he[0])
            u, v = he
            nb = out[v]
            w = nb[(order[v][u] - 1) % len(nb)]
            he = (v, w)
        faces.append(loop)
    area = [0.5 * sum(g.pts[a][0] * g.pts[b][1] - g.pts[b][0] * g.pts[a][1]
                      for a, b in zip(f, f[1:] + f[:1])) for f in faces]
    return faces, face_of, area


def reflection(p, q):
    d = np.subtract(q, p)
    d = d / np.linalg.norm(d)
    R = np.array([[2 * d[0] ** 2 - 1, 2 * d[0] * d[1]], [2 * d[0] * d[1], 2 * d[1] ** 2 - 1]])
    T = np.eye(3)
    T[:2, :2] = R
    T[:2, 2] = np.asarray(p) - R @ np.asarray(p)
    return T


def inside(p, poly):
    x, y = p
    c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < x1 + (y - y1) * (x2 - x1) / (y2 - y1):
            c = not c
    return c


def fold(g, cutouts=()):
    faces, face_of, area = faces_of(g)
    inner = [k for k, a in enumerate(area) if a > 1e-9]
    if cutouts:                                      # faces that are holes in the sheet
        def interior_point(f):
            pts = np.array([g.pts[v] for v in faces[f]])
            for k in range(len(pts)):                # centroid of an ear: inside the face
                a, b, c = pts[k - 1], pts[k], pts[(k + 1) % len(pts)]
                cand = (a + b + c) / 3
                if inside(cand, [tuple(p) for p in pts]):
                    return cand
            return pts.mean(axis=0)
        inner = [k for k in inner if not any(inside(interior_point(k), poly) for poly in cutouts)]
    T = {}
    worst = 0.0
    adj = defaultdict(list)
    for (i, j), mv in g.edges.items():
        if mv == BOUNDARY:
            continue
        f1, f2 = face_of[(i, j)], face_of[(j, i)]
        if f1 in inner and f2 in inner:
            Rm = reflection(*g.line[(i, j)])
            adj[f1].append((f2, Rm))
            adj[f2].append((f1, Rm))
    start = max(inner, key=lambda k: area[k])
    T[start] = np.eye(3)
    dq = deque([start])
    while dq:
        f = dq.popleft()
        for f2, Rm in adj[f]:
            M = T[f] @ Rm
            if f2 in T:
                worst = max(worst, float(np.abs(T[f2] - M).max()))
            else:
                T[f2] = M
                dq.append(f2)
    unreached = [k for k in inner if k not in T]
    return faces, inner, T, worst, unreached


# ---------------------------------------------------------- physical checks
def physical(g, sheet, holes, real):
    """Panel widths, corner spacing and holes. Slivers cut off by the sheet edge
    are reported apart: they are harmless."""
    notes, warn = [], []
    w, h = sheet["w"], sheet["h"]
    cw, hd = sheet["creasewidth"], sheet["holediameter"]
    crease_edges = [(i, j) for (i, j), mv in g.edges.items() if mv != BOUNDARY]
    pts = np.array(g.pts)
    E0 = np.array([e[0] for e in crease_edges])
    E1 = np.array([e[1] for e in crease_edges])
    A, B = pts[E0], pts[E1]
    lens2 = ((B - A) ** 2).sum(-1)
    used = sorted({v for e in crease_edges for v in e})
    on_edge = g.on_boundary

    def narrowest(vertices):
        best = (math.inf, (0, 0))
        for start in range(0, len(vertices), 300):
            vs = np.array(vertices[start:start + 300])
            if not len(vs):
                break
            p = pts[vs][:, None, :]
            d = (B - A)[None]
            t = np.clip(((p - A[None]) * d).sum(-1) / lens2[None], 0, 1)
            dist = np.linalg.norm(A[None] + t[..., None] * d - p, axis=-1)
            dist[(vs[:, None] == E0[None]) | (vs[:, None] == E1[None])] = np.inf
            k = np.unravel_index(np.argmin(dist), dist.shape)
            if dist[k] < best[0]:
                best = (float(dist[k]), tuple(pts[vs[k[0]]]))
        return best

    inside = narrowest([v for v in used if not on_edge(v)])
    edge = narrowest([v for v in used if on_edge(v)])
    notes.append(f"narrowest panel {inside[0]:.2f} mm (near ({inside[1][0]:.1f}, {inside[1][1]:.1f}))"
                 f"; smallest sliver cut by the sheet edge {edge[0]:.2f} mm")
    if inside[0] < max(1.5, 3 * cw):
        warn.append(f"panel only {inside[0]:.2f} mm wide: grooves of {cw} mm nearly merge")
    if len(real) > 1:
        R = pts[real]
        dr = np.linalg.norm(R[:, None] - R[None], axis=-1)
        np.fill_diagonal(dr, np.inf)
        notes.append(f"closest crease vertices {dr.min():.2f} mm apart")
    if holes and hd > 0:
        H = np.array(holes)
        dv = np.linalg.norm(H[:, None, :] - pts[None, used, :], axis=-1).min(axis=1)
        miss = int((dv > 1e-3).sum())
        if miss:
            warn.append(f"{miss} holes are not on a crease vertex")
        if len(H) > 1:
            dh = np.linalg.norm(H[:, None] - H[None], axis=-1)
            np.fill_diagonal(dh, np.inf)
            notes.append(f"{len(H)} holes of {hd} mm, closest {dh.min():.2f} mm apart (centres)")
            if dh.min() < hd + 1.0:
                warn.append(f"holes {dh.min():.2f} mm apart (diameter {hd}): they merge or nearly")
    return notes, warn


# ------------------------------------------------------------------- drawing
def draw(g, sheet, holes, faces, inner, T, png, title, dpi=110):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(14, 7.4))
    for (i, j), mv in g.edges.items():
        (x1, y1), (x2, y2) = g.pts[i], g.pts[j]
        style = {1: dict(color="#d62728", lw=1.1), -1: dict(color="#1f5fbf", lw=1.1, ls=(0, (4, 2))),
                 0: dict(color="grey", lw=1), BOUNDARY: dict(color="black", lw=1.5)}[mv]
        a1.plot([x1, x2], [y1, y2], **style)
    for hx, hy in holes:
        a1.add_patch(Circle((hx, hy), sheet["holediameter"] / 2, fill=False, color="0.4", lw=0.6))
    a1.set_title("crease pattern, seen from the top: red = mountain, blue dashed = valley")
    a1.set_aspect("equal")
    for k in inner:
        M = T[k]
        poly = np.array([g.pts[v] for v in faces[k]])
        moved = (M[:2, :2] @ poly.T).T + M[:2, 2]
        up = np.linalg.det(M[:2, :2]) > 0
        a2.add_patch(Polygon(moved, closed=True, facecolor="#f2c14e" if up else "#5a9bd4",
                             alpha=0.18, edgecolor="0.2", lw=0.4))
    a2.autoscale_view()
    a2.set_aspect("equal")
    a2.set_title("folded flat (x-ray): yellow = top face up, blue = flipped")
    fig.suptitle(title)
    fig.tight_layout()
    fig.savefig(png, dpi=dpi)
    plt.close(fig)


# ---------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad")
    ap.add_argument("-D", dest="defines", action="append", default=[], help="var=value passed to openscad")
    ap.add_argument("--png", help="draw the crease pattern and folded state here")
    ap.add_argument("--dpi", type=int, default=110, help="resolution of the drawing")
    ap.add_argument("--solve", action="store_true",
                    help="also search for any valid mountain/valley assignment (and draw it if the file's fails)")
    args = ap.parse_args()

    sheet, creases, holes = run_openscad(args.scad, args.defines)
    print(f"{args.scad}: {sheet['w']:g} x {sheet['h']:g} mm, {len(creases)} creases, {len(holes)} holes")
    g = build_graph(sheet, creases)
    errors = [f"creases overlap with different mountain/valley at {g.pts[k[0]]}-{g.pts[k[1]]}"
              for k, _, _ in g.conflicts]
    verr, info = check_vertices(g, sheet)
    errors += verr
    faces, inner, T, worst, unreached = fold(g, sheet.get("cutouts", []))
    if unreached:
        errors.append(f"{len(unreached)} faces not reached by the fold")
    # chained reflections accumulate rounding error; a real mismatch is millimetres
    if worst > 1e-3:
        errors.append(f"fold map is inconsistent (mismatch {worst:.2e}): the sheet can't fold flat")
    threed = bool(sheet.get("fold"))
    if threed:
        # a 3D pattern (creases that stop part-way): folding flat isn't asked for
        flat = ("Kawasaki", "Maekawa", "mountain/valley assignment", "fold map")
        skipped = [e for e in errors if e.startswith(flat) or "not reached by the fold" in e]
        errors = [e for e in errors if e not in skipped]
        fr = [f[2] for f in sheet["fold"]]
        print(f"  3D pattern: {len(fr)} creases stop part-way ({min(fr):.2f} to {max(fr):.2f} of a full fold);"
              " it isn't meant to fold flat, so Kawasaki, Maekawa and the flat-folded state are not asked for"
              f" ({len(skipped)} vertices or faces that couldn't fold flat). tools/foldsim.py folds it into its shape.")
    degs = ", ".join(f"{n} of degree {d}" for d, n in sorted(info["degrees"].items()))
    print(f"  {info['vertices']} interior vertices ({degs}); smallest corner angle {info['min_sector']:.1f} deg")
    print(f"  {len(inner)} panels")
    if info["unassigned"]:
        print(f"  {info['unassigned']} vertices have unassigned creases: mountain/valley not checked there")
    pts = []
    for k in inner:
        M = T.get(k)
        if M is not None:
            poly = np.array([g.pts[v] for v in faces[k]])
            pts.append((M[:2, :2] @ poly.T).T + M[:2, 2])
    if pts and not threed:
        allp = np.vstack(pts)
        ext = allp.max(0) - allp.min(0)
        print(f"  folds flat to {ext[0]:.1f} x {ext[1]:.1f} mm")
    notes, warns = physical(g, sheet, holes, info["real"])
    for n in notes:
        print("  " + n)
    for wmsg in warns:
        print("  WARNING: " + wmsg)
    if args.solve and threed:
        print("  solver: not run (3D pattern)")
    elif args.solve:
        own = {e: mv for e, mv in g.edges.items() if mv != BOUNDARY}
        sol = solve_mv(g, sheet, prefer=own)
        if sol is None:
            print("  solver: NO mountain/valley assignment can fold every vertex flat")
        else:
            diff = sum(1 for e, mv in own.items() if mv != sol[e])
            print(f"  solver: a valid mountain/valley assignment exists ({diff} of {len(own)} creases differ from the file's)")
            if diff and any("mountain/valley" in e or "Maekawa" in e for e in errors):
                for e, mv in sol.items():
                    g.edges[e] = mv
                print("  (the drawing shows the solver's assignment)")
    if args.png:
        draw(g, sheet, holes, faces, inner, T, args.png, os.path.basename(args.scad), args.dpi)
        print(f"  drawing: {args.png}")
    if errors:
        print(f"  FAIL: {len(errors)} problems")
        for e in errors[:25]:
            print("    " + e)
        if len(errors) > 25:
            print(f"    ... and {len(errors) - 25} more")
        sys.exit(1)
    if threed:
        print("  PASS (3D pattern): every crease ends on the edge or on other creases, with no conflicting overlaps")
        return
    print("  PASS: every vertex satisfies Kawasaki and its mountain/valley assignment folds flat;"
          " the whole sheet has a consistent flat-folded state")


if __name__ == "__main__":
    main()
