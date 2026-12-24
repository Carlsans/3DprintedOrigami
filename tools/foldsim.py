#!/usr/bin/env python3
"""Fold a printed crease pattern from flat, film it, and map the stress in
the sheet: does it really fold, and where does it hurt?

    python3 tools/foldsim.py patterns/square-twist-tessellation/squaretwisttessellation.scad --video fold.mp4
    python3 tools/foldsim.py patterns/miura-ori/miuraori.scad -D zigzagangle=35 --png stress.png
    python3 tools/foldsim.py --all              # every pattern: <name>-fold.mp4 and <name>-stress.png
    python3 tools/foldsim.py --all --only waterbomb --no-video

The printed sheet as an elastic body (sizes from the .scad file, PETG):
  * panels: plates sheetthickness thick. They resist stretching at the
    plastic's real stiffness, so a fold that needs the sheet to stretch shows
    up as tension, and bending (thickness cubed);
  * creases: hinges along the crease lines;
  * layers touch but never pass through each other (contact).
Each panel is triangulated and subdivided --refine times. Membrane:
constant-strain triangles (St Venant-Kirchhoff, plane stress). Bending: a
hinge on every edge inside a panel (discrete shells).

How it folds: the fold progress (the mean over the creases of how far each
is folded towards flat-folded, weighted by length) goes from 0 to --max
(0.97: creases at 175 degrees) in --steps steps. At each step the sheet takes
the shape of least elastic energy with that progress, starting from the step
before, like a slow fold by hand. The creases fold at their own rates, nudged
gently (a fifth of a flexure's stiffness) towards folding together. A
rigid-foldable pattern (Miura-ori) folds with its panels flat; a pattern that
can't fold without bending its panels (twists) shows where and by how much.
If the progress can't be reached (the sheet runs into itself, or the creases
lock), the fold stops there: it jams. A second fold without contact tells
the two cases apart: the creases may allow the fold, but not in one motion.
In a 3D pattern (the Resch triangles) the creases carry the part of a full
fold they stop at (CP_FOLD lines): the progress then counts towards those
angles instead of flat.

What it reports, per step and as a verdict:
  * stretch (membrane strain) and panel bending (surface strain = curvature x
    half the thickness) of every triangle; the hot spots are where they peak,
    mapped on the flat sheet;
  * creases folding the wrong way, and where it jams.
Strains are compared with PETG's elastic limit (about 2.5 %). Above it a
panel takes a permanent bend, or the sheet must stretch, which it won't.
Strains below 1 % come from the gentle nudge, not from the pattern.
These are estimates: hinges are ideal lines (a real crease is a 0.5 mm strip,
which gives a little), a bend that concentrates in one place reads higher on
a finer mesh, and the motion found is one way to fold, not every way (by
hand, twists are collapsed one at a time). The colours say where to look, the
numbers how worried to be.

The solver is compiled (tools/foldcore.cpp: Newton's method with a sparse
Cholesky factorisation): g++ and SuiteSparse are needed, ffmpeg for videos.
"""
import argparse
import math
import os
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")    # small systems; several patterns run at once
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fold3d  # noqa: E402
import verify_creases as vc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOUNDARY = vc.BOUNDARY
PETG = dict(name="PETG", E=2000.0, nu=0.38, yield_strain=0.025)      # MPa, -, -


# ---------------------------------------------------------------------- mesh
def subdivide(V2, tris, kind):
    """Each triangle into four (edge midpoints). kind: frozenset edge -> crease
    mv or BOUNDARY; the halves of an edge inherit it."""
    V2 = [tuple(p) for p in V2]
    mid = {}

    def m(a, b):
        key = frozenset((a, b))
        if key not in mid:
            mid[key] = len(V2)
            V2.append(tuple((np.array(V2[a]) + np.array(V2[b])) / 2))
        return mid[key]
    out, new_kind = [], {}
    for a, b, c in tris:
        ab, bc, ca = m(a, b), m(b, c), m(c, a)
        out += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        for u, v, w in ((a, b, ab), (b, c, bc), (c, a, ca)):
            k = kind.get(frozenset((u, v)))
            if k is not None:
                new_kind[frozenset((u, w))] = k
                new_kind[frozenset((w, v))] = k
    return np.array(V2), np.array(out), new_kind


