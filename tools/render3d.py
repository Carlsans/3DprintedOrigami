#!/usr/bin/env python3
"""A small software renderer for folded sheets, in shades of grey for print.

Triangles are drawn with a depth buffer (so overlapping layers hide each
other properly, unlike matplotlib's 3D plots), lit from two lights on both
sides of the sheet. The printed (grooved) face is light, the back face is a
darker grey, so the two sides can be told apart in black and white. Crease
lines and paper edges are drawn on top with a depth test, and outlines are
added wherever the depth jumps (silhouettes and overlapping layers).
Rendered at 3x the size and averaged down, for smooth lines.

Only numpy and Pillow are needed.
"""
import math

import numpy as np

BOUNDARY = 9


def _compiled():
    """The compiled rasteriser (tools/foldcore.cpp), or None (pure numpy then)."""
    try:
        import compiled
    except ImportError:
        return None
    return compiled.lib(required=False)


def camera(az, el):
    az, el = math.radians(az), math.radians(el)
    back = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    fwd = -back
    up = np.array([0.0, 0.0, 1.0])
    right = np.cross(fwd, up)
    if np.linalg.norm(right) < 1e-9:
        right = np.array([1.0, 0.0, 0.0])
    right /= np.linalg.norm(right)
    upv = np.cross(right, fwd)
    return fwd, right, upv


def project(X, az, el, size, ss, persp=3.5, margin=0.04, fit=None):
    """Screen coordinates (pixels at ss-times size) and 1/depth of every point.
    fit: points that must fit in the frame (default X), so several renders can
    share one scale."""
    fwd, right, upv = camera(az, el)
    F = X if fit is None else fit
    c = (F.min(0) + F.max(0)) / 2
    radius = np.linalg.norm(F - c, axis=1).max() + 1e-9
    eye = c - fwd * radius * persp

    def cam(P):
        D = P - eye
        z = D @ fwd
        return D @ right / z, D @ upv / z, z

    fx, fy, _ = cam(F)
    W, H = size[0] * ss, size[1] * ss
    span = max((fx.max() - fx.min()) / (W * (1 - 2 * margin)), (fy.max() - fy.min()) / (H * (1 - 2 * margin)))
    cx, cy = (fx.max() + fx.min()) / 2, (fy.max() + fy.min()) / 2
    x, y, z = cam(X)
    sx = (x - cx) / span + W / 2
    sy = H / 2 - (y - cy) / span
    return np.column_stack([sx, sy]), 1.0 / z, eye


