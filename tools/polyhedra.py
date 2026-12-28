#!/usr/bin/env python3
"""Polyhedra and the 3D models of assembled modular units, for the guides.

Every unit lies along one edge of a polyhedron. On each face, a point (the
face centre, or the tip of a pyramid raised on the face) is joined to the
face's corners; the unit on edge B-D shows the two triangles B-D-tip of the
faces on either side of it. Lines drawn: polyhedron edges and pyramid ridges
(kind 1), and the seam where the unit's two flaps meet (kind 2, from the tip
to the middle of the edge).

The models are triangle meshes in the form tools/render3d.render expects
(tris, draw_edges); the outside of the units is the side render3d draws light.
"""
import math

import numpy as np

BOUNDARY = 9
PHI = (1 + 5 ** 0.5) / 2


class Mesh:
    def __init__(self, tris, draw_edges):
        self.tris = np.array(tris, int)
        self.draw_edges = draw_edges


def _orient(V, F):
    """Faces counter-clockwise seen from outside (convex polyhedra round the origin)."""
    out = []
    for f in F:
        P = V[list(f)]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        out.append(list(f) if n @ P.mean(0) > 0 else list(f)[::-1])
    return out


def _hull_faces(V, size):
    """Faces of a convex polyhedron with all edges of length size: the planes
    through vertex triples that have every vertex on one side."""
    n = len(V)
    faces = {}
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                nrm = np.cross(V[j] - V[i], V[k] - V[i])
                if np.linalg.norm(nrm) < 1e-9:
                    continue
                nrm /= np.linalg.norm(nrm)
                d = V @ nrm - V[i] @ nrm
                if (d <= 1e-7).all() or (d >= -1e-7).all():
                    on = tuple(sorted(np.where(np.abs(d) < 1e-7)[0]))
                    faces[on] = nrm if (d <= 1e-7).all() else -nrm
    out = []
    for on, nrm in faces.items():
        P = V[list(on)]
        c = P.mean(0)
        u = P[0] - c
        u /= np.linalg.norm(u)
        w = np.cross(nrm, u)
        ang = [math.atan2((p - c) @ w, (p - c) @ u) for p in P]
        out.append([on[k] for k in np.argsort(ang)])
    return out