class Sheet:
    """The printed sheet as triangles, hinges and material constants.

    V2, X0     flat positions (2D), and the start shape (3D: flat, or the
               rolled-up tube)
    tris       triangles, CCW seen from the printed face
    flat_V2, flat_tris   the flat sheet before a tube's edges are joined (maps)
    hinges     hj, hk (edge), hi, hl (opposite corners), crease mv (0 = inside
               a panel), length, stiffness
    """

    def __init__(self, coarse, sheet, refine=1, material=PETG, rest=0.5, guide=0.2, tube=None, contact=True):
        V2, tris = coarse.flat2d.copy(), coarse.tris.copy()
        kind = {frozenset((u, v)): k for u, v, k in coarse.draw_edges}
        for _ in range(refine):
            V2, tris, kind = subdivide(V2, tris, kind)
        self.flat_V2, self.flat_tris = V2, tris
        self.flat_edges = [(tuple(e)[0], tuple(e)[1], k) for e, k in kind.items()]
        corners = V2[tris]                            # rest shape of every triangle (T, 3, 2)
        X0 = np.column_stack([V2, np.zeros(len(V2))])
        if tube is not None:                          # join the right edge to the left one
            w = sheet["w"]
            left = {round(p[1], 4): k for k, p in enumerate(V2) if abs(p[0]) < 1e-4}
            alias = {k: left[round(p[1], 4)] for k, p in enumerate(V2) if abs(p[0] - w) < 1e-4}
            keep = [k for k in range(len(V2)) if k not in alias]
            pos = {k: i for i, k in enumerate(keep)}
            ren = np.array([pos[alias.get(k, k)] for k in range(len(V2))])
            X0 = tube(V2)[keep]
            tris = ren[tris]
            kind = {frozenset(ren[list(e)]): k for e, k in kind.items()}
            V2 = V2[keep]
        self.V2, self.tris, self.n, self.X0 = V2, tris, len(V2), X0
        self.material = material
        E, nu = 1.0, material["nu"]                  # energies in units of E (MPa) x mm^3
        self.tp = sheet.get("sheetthickness", 0.4)
        self.th = sheet.get("creasethickness", 0.2)
        self.w = sheet.get("creasewidth", 0.5)
        self.mu = E / (2 * (1 + nu))
        self.lam = E * nu / (1 - nu ** 2)            # plane stress
        D = E * self.tp ** 3 / (12 * (1 - nu ** 2))  # panel bending stiffness
        kc = E * self.th ** 3 / (12 * self.w)        # crease flexure, per unit length
        Dm = np.stack([corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]], axis=2)
        det = Dm[:, 0, 0] * Dm[:, 1, 1] - Dm[:, 0, 1] * Dm[:, 1, 0]
        self.area = 0.5 * np.abs(det)
        self.Bm = np.linalg.inv(Dm)
        # edges -> triangles
        half = {}
        for t, (a, b, c) in enumerate(tris):
            for u, v, w_ in ((a, b, c), (b, c, a), (c, a, b)):
                half.setdefault(frozenset((u, v)), []).append((t, u, v, w_))
        hj, hk, hi, hl, hmv, hlen, hk_, ht1, ht2 = [], [], [], [], [], [], [], [], []
        self.draw_edges = []
        for e, lst in half.items():
            u, v = tuple(e)
            k = kind.get(e, 0)
            if len(lst) == 1 or k == BOUNDARY:
                self.draw_edges.append((u, v, BOUNDARY))
            elif k:
                self.draw_edges.append((u, v, k))
            if len(lst) != 2:
                continue
            (t1, u1, v1, w1), (t2, _, _, w2) = lst
            loc = list(tris[t1])
            L = float(np.linalg.norm(corners[t1, loc.index(u1)] - corners[t1, loc.index(v1)]))
            hj.append(u1); hk.append(v1); hi.append(w1); hl.append(w2)
            hmv.append(0 if k == BOUNDARY else k)
            hlen.append(L)
            ht1.append(t1); ht2.append(t2)
            if k in (1, -1):
                hk_.append(kc * L)
            else:
                hk_.append(D * L * L / (self.area[t1] + self.area[t2]))      # exact for a sheet rolled along the edge
        self.hj, self.hk, self.hi, self.hl = (np.array(a) for a in (hj, hk, hi, hl))
        self.hmv, self.hlen, self.kh = np.array(hmv), np.array(hlen), np.array(hk_)
        self.ht1, self.ht2 = np.array(ht1), np.array(ht2)
        self.crease = self.hmv != 0
        # fully folded angle of each crease (fold3d's sign: + valley seen from the printed face)
        self.full = np.where(self.crease, -self.hmv * math.pi, 0.0)
        if sheet.get("fold"):                        # 3D pattern: creases that stop part-way
            mid = 0.5 * (V2[self.hj] + V2[self.hk])
            self.full *= np.where(self.crease, fold3d.fold_fractions(mid, sheet["fold"]), 1.0)
        self.rest = rest * self.full                 # pre-creased hinges (for the crease energy)
        self.guide = guide                           # crease springs while folding, x the flexure
        self.Lc = self.hlen[self.crease].sum()
        self.weight = np.where(self.crease, self.hlen / (self.Lc * np.where(self.crease, self.full, 1.0)), 0.0)
        # the folding proofs (tools/foldproof.py) bend their paper-like sheet three times as hard;
        # any bending stiffness would do there
        self.kp = np.where(self.crease, self.kh, 3 * self.kh)
        # curvature of a triangle from the angles of its hinges: the sum of angle x this
        # over its three edges (exact for a sheet rolled round any axis)
        d = V2[self.hk] - V2[self.hj]
        nn = np.column_stack([-d[:, 1], d[:, 0]]) / np.linalg.norm(d, axis=1)[:, None]
        self.curv = np.where(self.crease, 0.0, self.hlen / 2)[:, None, None] * np.einsum("hi,hj->hij", nn, nn)
        whole = np.zeros(len(tris))                  # panel hinges per triangle
        for t in (self.ht1, self.ht2):
            np.add.at(whole, t, ~self.crease)
        self.rim = whole < 3                         # triangles at an edge or a crease: they take their neighbours' curvature
        self.scale = float(np.median(self.hlen))
        self.Escale = kc * self.Lc * math.pi ** 2       # the creases' energy, folded (a scale)
        self.K = 100.0 * self.Escale                    # progress penalty (augmented Lagrangian)
        self.kwrong = 2000.0 * kc                       # a crease folding the wrong way or past flat, per length
        self.phi_ref = np.zeros(len(self.hlen))         # angles followed continuously past 180 degrees
        self.kh_fold = np.where(self.crease, guide * self.kh, self.kh)
        self.inv_full = np.where(self.crease, 1.0 / np.where(self.crease, self.full, 1.0), 0.0)
        self.kout = np.where(self.crease, self.kwrong * self.hlen, 0.0)
        self.acc = np.concatenate([tris[:, 1], tris[:, 2], tris[:, 0], self.hj, self.hk, self.hi, self.hl])
        # contact: layers keep d0 apart and never pass through each other
        # (points closer than excl on the start shape may touch: across a crease)
        self.d0 = 0.25 * self.tp if contact else 0.0
        self.kcon = 10.0 * self.tp * self.scale
        self.excl = 1.5 * self.scale

    # -------------------------------------------------------------- physics
    def strain(self, X):
        """Green strain tensor of each triangle (T, 2, 2) and the deformation gradient."""
        t = self.tris
        x0 = X[t[:, 0]]
        Ds = np.stack([X[t[:, 1]] - x0, X[t[:, 2]] - x0], axis=2)     # (T, 3, 2)
        F = Ds @ self.Bm
        C = np.einsum("tki,tkj->tij", F, F)
        return 0.5 * (C - np.eye(2)), F

    def energy(self, x, p=None, lam=0.0, parts=False):
        """Elastic energy (membrane + panel bending) plus, while folding to
        progress p: weak crease springs towards the even fold p x full (they
        only pick one shape among equally good ones), a penalty on creases
        folding the wrong way, and the progress constraint (multiplier lam)."""
        X = x.reshape(-1, 3)
        t, B = self.tris, self.Bm
        x0 = X[t[:, 0]]
        a, b = X[t[:, 1]] - x0, X[t[:, 2]] - x0
        F0 = a * B[:, 0, 0, None] + b * B[:, 1, 0, None]          # deformation gradient, by column
        F1 = a * B[:, 0, 1, None] + b * B[:, 1, 1, None]
        E00 = 0.5 * ((F0 * F0).sum(1) - 1)
        E11 = 0.5 * ((F1 * F1).sum(1) - 1)
        E01 = 0.5 * (F0 * F1).sum(1)
        tr = E00 + E11
        At = self.area * self.tp
        Wm = At * (self.mu * (E00 ** 2 + E11 ** 2 + 2 * E01 ** 2) + 0.5 * self.lam * tr ** 2)
        S00, S11, S01 = 2 * self.mu * E00 + self.lam * tr, 2 * self.mu * E11 + self.lam * tr, 2 * self.mu * E01
        P0 = (F0 * S00[:, None] + F1 * S01[:, None]) * At[:, None]
        P1 = (F0 * S01[:, None] + F1 * S11[:, None]) * At[:, None]
        H0 = P0 * B[:, 0, 0, None] + P1 * B[:, 0, 1, None]
        H1 = P0 * B[:, 1, 0, None] + P1 * B[:, 1, 1, None]
        phi, gj, gk, gi, gl = fold3d.dihedral_and_grad(X, self.hj, self.hk, self.hi, self.hl)
        phi = self.unwrap(phi)
        cr = self.crease
        kh = self.kh_fold
        d = phi - (p or 0.0) * self.full
        Wh = 0.5 * kh * d ** 2
        w = kh * d
        Etot = Wm.sum() + Wh.sum()
        # wrong way (the other sign than the crease's full fold), and past fully
        # folded (the layers would pass through each other at the crease)
        q = phi * self.inv_full
        out = np.where(cr, np.minimum(q, 0.0) + np.maximum(q - 1.0, 0.0), 0.0)
        Etot += 0.5 * (self.kout * out ** 2).sum()
        w = w + self.kout * out * self.inv_full
        if p is not None:
            c = (self.weight * phi).sum() - p
            Etot += lam * c + 0.5 * self.K * c * c
            w = w + (lam + self.K * c) * self.weight
        if parts:
            hinge = 0.5 * self.kh[cr] * (phi[cr] - self.rest[cr]) ** 2
            return dict(membrane=float(Wm.sum()), bending=float(Wh[~cr].sum()), creases=float(hinge.sum()))
        w = w[:, None]
        vals = np.concatenate([H0, H1, -H0 - H1, w * gj, w * gk, w * gi, w * gl])
        G = np.column_stack([np.bincount(self.acc, weights=vals[:, c], minlength=self.n) for c in range(3)])
        return Etot, G.ravel()

    def unwrap(self, phi):
        """Angles continued from phi_ref, so a fold can pass 180 degrees without jumping."""
        return self.phi_ref + (phi - self.phi_ref + math.pi) % (2 * math.pi) - math.pi

    def angles(self, X):
        return self.unwrap(fold3d.dihedral_and_grad(X, self.hj, self.hk, self.hi, self.hl)[0])

    def progress(self, X):
        return float((self.weight * self.angles(X)).sum())

    def curvature(self, phi):
        """Curvature tensor (T, 2, 2) of every triangle, bent by the angles phi."""
        K = np.zeros((len(self.tris), 2, 2))
        for t in (self.ht1, self.ht2):
            np.add.at(K, t, phi[:, None, None] * self.curv / self.area[t][:, None, None])
        more, n = np.zeros_like(K), np.zeros(len(K))
        for a, b in ((self.ht1, self.ht2), (self.ht2, self.ht1)):
            ok = ~self.crease & self.rim[a] & ~self.rim[b]
            np.add.at(more, a[ok], K[b[ok]]); np.add.at(n, a[ok], 1)
        K[n > 0] = more[n > 0] / n[n > 0][:, None, None]
        return K

    @staticmethod
    def largest(S):
        """Largest principal value of symmetric 2 x 2 tensors, without its sign."""
        m = (S[:, 0, 0] + S[:, 1, 1]) / 2
        return np.abs(m) + np.sqrt(((S[:, 0, 0] - S[:, 1, 1]) / 2) ** 2 + S[:, 0, 1] ** 2)

    def fields(self, X):
        """Per triangle: membrane principal strains (e1 >= e2), panel bending
        strain at the surface, and their sum (the worst surface strain)."""
        Eg, _ = self.strain(X)
        a, b, c = Eg[:, 0, 0], Eg[:, 1, 1], Eg[:, 0, 1]
        mean, rad = (a + b) / 2, np.sqrt(((a - b) / 2) ** 2 + c ** 2)
        e1, e2 = mean + rad, mean - rad
        phi = self.angles(X)
        K = self.curvature(phi) * self.tp / 2                # bending strain at the surface
        bend = self.largest(K)
        surf = np.maximum(self.largest(Eg + K), self.largest(Eg - K))
        return dict(e1=e1, e2=e2, bend=bend, surface=surf, phi=phi)