def render(X, mesh, az=35, el=30, size=(800, 600), ss=3, persp=3.5, fit=None,
           crease_grey=0.3, crease_px=1.0, edge_px=1.6, front=1.0, back=0.62, edges=None,
           line_tol=0.004, ghost=None, colors=None):
    """X: vertex positions (n x 3) of mesh (tools/fold3d.Mesh). Returns a
    grey image (uint8 array, white background). ghost: per triangle, True to
    draw it faded (and lines between ghost-only vertices lighter): the parts
    already in place, in a step-by-step assembly. colors: per triangle RGB
    (0..1), lit the same way; the image is then RGB (h x w x 3)."""
    tris = mesh.tris
    edges = mesh.draw_edges if edges is None else edges
    S, w, eye = project(X, az, el, size, ss, persp, fit=fit)
    W, H = size[0] * ss, size[1] * ss
    wbuf = np.zeros((H, W))                  # 1/depth, 0 = background
    img = np.ones((H, W))
    ink = np.ones((H, W))                    # lines and outlines, drawn over the shading
    tid = np.full((H, W), -1)                # the triangle seen at each pixel

    # shading per triangle
    T = X[tris]
    nrm = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-30
    toward = eye - T.mean(1)
    facing = (nrm * toward).sum(1) > 0       # True: we see the printed face
    n_vis = np.where(facing[:, None], nrm, -nrm)
    fwd, right, upv = camera(az, el)
    key = -0.55 * fwd + 0.6 * upv - 0.55 * right
    key /= np.linalg.norm(key)
    fill = -0.8 * fwd - 0.3 * upv + 0.5 * right
    fill /= np.linalg.norm(fill)
    lam = 0.28 + 0.62 * np.clip(n_vis @ key, 0, 1) + 0.18 * np.clip(n_vis @ fill, 0, 1)
    shade = np.clip(np.where(facing, front, back) * lam, 0, 1)
    ghost_v = np.zeros(len(X), bool)
    if ghost is not None:
        ghost = np.asarray(ghost, bool)
        shade = np.where(ghost, 1 - (1 - shade) * 0.3, shade)
        ghost_v[np.unique(tris[ghost])] = True
        ghost_v[np.unique(tris[~ghost])] = False

    # rasterise, nearest first so most pixels are written once
    order = np.argsort(-w[tris].mean(1))
    fast = _compiled()
    if fast is not None:
        tid32 = np.full((H, W), -1, np.int32)
        fast.fc_raster(W, H, np.ascontiguousarray(S, float), np.ascontiguousarray(w, float), len(tris),
                       np.ascontiguousarray(tris, np.int32), np.ascontiguousarray(order, np.int32),
                       np.ascontiguousarray(shade, float), wbuf, img, tid32)
        tid = tid32
        order = ()
    for t in order:
        a, b, c = tris[t]
        p0, p1, p2 = S[a], S[b], S[c]
        x0 = max(int(math.floor(min(p0[0], p1[0], p2[0]))), 0)
        x1 = min(int(math.ceil(max(p0[0], p1[0], p2[0]))), W - 1)
        y0 = max(int(math.floor(min(p0[1], p1[1], p2[1]))), 0)
        y1 = min(int(math.ceil(max(p0[1], p1[1], p2[1]))), H - 1)
        if x1 < x0 or y1 < y0:
            continue
        area = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
        if abs(area) < 1e-12:
            continue
        PX, PY = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        e0 = (p2[0] - p1[0]) * (PY - p1[1]) - (p2[1] - p1[1]) * (PX - p1[0])
        e1 = (p0[0] - p2[0]) * (PY - p2[1]) - (p0[1] - p2[1]) * (PX - p2[0])
        e2 = (p1[0] - p0[0]) * (PY - p0[1]) - (p1[1] - p0[1]) * (PX - p0[0])
        b0, b1, b2 = e0 / area, e1 / area, e2 / area
        tol = -1e-9
        inside = (b0 >= tol) & (b1 >= tol) & (b2 >= tol)
        if not inside.any():
            continue
        wz = b0 * w[a] + b1 * w[b] + b2 * w[c]
        sub_w = wbuf[y0:y1 + 1, x0:x1 + 1]
        upd = inside & (wz > sub_w)
        sub_w[upd] = wz[upd]
        img[y0:y1 + 1, x0:x1 + 1][upd] = shade[t]
        tid[y0:y1 + 1, x0:x1 + 1][upd] = t


    # outlines where the depth jumps: 1/depth is linear across a flat panel,
    # so its second difference is ~0 inside panels (and small at a crease)
    # but large where one layer passes in front of another
    occ = wbuf > 0
    wr = wbuf[occ].max() - wbuf[occ].min() + 1e-12 if occ.any() else 1
    out = np.zeros_like(occ)
    for axis in (0, 1):
        a = np.swapaxes(wbuf, 0, axis)
        o = np.swapaxes(occ, 0, axis)
        mark = np.swapaxes(out, 0, axis)
        # background next to paper: silhouette
        sil = o[1:] != o[:-1]
        mark[1:] |= sil
        mark[:-1] |= sil
        d2 = np.abs(a[2:] - 2 * a[1:-1] + a[:-2])
        jump = o[2:] & o[1:-1] & o[:-2] & (d2 > 0.01 * wr)
        mark[1:-1] |= jump
    ink[out] = np.minimum(ink[out], 0.05)

    # crease lines and paper edges, depth-tested
    def stamp(xs, ys, value, rad):
        r = int(math.ceil(rad))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= rad * rad + 0.25:
                    xx, yy = xs + dx, ys + dy
                    ok = (xx >= 0) & (xx < W) & (yy >= 0) & (yy < H)
                    ink[yy[ok], xx[ok]] = np.minimum(ink[yy[ok], xx[ok]], value)

    # faint lines (kind 2: seams where flaps meet), creases, then paper edges
    for group in ("faint", "crease", "edge"):
        kind_is_edge = group == "edge"
        sel = [(u, v) for u, v, k in edges
               if (k == BOUNDARY) == kind_is_edge and (k == 2) == (group == "faint")]
        if not sel:
            continue
        U = np.array([e[0] for e in sel])
        V = np.array([e[1] for e in sel])
        lengths = np.linalg.norm(S[V] - S[U], axis=1)
        steps = np.maximum(2, (lengths * 1.5).astype(int))
        idx = np.repeat(np.arange(len(sel)), steps)
        tt = np.concatenate([np.linspace(0.0, 1.0, s) for s in steps])
        P = S[U][idx] * (1 - tt)[:, None] + S[V][idx] * tt[:, None]
        wl = w[U][idx] * (1 - tt) + w[V][idx] * tt
        xs, ys = P[:, 0].astype(int), P[:, 1].astype(int)
        ok = (xs >= 0) & (xs < W) & (ys >= 0) & (ys < H)
        xs, ys, wl = xs[ok], ys[ok], wl[ok]
        # visible if not behind the surface drawn there (small tolerance, the
        # line lies on that surface); look at neighbours too, for lines on a silhouette
        best = wbuf[ys, xs].copy()
        vis = wl >= best * (1 - line_tol)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            xx = np.clip(xs + dx, 0, W - 1)
            yy = np.clip(ys + dy, 0, H - 1)
            vis |= wl >= wbuf[yy, xx] * (1 - line_tol)
        rad = (edge_px if kind_is_edge else crease_px * (0.8 if group == "faint" else 1.0)) * ss / 2
        value = 0.0 if kind_is_edge else (crease_grey if group == "crease" else min(1.0, crease_grey + 0.3))
        faded = (ghost_v[U] & ghost_v[V])[idx][ok]
        stamp(xs[vis & ~faded], ys[vis & ~faded], value, rad)
        stamp(xs[vis & faded], ys[vis & faded], max(value, 0.62), rad * 0.8)

    # downsample
    if colors is not None:
        lit = np.clip(np.where(facing, 1.0, 0.82) * (0.25 + 0.85 * lam), 0, 1.15)
        table = np.vstack([np.clip(np.asarray(colors, float) * lit[:, None], 0, 1), [1, 1, 1]]).astype(np.float32)
        rgb = table[tid]                      # tid -1 (background): the last row, white
        rgb = np.minimum(rgb, ink.astype(np.float32)[:, :, None])
        rgb = rgb.reshape(size[1], ss, size[0], ss, 3).mean((1, 3))
        return (np.clip(rgb, 0, 1) * 255).astype(np.uint8)
    img = np.minimum(img, ink)
    img = img.reshape(size[1], ss, size[0], ss).mean((1, 3))
    return (np.clip(img, 0, 1) * 255).astype(np.uint8)


def screen(P, X, az=35, el=30, size=(800, 600), persp=3.5):
    """Pixel positions (x right, y down) of points P in the image render(X, ...) makes."""
    return project(np.asarray(P, float), az, el, size, 1, persp, fit=X)[0]


def save(img, path):
    from PIL import Image
    Image.fromarray(img, mode="L" if img.ndim == 2 else "RGB").save(path)