def solid(name, edge=1.0):
    """Vertices and faces (CCW from outside) of a regular solid, given edge length. raised-X: X with a
    pyramid of equal triangles on every face that isn't a triangle. big-X: X twice as large, every
    triangle cut into four; edge is the length of the small ones."""
    if name.startswith("raised-"):
        V, F = solid(name[7:], edge)
        V, G = list(V), []
        for f in F:
            if len(f) == 3:
                G.append(list(f))
                continue
            c = np.mean([V[i] for i in f], 0)
            r = np.linalg.norm(V[f[0]] - c)
            V.append(c + face_normal(np.array(V), f) * math.sqrt(edge ** 2 - r ** 2))
            G += [[f[i], f[(i + 1) % len(f)], len(V) - 1] for i in range(len(f))]
        return np.array(V), G
    if name.startswith("big-"):
        V, F = solid(name[4:], 2 * edge)
        V, G, half = list(V), [], {}
        for f in F:
            m = []
            for a, b in zip(f, f[1:] + f[:1]):
                k = (min(a, b), max(a, b))
                if k not in half:
                    V.append((V[a] + V[b]) / 2)
                    half[k] = len(V) - 1
                m.append(half[k])
            G += [[f[0], m[0], m[2]], [m[0], f[1], m[1]], [m[2], m[1], f[2]], m]
        return np.array(V), G
    if name == "tetrahedron":
        V = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]], float)
    elif name == "cube":
        V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float)
    elif name == "octahedron":
        V = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)
    elif name == "icosahedron":
        V = np.array([p for a in (-1, 1) for b in (-PHI, PHI)
                      for p in ([0, a, b], [a, b, 0], [b, 0, a])], float)
    elif name == "dodecahedron":
        V = [[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]
        for a in (-1, 1):
            for b in (-1, 1):
                V += [[0, a / PHI, b * PHI], [a / PHI, b * PHI, 0], [b * PHI, 0, a / PHI]]
        V = np.array(V, float)
    elif name == "cuboctahedron":
        V = np.array([q for a in (-1, 1) for b in (-1, 1)
                      for q in ([a, b, 0], [a, 0, b], [0, a, b])], float)
    elif name == "icosidodecahedron":
        V = []
        for a in (-1, 1):
            V += [[0, 0, a * PHI], [0, a * PHI, 0], [a * PHI, 0, 0]]
        for a in (-1, 1):
            for b in (-1, 1):
                for c in (-1, 1):
                    x, y, z = a * 0.5, b * PHI / 2, c * PHI ** 2 / 2
                    V += [[x, y, z], [z, x, y], [y, z, x]]
        V = np.array(V, float)
    elif name == "dihedron":            # one triangle, both sides: Toshie's jewel
        V = np.array([[1, 0, 0], [-0.5, 3 ** 0.5 / 2, 0], [-0.5, -3 ** 0.5 / 2, 0]])
        V *= edge / np.linalg.norm(V[0] - V[1])
        return V, [[0, 1, 2], [0, 2, 1]]
    else:
        raise ValueError(name)
    d = min(np.linalg.norm(V[i] - V[j]) for i in range(len(V)) for j in range(i + 1, len(V)))
    V = V * edge / d
    F = _hull_faces(V, edge)
    return V, _orient(V, F)


def face_normal(V, f):
    P = V[f]
    n = np.cross(P[1] - P[0], P[2] - P[0])
    if len(f) > 3:
        n = sum(np.cross(P[i] - P.mean(0), P[(i + 1) % len(f)] - P.mean(0)) for i in range(len(f)))
    return n / np.linalg.norm(n)


def tips(V, F, apexangle=None, height=None):
    """The point each face's triangles meet at: the face centre raised along
    the outward normal so that the triangles have the given apex angle (or
    the given height)."""
    T = []
    for f in F:
        c = V[f].mean(0)
        nrm = face_normal(V, f)
        if height is None:
            ang = apexangle[len(f)] if isinstance(apexangle, dict) else apexangle
            e = np.linalg.norm(V[f[0]] - V[f[1]])
            r_in = np.linalg.norm((V[f[0]] + V[f[1]]) / 2 - c)
            half = e / 2
            hh = half / math.tan(math.radians(ang) / 2)     # tip to edge, along the face triangle
            z2 = hh ** 2 - r_in ** 2
            if z2 < -1e-9:
                raise ValueError(f"apex angle {ang} too wide for this face")
            z = math.sqrt(max(z2, 0.0))
        else:
            z = height
        T.append(c + nrm * z)
    return np.array(T)


def assembly(V, F, T, seams=True, unit_edges=None):
    """Mesh of all units: per face, triangles (corner i, corner i+1, tip)."""
    X = [*V, *T]
    nV = len(V)
    tris, lines = [], []
    seen = set()
    for k, f in enumerate(F):
        t = nV + k
        flat = np.linalg.norm(T[k] - V[f].mean(0)) < 1e-9
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            tris.append((a, b, t))
            key = (min(a, b), max(a, b))
            if key not in seen:
                lines.append((a, b, 1))
                seen.add(key)
            lines.append((a, t, 1))          # ridge or radius: where units meet
            if seams:
                m = len(X)
                X.append((V[a] + V[b]) / 2)
                lines.append((t, m, 2))
    return np.array(X), Mesh(tris, lines)


def unit_on_edge(V, F, T, a, b):
    """The four triangles of the unit on edge a-b: the two face triangles
    (left: the face with a->b counter-clockwise) and the tabs, which lie on
    the next triangle of each face. Returns (X, mesh)."""
    def face_with(u, v):
        for k, f in enumerate(F):
            for i in range(len(f)):
                if f[i] == u and f[(i + 1) % len(f)] == v:
                    return k, i
        raise ValueError("edge not found")
    k1, i1 = face_with(a, b)
    k2, i2 = face_with(b, a)
    f1, f2 = F[k1], F[k2]
    t1, t2 = T[k1], T[k2]
    prev1 = V[f1[(i1 - 1) % len(f1)]]            # tab on face 1 lies on triangle (prev, a, tip)
    prev2 = V[f2[(i2 - 1) % len(f2)]]            # tab on face 2: (prev, b, tip)
    A_, B_ = V[a], V[b]
    X = np.array([A_, B_, t1, t2, prev1, prev2, (A_ + B_) / 2])
    # 0=a 1=b 2=tip1 3=tip2 4=tab tip 1 5=tab tip 2 6=edge middle
    tris = [(0, 1, 2), (1, 0, 3), (4, 0, 2), (5, 1, 3)]
    lines = [(0, 1, 1), (0, 2, 1), (1, 2, BOUNDARY), (1, 3, 1), (0, 3, BOUNDARY),
             (4, 0, BOUNDARY), (4, 2, BOUNDARY), (5, 1, BOUNDARY), (5, 3, BOUNDARY),
             (2, 6, 2), (3, 6, 2)]
    return X, Mesh(tris, lines)


def sonobe_cube(edge=1.0):
    """The 6-unit Sonobe cube: each face is one unit's square, its two tabs
    go round the cube edges into the neighbours' pockets; the flaps meet on
    a diagonal of each face. Faces +-z have their tab edges along x, +-x
    along y, +-y along z, so every cube edge is a tab edge of one face only."""
    s = edge / 2
    X, tris, lines = [], [], []
    tab_axis = {2: 0, 0: 1, 1: 2}
    for axis in range(3):
        for sign in (1, -1):
            u, w = [k for k in range(3) if k != axis]
            corners = []
            for cu, cw in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3)
                p[axis], p[u], p[w] = sign * s, cu * s, cw * s
                corners.append(p)
            nrm = np.zeros(3)
            nrm[axis] = sign
            if np.cross(corners[1] - corners[0], corners[2] - corners[0]) @ nrm < 0:
                corners = corners[::-1]
            # the square's corners in order; sides i -> i+1. Tab sides run along tab_axis.
            ta = tab_axis[axis]
            tab = [abs((corners[(i + 1) % 4] - corners[i])[ta]) > 1e-9 for i in range(4)]
            # the flaps' seam joins the corners where (counter-clockwise from
            # outside) a pocket side is followed by a tab side
            m = [i for i in range(4) if not tab[(i - 1) % 4] and tab[i]]
            base = len(X)
            X += corners
            i, j = m[0], (m[0] + 2) % 4
            tris += [(base + i, base + (i + 1) % 4, base + j), (base + j, base + (j + 1) % 4, base + i)]
            for q in range(4):
                lines.append((base + q, base + (q + 1) % 4, 1))
            lines.append((base + i, base + j, 2))
    return np.array(X), Mesh(tris, lines)