# ------------------------------------------------------------------ folding
def kabsch(X, Y):
    """X moved rigidly onto Y (least squares)."""
    cx, cy = X.mean(0), Y.mean(0)
    U, _, Vt = np.linalg.svd((X - cx).T @ (Y - cy))
    d = np.sign(np.linalg.det(U @ Vt))
    R = U @ np.diag([1, 1, d]) @ Vt
    return (X - cx) @ R + cy


# ------------------------------------------------------------ compiled core
def core():
    """tools/foldcore.cpp, compiled on first use (tools/compiled.py)."""
    import compiled
    return compiled.lib()


def core_model(sh):
    """The sheet's arrays in the order the compiled core takes them."""
    i32 = lambda a: np.ascontiguousarray(a, np.int32)
    f64 = lambda a: np.ascontiguousarray(a, np.float64)
    return [sh.n, len(sh.tris), len(sh.hlen), i32(sh.tris), f64(sh.Bm), f64(sh.area), sh.tp, sh.mu, sh.lam,
            i32(np.stack([sh.hj, sh.hk, sh.hi, sh.hl], 1)), f64(sh.kh_fold), f64(sh.full), f64(sh.weight),
            f64(sh.kout), f64(sh.inv_full), np.ascontiguousarray(sh.crease, np.uint8), sh.K, sh.Escale, sh.scale]


