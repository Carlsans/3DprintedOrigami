#!/usr/bin/env python3
"""preview.png of the snap pieces: models they build, with their joints drawn.

    python3 tools/make_snap_preview.py
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import holds  # noqa: E402
import jointtest as jt  # noqa: E402
import polyhedra as ph  # noqa: E402
import render3d  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def model(V, F, creases, two):
    """Tiles, with slits and the visible part of the tongues as lines (two None: under covers)."""
    X, tris, lines = [], [], []
    crease = {frozenset(c) for c in creases}
    side = {(f[i], f[(i + 1) % len(f)]) for f in F for i in range(len(f))}
    for f in F:
        P, n = V[f], ph.face_normal(V, f)
        b = len(X)
        X += [*P, P.mean(0)]
        m = len(f)
        for i in range(m):
            tris.append((b + i, b + (i + 1) % m, b + m))
            lines.append((b + i, b + (i + 1) % m, 1))
            u = holds.unit(P[(i + 1) % m] - P[i])
            if two is None or frozenset((f[i], f[(i + 1) % m])) in crease or (f[(i + 1) % m], f[i]) not in side:
                continue
            L, d = np.linalg.norm(P[(i + 1) % m] - P[i]), np.cross(n, u)
            c = P[i] + u * L * (0.75 if two else 0.5) + 0.25 * n
            k = jt.JOINT["neck"] / 2
            for Q in (jt.slit_outline(jt.JOINT), np.array([(-k, jt.JOINT["rim"]), (-k, 0), (k, 0), (k, jt.JOINT["rim"])])):
                s = len(X)
                X += [c + q[0] * u + q[1] * d for q in Q]
                lines += [(s + a, s + (a + 1), 1) for a in range(len(Q) - 1)]
    return np.array(X), ph.Mesh(tris, lines)


def sheet(path, items, cell=(430, 430)):
    out = Image.new("RGB", (cell[0] * len(items), cell[1] + 34), "white")
    font = ImageFont.load_default(20)
    d = ImageDraw.Draw(out)
    for k, (title, V, F, creases, two) in enumerate(items):
        X, mesh = model(V, F, creases, two)
        img = render3d.render(X, mesh, az=33, el=24, size=cell)
        out.paste(img if isinstance(img, Image.Image) else Image.fromarray(np.asarray(img).astype(np.uint8)).convert("RGB"), (k * cell[0], 0))
        d.text(((k + 0.5) * cell[0], cell[1] + 14), title, fill="black", font=font, anchor="mm")
    out.save(path)


def main():
    S = lambda name, e: ph.solid(name, e)
    tiles = [("cube: 6", "cube"), ("icosahedron: 20", "icosahedron"), ("cuboctahedron: 14", "cuboctahedron"), ("dodecahedron: 12", "dodecahedron")]
    sheet(os.path.join(ROOT, "modular/snap-tiles/preview.png"), [(t, *S(n, 50), (), True) for t, n in tiles])
    sheet(os.path.join(ROOT, "modular/clip-tiles/preview.png"),
          [(t, *S(n, 40), (), False) for t, n in (("cube: 6 + 12 clips", "cube"), ("octahedron: 8 + 12 clips", "octahedron"), ("dodecahedron: 12 + 30 clips", "dodecahedron"))])
    sheet(os.path.join(ROOT, "modular/covered-tiles/preview.png"),
          [(t + " + " + t.split()[1] + " covers", *S(n, 60), (), None) for t, n in tiles])
    stars = []
    for t, n in (("on a cube: 6", "cube"), ("on an octahedron: 8", "octahedron"), ("on a dodecahedron: 12", "dodecahedron")):
        W, tri, crease, _ = holds.pyramids(*S(n, 50), 60.0)
        stars.append((t, W, tri, crease, True))
    sheet(os.path.join(ROOT, "modular/snap-pyramids/preview.png"), stars)


if __name__ == "__main__":
    main()