def sonobe_cube_unit(edge=1.0, tab_angle=90):
    """One Sonobe unit folded for the cube: the square and its tabs at 90 degrees."""
    s = edge
    # square in the xy plane, corners B=(0,0) M2=(s,0)... with tabs on sides B-M1 and D-M2
    B = np.array([0.0, 0, 0])
    M2 = np.array([s, 0, 0])
    D = np.array([s, s, 0])
    M1 = np.array([0, s, 0])
    ang = math.radians(tab_angle)
    # tab A on side B-M1 (x=0), folded down; its tip is D mirrored in that side
    A = np.array([-s * math.cos(ang), s, -s * math.sin(ang)])
    C = np.array([s + s * math.cos(ang), 0, -s * math.sin(ang)])
    X = np.array([B, M2, D, M1, A, C])
    tris = [(0, 1, 3), (1, 2, 3), (4, 0, 3), (5, 2, 1)]
    lines = [(0, 3, 1), (1, 2, 1), (0, 1, BOUNDARY), (2, 3, BOUNDARY), (1, 3, 2),
             (4, 0, BOUNDARY), (4, 3, BOUNDARY), (5, 2, BOUNDARY), (5, 1, BOUNDARY)]
    return X, Mesh(tris, lines)


def edges_of(F):
    out = set()
    for f in F:
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            out.add((min(a, b), max(a, b)))
    return sorted(out)