def fold_path(sh, pmax=0.97, steps=40, seed=1, log=None, tol=1e-4):
    """Raise the fold progress from the start shape's to pmax (compiled:
    tools/foldcore.cpp). Returns the states, dict(p, X, P (reached progress),
    force, iters, phi, energy parts); fewer than steps + 1 if it jammed (the
    last state then has jammed=True). The states are turned to follow each
    other (no spinning). log: a print function, or "core" for the solver's own."""
    lib = core()
    n = sh.n
    out_X = np.zeros((steps + 1, n, 3))
    out_lam, out_P = np.zeros(steps + 1), np.zeros(steps + 1)
    out_it = np.zeros(steps + 1, np.int32)
    sh.phi_ref = np.zeros(len(sh.hlen))
    p0 = sh.progress(sh.X0)
    done = lib.fc_fold_path(*core_model(sh), sh.d0, sh.kcon, sh.excl, np.ascontiguousarray(sh.X0, np.float64), p0,
                            pmax, steps, tol, seed, 1 if log == "core" else 0, out_X, out_lam, out_P, out_it)
    states = []
    sh.phi_ref = np.zeros(len(sh.hlen))
    for k in range(done + 1):
        X = out_X[k] if k == 0 else kabsch(out_X[k], states[-1]["X"])
        sh.phi_ref = sh.angles(X)
        st = dict(p=p0 + (pmax - p0) * k / steps, X=X, P=float(out_P[k]), force=-float(out_lam[k]),
                  iters=int(out_it[k]), phi=sh.phi_ref.copy(), **sh.energy(X.ravel(), parts=True))
        states.append(st)
        if log and log != "core" and k:
            f = sh.fields(X)
            log(f"  progress {st['p']:5.1%} (reached {st['P']:5.1%}): stretch {100 * np.abs(f['e1']).max():5.2f} %,"
                f" panel bending {100 * f['bend'].max():5.2f} %, energy {st['membrane'] + st['bending']:.3g}"
                f" ({st['iters']} Newton steps)")
    states[-1]["jammed"] = done < steps
    if log and done < steps:
        log(f"  jammed: progress {p0 + (pmax - p0) * (done + 1) / steps:.1%} can't be reached")
    return states