def size_across(X):
    c = X.mean(0)
    return 2 * float(np.linalg.norm(X - c, axis=1).max())


def units(V, F, T, edges, inset=0.004):
    """Several units (each on one polyhedron edge), with their tabs: a
    partial assembly. Tabs lie a hair inside the faces they slide under, so
    the face that covers them is drawn on top."""
    X, tris, lines = [], [], []
    c = V.mean(0)
    scale = np.linalg.norm(V[edges[0][0]] - V[edges[0][1]])
    for a, b in edges:
        Xu, mu = unit_on_edge(V, F, T, a, b)
        Xu = Xu.copy()
        base = len(X)
        # tab tips (4, 5) and duplicated tab corners, pulled towards the centre
        extra = {}
        for t in (2, 3):                       # tab triangles 2: (4, 0, 2), 3: (5, 1, 3)
            for v in mu.tris[t]:
                if v not in (4, 5):
                    extra[(t, v)] = len(Xu) + len(extra)
        Xd = [Xu[v] for (_, v) in extra]
        Xall = np.vstack([Xu] + ([np.array(Xd)] if Xd else []))
        for v in [4, 5] + list(range(len(Xu), len(Xall))):
            d = Xall[v] - c
            Xall[v] = Xall[v] - d / (np.linalg.norm(d) + 1e-12) * inset * scale
        for t, tri in enumerate(mu.tris):
            if t in (2, 3):
                tri = [extra.get((t, v), v) for v in tri]
            tris.append(tuple(base + v for v in tri))
        for u, v, k in mu.draw_edges:
            if 4 in (u, v) or 5 in (u, v):
                t = 2 if 4 in (u, v) else 3
                u, v = extra.get((t, u), u), extra.get((t, v), v)
            lines.append((base + u, base + v, k))
        X.extend(Xall)
    return np.array(X), Mesh(tris, lines)


def face_edges(F, k):
    f = F[k]
    return [(f[i], f[(i + 1) % len(f)]) for i in range(len(f))]


def rotation_to(u, v):
    """Rotation matrix turning unit vector u onto unit vector v."""
    u = np.asarray(u, float) / np.linalg.norm(u)
    v = np.asarray(v, float) / np.linalg.norm(v)
    c = float(u @ v)
    w = np.cross(u, v)
    s = np.linalg.norm(w)
    if s < 1e-12:
        if c > 0:
            return np.eye(3)
        a = np.array([1.0, 0, 0]) if abs(u[0]) < 0.9 else np.array([0, 1.0, 0])
        w = np.cross(u, a)
        w /= np.linalg.norm(w)
        return 2 * np.outer(w, w) - np.eye(3)
    k = w / s
    K = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + s * K + (1 - c) * K @ K


def posed(V, F, pose):
    """The solid turned to stand on a face ("face") or on a vertex ("vertex")."""
    if pose is None:
        return V
    c = V.mean(0)
    if pose == "face":
        R = rotation_to(face_normal(V, F[0]), [0, 0, -1.0])
    elif pose == "vertex":
        R = rotation_to(V[0] - c, [0, 0, 1.0])
    else:
        raise ValueError(pose)
    return (V - c) @ R.T + c