# ------------------------------------------------------------------ analysis
def analyse(sh, states, every=4, free=None):
    """Per state: the peak strains; per triangle: the most each one gets over
    the fold; and what can go wrong (wrong-way creases, layers crossing, not
    reaching the folded state). free: the summary of a fold without contact
    (see run), for the verdict when it jams. Returns a dict, with the verdict."""
    lim = sh.material["yield_strain"]
    T, cr = len(sh.tris), sh.crease
    out = dict(p=[], P=[], bend=[], stretch=[], surface=[], energy=[], wrong=[], cross={},
               max_bend=np.zeros(T), max_stretch=np.zeros(T), max_surface=np.zeros(T))
    for k, s in enumerate(states):
        sh.phi_ref = s["phi"]
        f = sh.fields(s["X"])
        s["fields"] = f
        q = s["phi"][cr] * sh.inv_full[cr]
        out["p"].append(s["p"]); out["P"].append(s["P"])
        out["bend"].append(f["bend"].max())
        out["stretch"].append(np.abs(np.concatenate([f["e1"], f["e2"]])).max())
        out["surface"].append(f["surface"].max())
        out["energy"].append((s["membrane"] + s["bending"]) * sh.material["E"])      # MPa mm^3 = mJ
        out["wrong"].append(float(sh.hlen[cr][q < -0.1].sum() / sh.Lc))
        np.maximum(out["max_bend"], f["bend"], out=out["max_bend"])
        np.maximum(out["max_stretch"], np.maximum(f["e1"], -f["e2"]), out=out["max_stretch"])
        np.maximum(out["max_surface"], f["surface"], out=out["max_surface"])
        # layers passing through each other (not near flat, where they lie on each other)
        if k and (k % every == 0 or k == len(states) - 1) and s["P"] < 0.85:
            hits = fold3d.tri_intersections(s["X"], sh.tris)
            if hits is not None:
                out["cross"][k] = len(hits)
    for key in ("p", "P", "bend", "stretch", "surface", "energy", "wrong"):
        out[key] = np.array(out[key])
    last = states[-1]
    q = last["phi"][cr] * sh.inv_full[cr]
    out["reached"] = float(sh.hlen[cr][q > 0.75].sum() / sh.Lc)
    out["jammed"] = bool(last.get("jammed")) or out["reached"] < 0.9
    out["worst"] = int(np.argmax(out["surface"]))
    peak_b, peak_s = out["bend"].max(), out["stretch"].max()
    peak = out["surface"].max()
    crossing = max(out["cross"].values(), default=0)
    pct = lambda v: f"{100 * v:.1f} %" if v < 0.1 else f"{100 * v:.0f} %" if v < 0.5 else "over 50 %"
    # how much of the sheet goes past the limit at some moment: the peak alone
    # can be one sliver of a panel at the cut edge
    over = out["over"] = float(sh.area[out["max_surface"] > lim].sum() / sh.area.sum())
    part = f"{100 * over:.2f} %" if over < 0.001 else f"{100 * over:.1f} %"
    notes = []
    if not out["jammed"]:
        if peak < 0.01:
            code, text = "rigid", "folds in one smooth motion with the panels flat"
        elif peak < lim:
            code, text = "flex", f"folds in one smooth motion, the panels flexing within the elastic limit (peak {pct(peak)})"
        elif peak_s > max(peak_b, lim):
            code, text = "stretch", (f"folds only if the sheet stretches {pct(peak_s)} (PETG yields at {pct(lim)}):"
                                     " expect a hard snap, or it won't close")
        else:
            code, text = "bend", (f"folds only by bending the panels past the elastic limit (peak {pct(peak)}, PETG"
                                  f" yields at {pct(lim)}) on {part} of the sheet: expect kinks where the map is dark")
    else:
        code = "jam"
        text = f"jams at {last['p']:.0%} of the fold"
        if free is not None and free["P"] > last["P"] + 0.05:
            text += ": the sheet runs into itself"
        else:
            text += ": the creases lock up"
        if peak > lim:
            text += f", with the panels already bent {pct(peak)} at the worst spot, and {part} of the sheet past PETG's {pct(lim)}"
        elif peak > 0.01:
            text += f", the panels flexing {pct(peak)}"
    if free is not None and out["jammed"]:
        if free["jammed"]:
            notes.append("even passing through itself it can't fold all the way")
        elif free["peak"] < 0.01:
            notes.append("the creases themselves allow a fold with flat panels (passing through itself): fold it in"
                         " stages, a row or a twist at a time, pressing each flat")
        else:
            notes.append(f"passing through itself it would fold all the way, the panels bending {pct(free['peak'])}")
    if out["wrong"].max() > 0.01:
        notes.append(f"{out['wrong'].max():.0%} of the crease length folds the wrong way at some point")
    if crossing:
        notes.append(f"layers pass through each other ({crossing} triangle pairs)")
    out.update(code=code, verdict=text, notes=notes, peak=peak, peak_bend=peak_b, peak_stretch=peak_s)
    return out


# ------------------------------------------------------------------- pictures
STRAIN_MAX = 2.0          # colour scale: 0 .. this x the elastic limit


def stress_colors(values, limit):
    """Surface strain -> colour: the sheet's grey when unstrained, yellow,
    orange, red at the elastic limit, dark red to black at twice the limit."""
    from matplotlib import colormaps
    v = np.clip(np.asarray(values) / (STRAIN_MAX * limit), 0, 1)
    rgb = colormaps["inferno_r"](0.06 + 0.9 * v)[..., :3]
    pale = np.array([0.90, 0.91, 0.93])
    a = np.clip(v / 0.06, 0, 1)[..., None]
    return pale * (1 - a) + rgb * a


def colorbar(fig, rect, limit, label):
    from matplotlib import colormaps
    ax = fig.add_axes(rect)
    v = np.linspace(0, 1, 256)
    ax.imshow(stress_colors(v * STRAIN_MAX * limit, limit)[None], aspect="auto",
              extent=(0, 100 * STRAIN_MAX * limit, 0, 1))
    ax.set_yticks([])
    ticks = [0, 1, 100 * limit, 100 * STRAIN_MAX * limit]
    ax.set_xticks(ticks)
    ax.set_xticklabels([f"{t:g} %" for t in ticks[:-1]] + [f"{ticks[-1]:g} %+"], fontsize=8)
    ax.axvline(100 * limit, color="k", lw=1.2)
    ax.set_title(label, fontsize=8.5, loc="left", pad=3)
    for sp in ax.spines.values():
        sp.set_linewidth(0.5)
    return ax


class _View:
    def __init__(self, tris, edges):
        self.tris, self.draw_edges = tris, edges


def render_3d(sh, X, values, az, el, size, fit=None, ss=2):
    """Seen from the front, the smooth face printed on the glass: the model has
    the front on the grooved face, so the real sheet is its mirror image."""
    import render3d
    return render3d.render(X, _View(sh.tris, sh.draw_edges), az=az, el=el, size=size, ss=ss, fit=fit,
                           colors=stress_colors(values, sh.material["yield_strain"]), crease_px=0.7,
                           edge_px=1.1)[:, ::-1]


def flat_map(ax, sh, values):
    """The flat sheet, every triangle in the colour of its strain, creases on top.
    Returns the polygon collection (to recolour)."""
    from matplotlib.collections import LineCollection, PolyCollection
    P = sh.flat_V2[sh.flat_tris]
    pc = PolyCollection(P, facecolors=stress_colors(values, sh.material["yield_strain"]), edgecolors="none",
                        antialiased=False)
    ax.add_collection(pc)
    segs = {1: [], -1: [], BOUNDARY: []}
    for u, v, k in sh.flat_edges:
        if k in segs:
            segs[k].append((sh.flat_V2[u], sh.flat_V2[v]))
    lines = [LineCollection(segs[1], colors="#2b2b2b", linewidths=0.6),
             LineCollection(segs[-1], colors="#2b2b2b", linewidths=0.6, linestyles=(0, (3, 2))),
             LineCollection(segs[BOUNDARY], colors="k", linewidths=0.9)]
    for lc in lines:
        ax.add_collection(lc)
    pc.lines = lines
    ax.set_xlim(sh.flat_V2[:, 0].max(), sh.flat_V2[:, 0].min())      # as render_3d()
    ax.set_ylim(sh.flat_V2[:, 1].min(), sh.flat_V2[:, 1].max())
    ax.set_aspect("equal")
    ax.axis("off")
    return pc


def curves(ax, an, limit, cursor=None):
    x = 100 * an["p"]
    ax.plot(x, 100 * an["bend"], color="#c0392b", lw=1.6, label="panel bending")
    ax.plot(x, 100 * an["stretch"], color="#2471a3", lw=1.6, label="stretch / squeeze")
    ax.axhline(100 * limit, color="k", lw=0.8, ls="--")
    top = max(2 * 100 * limit, 1.1 * 100 * max(an["bend"].max(), an["stretch"].max()))
    ax.text(x[0] + 1, 100 * limit + 0.012 * top, "PETG elastic limit", fontsize=7.5, va="bottom")
    ax.set_ylim(0, top)
    ax.set_xlim(x[0], 100 * an.get("pmax", an["p"][-1]))
    if an["jammed"]:
        ax.axvline(x[-1], color="#c0392b", lw=1, ls=":")
        ax.text(x[-1], 0.97 * top, " jams", color="#c0392b", fontsize=8, va="top")
    ax.set_xlabel("fold progress (%)", fontsize=8.5)
    ax.set_ylabel("peak strain (%)", fontsize=8.5)
    ax.tick_params(labelsize=8)
    ax.legend(fontsize=7.5, loc="upper left", frameon=False)
    ax.grid(alpha=0.25, lw=0.5)
    if cursor is not None:
        return ax.axvline(cursor, color="#555", lw=1)


def camera_track(states, frames):
    """Smooth centre and radius of the view for every frame (no zoom jitter)."""
    k = np.arange(len(states))
    cen = np.array([0.5 * (s["X"].min(0) + s["X"].max(0)) for s in states])
    rad = np.array([np.linalg.norm(s["X"] - c, axis=1).max() for s, c in zip(states, cen)])
    # the radius never drops faster than over a few states, and is smoothed
    rad = np.array([rad[max(0, i - 3):i + 4].max() for i in k])
    pos = np.linspace(0, len(states) - 1, frames)
    c = np.column_stack([np.interp(pos, k, cen[:, j]) for j in range(3)])
    r = np.interp(pos, k, rad)
    ker = np.exp(-0.5 * (np.arange(-12, 13) / 5.0) ** 2)
    ker /= ker.sum()
    pad = lambda a: np.concatenate([np.repeat(a[:1], 12, 0), a, np.repeat(a[-1:], 12, 0)])
    r = np.convolve(pad(r), ker, mode="valid")
    c = np.column_stack([np.convolve(pad(c[:, j]), ker, mode="valid") for j in range(3)])
    return c, r


SPHERE = np.array([(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)],
                  float)
SPHERE /= np.linalg.norm(SPHERE, axis=1, keepdims=True)


def header(sh, title):
    m = sh.material
    return (f"{title}: folding a printed {m['name']} sheet ({sh.tp:g} mm panels, creases {sh.th:g} mm thick,"
            f" {sh.w:g} mm wide)")


FRONT = "seen from the front: the smooth face printed on the glass"


def film(sh, states, an, path, title, fps=30, seconds=9.0, size=(1280, 720), az=-60.0, orbit=50.0, el=32.0):
    """The fold as a video (H.264): the sheet in 3D coloured by strain, the
    same colours on the flat sheet (the hot spots), and the peak strains."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lim = sh.material["yield_strain"]
    W, H = size
    fig = plt.figure(figsize=(W / 100, H / 100), dpi=100)
    fig.text(0.015, 0.965, header(sh, title), fontsize=11, weight="bold", va="top")
    fig.text(0.015, 0.935, FRONT, fontsize=8.5, va="top")
    ax3 = fig.add_axes([0.0, 0.11, 0.6, 0.8])
    ax3.axis("off")
    rw, rh = int(0.6 * W), int(0.8 * H)
    im = ax3.imshow(np.full((rh, rw, 3), 255, np.uint8), interpolation="bilinear", animated=True)
    label = fig.text(0.02, 0.885, "", fontsize=10, va="top", family="DejaVu Sans Mono", animated=True)
    colorbar(fig, [0.06, 0.06, 0.46, 0.022], lim, "surface strain of the panels (bending + stretch); black line:"
                                                 " PETG starts to yield")
    axf = fig.add_axes([0.625, 0.42, 0.36, 0.47])
    pc = flat_map(axf, sh, np.zeros(len(sh.tris)))
    axf.set_title("where: the flat sheet, same colours", fontsize=9, loc="left")
    axc = fig.add_axes([0.665, 0.19, 0.315, 0.19])
    cur = curves(axc, an, lim, cursor=100 * an["p"][0])
    for art in (pc, *pc.lines, cur):
        art.set_animated(True)
    import textwrap
    fig.text(0.625, 0.085, textwrap.fill("verdict: " + an["verdict"], 78), fontsize=8, va="top")
    hold0, hold1 = int(0.6 * fps), int(1.8 * fps)
    n = int(seconds * fps)
    cen, rad = camera_track(states, n)
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(fps), "-i", "-", "-c:v", "libx264", "-threads", "2", "-preset", "slow", "-crf", "26", "-pix_fmt", "yuv420p",
           "-movflags", "+faststart", path]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    last = len(states) - 1
    frame = None
    for f in range(n):
        u = f / (n - 1) * last
        k = min(int(u), last - 1)
        a = u - k
        partial = bool(np.any(np.abs(np.abs(sh.full[sh.crease]) - math.pi) > 1e-9))
        X = (1 - a) * states[k]["X"] + a * states[k + 1]["X"]
        sh.phi_ref = states[k]["phi"]
        fl = sh.fields(X)
        fit = cen[f] + rad[f] * SPHERE
        img = render_3d(sh, X, fl["surface"], az + orbit * f / (n - 1), el, (rw, rh), fit=fit)
        im.set_data(img)
        pc.set_facecolors(stress_colors(fl["surface"], lim))
        p = (1 - a) * states[k]["p"] + a * states[k + 1]["p"]
        cur.set_xdata([100 * p, 100 * p])
        where = (f"(creases at {180 * p:3.0f}\N{DEGREE SIGN} of 180)" if not partial
                 else "(of each crease's final angle)")
        label.set_text(f"fold {100 * p:4.0f} %   {where}\n"
                       f"panel bending {100 * fl['bend'].max():5.1f} %   stretch "
                       f"{100 * max(fl['e1'].max(), -fl['e2'].min()):4.1f} %"
                       + ("\n\nJAMS HERE: it can't fold further" if f == n - 1 and an["jammed"] else ""))
        if f == 0:                        # the static parts once, then only what changes
            fig.canvas.draw()
            background = fig.canvas.copy_from_bbox(fig.bbox)
        else:
            fig.canvas.restore_region(background)
            for art in (im, pc, *pc.lines, cur, label):
                art.axes.draw_artist(art) if art.axes else fig.draw_artist(art)
        frame = np.asarray(fig.canvas.buffer_rgba())[:, :, :3].tobytes()
        for _ in range(hold0 if f == 0 else hold1 if f == n - 1 else 1):
            proc.stdin.write(frame)
    proc.stdin.close()
    if proc.wait():
        raise SystemExit("ffmpeg failed")
    plt.close(fig)


def summary(sh, states, an, path, title):
    """One picture: where it hurts (most strain over the whole fold, mapped on
    the flat sheet: bending, and stretch/tension), the hardest moment in 3D,
    the end of the fold, the curves, and the verdict."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lim = sh.material["yield_strain"]
    fig = plt.figure(figsize=(14, 9), dpi=110)
    fig.text(0.015, 0.975, header(sh, title), fontsize=13, weight="bold", va="top")
    fig.text(0.015, 0.94, "verdict: " + an["verdict"] + "".join("\n  \N{BULLET} " + t for t in an["notes"]),
             fontsize=10.5, va="top")
    w = an["worst"]
    s = states[w]
    end = "where it jams" if an["jammed"] else "the end of the fold"
    shots = [(w, f"the hardest moment: fold {100 * s['p']:.0f} %"),
             (len(states) - 1, f"{end}: fold {100 * states[-1]['p']:.0f} %")]
    for i, (k, cap) in enumerate(shots):
        ax = fig.add_axes([0.0 + 0.3 * i, 0.4, 0.3, 0.44])
        X = states[k]["X"]
        img = render_3d(sh, X, states[k]["fields"]["surface"], -60, 32, (620, 560), ss=3)
        ax.imshow(img)
        ax.axis("off")
        ax.set_title(cap, fontsize=10)
    fig.text(0.3, 0.375, FRONT, fontsize=9.5, ha="center")
    for i, (key, cap) in enumerate((("max_bend", "most panel bending"), ("max_stretch", "most stretch (tension)"))):
        ax = fig.add_axes([0.62 + 0.19 * i, 0.46, 0.18, 0.36])
        flat_map(ax, sh, an[key])
        ax.set_title(cap, fontsize=9.5)
    colorbar(fig, [0.63, 0.41, 0.34, 0.018], lim, "strain at the surface; black line: PETG starts to yield"
                                                  f" ({100 * lim:g} % \N{ALMOST EQUAL TO} {sh.material['E'] * lim:.0f} MPa)")
    ax = fig.add_axes([0.06, 0.07, 0.4, 0.26])
    curves(ax, an, lim)
    ax.set_title("peak strain while folding", fontsize=10, loc="left")
    ax2 = fig.add_axes([0.56, 0.07, 0.4, 0.26])
    ax2.plot(100 * an["p"], an["energy"], color="#7d3c98", lw=1.6)
    ax2.set_xlim(100 * an["p"][0], 100 * an.get("pmax", an["p"][-1]))
    ax2.set_ylim(bottom=0)
    ax2.set_xlabel("fold progress (%)", fontsize=8.5)
    ax2.set_ylabel("energy in the panels (mJ)", fontsize=8.5)
    ax2.tick_params(labelsize=8)
    ax2.grid(alpha=0.25, lw=0.5)
    ax2.set_title("elastic energy stored in the panels (the creases' own work not counted)", fontsize=10,
                  loc="left")
    fig.savefig(path)
    plt.close(fig)


# ---------------------------------------------------------------------- main
def patterns():
    """(folder, scad) of every crease pattern."""
    import glob
    out = []
    for folder in sorted(os.listdir(os.path.join(ROOT, "patterns"))):
        scads = glob.glob(os.path.join(ROOT, "patterns", folder, "*.scad"))
        if scads:
            out.append((folder, scads[0]))
    return out


def prepare(scad, defines=(), refine=1):
    import guide_info
    folder = os.path.basename(os.path.dirname(os.path.abspath(scad)))
    info = guide_info.GUIDES.get(folder, {})
    d = fold3d.load(scad, list(defines))
    tube = None
    if info.get("tube") == "kresling":
        P = d["sheet"]["params"]

        def tube(V2):
            return fold3d.kresling_tube(_Flat(V2), P["sides"], P["panel"], P["shift"], P["rowheight"])
    sh = Sheet(d["mesh"], d["sheet"], refine=refine, tube=tube)
    title = info.get("title", os.path.basename(scad)[:-5])
    return sh, title


class _Flat:
    def __init__(self, V2):
        self.flat2d, self.n = V2, len(V2)


def run(scad, defines=(), refine=1, steps=40, pmax=0.97, video=None, png=None, quiet=False):
    import time
    t0 = time.time()
    sh, title = prepare(scad, defines, refine)
    log = None if quiet else print
    if log:
        log(f"{title}: {sh.n} points, {len(sh.tris)} triangles, {int(sh.crease.sum())} crease hinges")
    # without contact first (could it fold if the layers passed through each other?), then for real
    d0, sh.d0 = sh.d0, 0.0
    loose = fold_path(sh, pmax=pmax, steps=steps)
    sh.d0 = d0
    fa = analyse(sh, loose, every=len(loose))
    free = dict(P=loose[-1]["P"], p=loose[-1]["p"], jammed=fa["jammed"], peak=fa["peak"])
    states = fold_path(sh, pmax=pmax, steps=steps, log=log)
    an = analyse(sh, states, free=free)
    an["pmax"] = pmax
    t1 = time.time()
    if png:
        summary(sh, states, an, png, title)
    if video:
        film(sh, states, an, video, title)
    msg = (f"{title}: {an['verdict']}" + "".join("; " + t for t in an["notes"]) +
           f"  [fold {t1 - t0:.0f} s, pictures {time.time() - t1:.0f} s]")
    print(msg, flush=True)
    return dict(title=title, code=an["code"], verdict=an["verdict"], notes=an["notes"], peak_bend=an["peak_bend"],
                peak_stretch=an["peak_stretch"], over=an["over"], progress=float(states[-1]["p"]), reached=an["reached"])


def _run_one(job):
    folder, scad, kw = job
    name = os.path.basename(scad)[:-5]
    base = os.path.join(os.path.dirname(scad), name)
    try:
        return folder, run(scad, video=base + "-fold.mp4" if kw["video"] else None, png=base + "-stress.png",
                           quiet=True, refine=kw["refine"], steps=kw["steps"], pmax=kw["pmax"])
    except Exception as e:          # one pattern failing should not stop the others
        import traceback
        traceback.print_exc()
        return folder, dict(title=folder, code="error", verdict=f"error: {e}", notes=[], peak_bend=0,
                            peak_stretch=0, over=0, progress=0, reached=0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scad", nargs="?")
    ap.add_argument("-D", dest="defines", action="append", default=[], help="OpenSCAD variable, e.g. -D angle=60")
    ap.add_argument("--video", help="write the fold as an .mp4 here")
    ap.add_argument("--png", help="write the stress summary picture here")
    ap.add_argument("--all", action="store_true",
                    help="every pattern: patterns/<folder>/<name>-fold.mp4 and <name>-stress.png")
    ap.add_argument("--no-video", action="store_true", help="with --all: only the pictures")
    ap.add_argument("--only", action="append", help="with --all: only these folders")
    ap.add_argument("--steps", type=int, default=40, help="fold steps (40)")
    ap.add_argument("--refine", type=int, default=1, help="subdivisions of every triangle (1)")
    ap.add_argument("--max", dest="pmax", type=float, default=0.97, help="fold progress to reach (0.97)")
    ap.add_argument("--jobs", type=int, default=4, help="patterns folded at once, with --all (4: each needs ~1-2 GB)")
    args = ap.parse_args()
    if args.all:
        from multiprocessing import Pool
        kw = dict(video=not args.no_video, refine=args.refine, steps=args.steps, pmax=args.pmax)
        jobs = [(f, s, kw) for f, s in patterns() if not args.only or f in args.only]
        with Pool(min(args.jobs, len(jobs))) as pool:
            res = dict(pool.imap_unordered(_run_one, jobs))
        print("\n%-30s %-9s %8s %8s %10s  %s" % ("pattern", "verdict", "bending", "stretch", "past limit", ""))
        for f, _, _ in jobs:
            r = res[f]
            print("%-30s %-9s %7.1f%% %7.1f%% %9.2f%%  %s" % (r["title"], r["code"], 100 * r["peak_bend"], 100 * r["peak_stretch"],
                                                              100 * r["over"], "; ".join(r["notes"])))
        return
    if not args.scad:
        ap.error("give a .scad file, or --all")
    run(args.scad, args.defines, args.refine, args.steps, args.pmax, args.video, args.png)


if __name__ == "__main__":
    main()
