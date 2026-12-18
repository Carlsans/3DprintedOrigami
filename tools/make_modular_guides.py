#!/usr/bin/env python3
"""Make the folding guide of every modular unit: one US-letter sheet, both
sides, black and white, saved as modular/<folder>/<file>-guide.pdf, plus
modular/<folder>/preview.png for the README and one STL per variant.

    python3 tools/make_modular_guides.py            # all modules
    python3 tools/make_modular_guides.py sonobe     # only folders containing "sonobe"
    python3 tools/make_modular_guides.py --no-stl   # skip the STLs

Front: the unit's crease pattern, what was checked, and the folding sequence
as step diagrams (simulated layer by layer by tools/foldseq.py, which also
proves the sequence makes exactly the printed creases). Back: the unit
folded, a partial assembly, every shape it builds (exact 3D models from
tools/polyhedra.py, drawn by tools/render3d.py), and how to assemble.

Texts, sequences and shapes are in tools/modular_info.py.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Polygon  # noqa: E402

import foldseq  # noqa: E402
import layers  # noqa: E402
import polyhedra as ph  # noqa: E402
import render3d  # noqa: E402
import verify_creases as vc  # noqa: E402
from make_guides import DPI, H_IN, MM, W_IN, axes_in, show, text_block  # noqa: E402
from modular_info import MODULES  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ------------------------------------------------------------------ analysis
def analyse_variant(scad, defines, M):
    sheet, creases, holes = vc.run_openscad(scad, defines)
    g = vc.build_graph(sheet, creases)
    faces, inner, T, worst, unreached = vc.fold(g, sheet.get("cutouts", []))
    verr, vinfo = vc.check_vertices(g, sheet)
    sol = vc.solve_mv(g, sheet, prefer={e: mv for e, mv in g.edges.items() if mv != vc.BOUNDARY})
    res = layers.solve_layers(g, faces, inner, T, budget=20000)
    seq = M["sequence"](sheet["params"])
    diffs = foldseq.same_pattern(seq.creases(), creases)
    ok = not verr and worst < 1e-3 and not unreached and sol is not None and res.get("ok") and not diffs
    if not ok:
        raise SystemExit(f"{scad} {defines}: check failed: {verr[:3]} worst={worst} solver={sol is not None} "
                         f"layers={res.get('message')} sequence={diffs[:4]}")
    unit = seq.steps[-1]                 # the finished unit, before the assembly folds
    polys = [foldseq.ccw(P) for P, _, _ in unit.facets]
    thick = max(sum(foldseq.inside_convex(X.mean(0), P) for P in polys)
                for X, _, _, _ in foldseq.cells(unit.facets, unit.above))
    outline = sheet.get("outline") or [(0, 0), (sheet["w"], 0), (sheet["w"], sheet["h"]), (0, sheet["h"])]
    return dict(sheet=sheet, creases=creases, holes=holes, outline=outline, panels=len(inner),
                vertices=vinfo["vertices"], layers=res, seq=seq, params=sheet["params"], thick=thick)


def analyse(folder, M):
    scad = os.path.join(ROOT, "modular", folder, M["scad"])
    out = {}
    for name, defines in M["variants"]:
        out[name] = analyse_variant(scad, defines, M)
        r = out[name]
        print(f"  {M['scad']} {name or 'default'}: {len(r['creases'])} creases, {r['panels']} panels, "
              f"{r['layers']['depth']} layers; sequence of {len(r['seq'].steps)} steps matches", flush=True)
    return scad, out


def stl_name(M, variant):
    base = M["scad"][:-5]
    return f"{base}-{variant}.stl" if variant else f"{base}.stl"


def make_stls(folder, M, scad):
    for name, defines in M["variants"]:
        out = os.path.join(ROOT, "modular", folder, stl_name(M, name))
        cmd = ["openscad", "-o", out]
        for d in defines:
            cmd += ["-D", d]
        cmd.append(scad)
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode != 0:
            raise SystemExit(r.stderr)
        print(f"  -> {os.path.relpath(out, ROOT)}", flush=True)


# ------------------------------------------------------------------ 3D models
def shape_model(shape, edge):
    """(X, mesh) of a finished shape; edge = the polyhedron edge in mm."""
    spec = shape[3]
    if spec["solid"] == "sonobe-cube":
        return ph.sonobe_cube(edge)
    V, F = ph.solid(spec["solid"], edge)
    V = ph.posed(V, F, spec.get("pose"))
    T = ph.tips(V, F, apexangle=spec["apex"])
    return ph.assembly(V, F, T)


def shape_flat(shape):
    spec = shape[3]
    if spec["solid"] == "sonobe-cube":
        return True
    apex = spec["apex"] if isinstance(spec["apex"], dict) else \
        {{"cube": 4, "dodecahedron": 5}.get(spec["solid"], 3): spec["apex"]}
    return all(abs(a - 360 / n) < 1e-6 for n, a in apex.items())


def outside_view(V, pts, daz=28, del_=18):
    """Camera angles looking at the points pts from outside the solid."""
    d = np.mean(pts, 0) - V.mean(0)
    d /= np.linalg.norm(d)
    az = float(np.degrees(np.arctan2(d[1], d[0])))
    el = float(np.degrees(np.arcsin(np.clip(d[2], -1, 1))))
    return az + daz, max(-60.0, min(70.0, el + del_))


def shape_edge(folder, M, shape, analysed):
    """The polyhedron edge (mm) a shape has with the unit as printed."""
    if folder == "sonobe":
        side = analysed[""]["params"]["side"]
        return side * 2 ** 0.5 / 4 if shape[3]["solid"] == "sonobe-cube" else side / 2
    return analysed[shape[2]]["params"]["edge"]


def render_shape(X, mesh, size, az=-55, el=24):
    return render3d.render(X, mesh, az=az, el=el, size=size, crease_px=0.9, edge_px=1.3)


# ------------------------------------------------------------------- drawing
def draw_cp(ax, r, x0=0.0):
    out = np.array(r["outline"]) + [x0, 0]
    ax.add_patch(Polygon(out, closed=True, fill=False, edgecolor="black", lw=1.2, joinstyle="round"))
    for (p, q, mv) in r["creases"]:
        p, q = np.array(p) + [x0, 0], np.array(q) + [x0, 0]
        if mv == 1:
            ax.plot([p[0], q[0]], [p[1], q[1]], color="black", lw=0.8, solid_capstyle="butt")
        else:
            ax.plot([p[0], q[0]], [p[1], q[1]], color="black", lw=0.8, ls=(0, (3.2, 1.8)))
    d = r["sheet"]["holediameter"]
    if d > 0:
        for hx, hy in r["holes"]:
            ax.add_patch(Circle((hx + x0, hy), d / 2, fill=False, color="0.35", lw=0.35))


def legend(fig, x, y, holes, width=4.0):
    lax = axes_in(fig, x, y - 0.12, width, 0.22)
    lax.set_xlim(0, width)
    lax.set_ylim(0, 1)
    lax.axis("off")
    xx = 0
    for label, st in (("mountain", dict(color="black", lw=1.0)),
                      ("valley", dict(color="black", lw=1.0, ls=(0, (3.2, 1.8))))):
        lax.add_line(Line2D([xx, xx + 0.45], [0.5, 0.5], **st))
        lax.text(xx + 0.55, 0.5, label, fontsize=8.5, va="center")
        xx += 1.2
    if holes:
        lax.plot([xx + 0.1], [0.5], "o", mfc="none", mec="0.35", ms=5, mew=0.7)
        lax.text(xx + 0.25, 0.5, "hole", fontsize=8.5, va="center")


def page_front(pdf, folder, M, scad, A):
    fig = plt.figure(figsize=(W_IN, H_IN))
    fig.text(0.6 / W_IN, 10.68 / H_IN, M["title"], fontsize=22, weight="bold", va="top")
    fig.text(0.6 / W_IN, 10.22 / H_IN, M["tagline"], fontsize=11.5, style="italic", va="top")
    fig.text((W_IN - 0.6) / W_IN, 10.62 / H_IN, "3D printed modular origami\nfolding guide", fontsize=8,
             ha="right", va="top", color="0.3")
    y = text_block(fig, 0.6, 9.9, 7.3, [M["about"]], size=9.0)
    names = [n for n, _ in M["variants"]]
    top = y - 0.1
    if len(names) == 1:
        # one crease pattern at 1:1 on the left, the texts on the right
        r = A[names[0]]
        w, h = r["sheet"]["w"], r["sheet"]["h"]
        scale = min(1.0, 3.3 / (w * MM), 3.3 / (h * MM))
        cw, ch = w * MM * scale, h * MM * scale
        ax = axes_in(fig, 0.6, top - ch, cw, ch)
        draw_cp(ax, r)
        ax.set_xlim(0, w)
        ax.set_ylim(0, h)
        ax.set_aspect("equal")
        ax.axis("off")
        legend(fig, 0.6, top - ch - 0.2, r["sheet"]["holediameter"] > 0 and r["holes"], width=cw)
        scale_txt = (f"Actual size ({w:g} x {h:g} mm) at 100 % print scale." if scale > 0.999
                     else f"Scale 1:{1 / scale:.2f} (the sheet is {w:g} x {h:g} mm).")
        fig.text(0.6 / W_IN, (top - ch - 0.42) / H_IN, "Seen from the printed (grooved) face. " + scale_txt,
                 fontsize=7.6, color="0.25", va="top")
        tx, tw, ty = 0.6 + cw + 0.35, 7.3 - cw - 0.35, top
        cp_bottom = top - ch - 0.62
    else:
        # every variant side by side, same scale
        gap = 6.0
        widths = [A[n]["sheet"]["w"] for n in names]
        heights = [A[n]["sheet"]["h"] for n in names]
        total = sum(widths) + gap * (len(names) - 1)
        scale = min(7.3 / (total * MM), 3.0 / (max(heights) * MM))
        ax = axes_in(fig, 0.6, top - max(heights) * MM * scale, total * MM * scale, max(heights) * MM * scale)
        x0 = 0.0
        for n, w, h in zip(names, widths, heights):
            draw_cp(ax, A[n], x0)
            ax.text(x0 + w / 2, -3.0, f"{n.replace('-', ' / ')} degrees\n{stl_name(M, n)}", ha="center",
                    va="top", fontsize=6.6, linespacing=1.3)
            x0 += w + gap
        ax.set_xlim(0, total)
        ax.set_ylim(0, max(heights))
        ax.set_aspect("equal")
        ax.axis("off")
        ch = max(heights) * MM * scale
        legend(fig, 0.6, top - ch - 0.55, any(A[n]["holes"] for n in names))
        fig.text(0.6 / W_IN, (top - ch - 0.77) / H_IN,
                 f"Seen from the printed (grooved) face. Scale 1:{1 / scale:.2f}; "
                 f"sheets {', '.join(f'{A[n]['sheet']['w']:.0f} x {A[n]['sheet']['h']:.0f}' for n in names)} mm "
                 f"(edge = {A[names[0]]['params']['edge']:g} mm).", fontsize=7.6, color="0.25", va="top")
        tx, tw, ty = 0.6, 3.55, top - ch - 1.08
        cp_bottom = None

    # the print and the checks
    r0 = A[names[0]]
    res = r0["layers"]
    print_txt = [f"{len(r0['creases'])} crease lines, 0.4 mm sheet, 0.5 mm grooves leaving a 0.2 mm hinge"
                 + (f"; holes of {r0['sheet']['holediameter']:g} mm where creases meet." if r0["holes"] else "."),
                 "Files: " + M["scad"] + " (OpenSCAD source; every size is a parameter, copies prints "
                 "several units at once), " + ", ".join(stl_name(M, n) for n in names) + ".",
                 "For a small (110 mm) bed: the " + M["scad"][:-5] + "-plate*.stl files hold several smaller "
                 "units, kept near the bed's centre (" + M["scad"][:-5] + "-plates.png).",
                 f"The folded unit is {r0['thick']} layers ({r0['thick'] * 0.4:.1f} mm) thick at most. "
                 "Print flat, grooved face up, 0.2 mm layers."]
    check_txt = ["The folding steps below were simulated layer by layer (tools/foldseq.py): the creases "
                 "they make are exactly the printed ones, mountains and valleys included.",
                 f"Folded completely flat (assembly folds too), every vertex passes Kawasaki and Maekawa, "
                 f"and the layers stack without crossing (up to {res['depth']} layers).",
                 "The shapes overleaf are exact: the units' triangles meet at the face centres or pyramid tips."]
    if len(names) == 1:
        fig.text(tx / W_IN, (ty - 0.02) / H_IN, "The print", fontsize=10.5, weight="bold", va="top")
        yy = text_block(fig, tx, ty - 0.27, tw, print_txt, size=7.9, bullet=True)
        fig.text(tx / W_IN, (yy - 0.08) / H_IN, "Checked (tools/check_all.py)", fontsize=10.5, weight="bold", va="top")
        yy = text_block(fig, tx, yy - 0.33, tw, check_txt, size=7.9, bullet=True)
        steps_top = min(cp_bottom, yy) - 0.2
    else:
        fig.text(0.6 / W_IN, ty / H_IN, "The print", fontsize=10.5, weight="bold", va="top")
        y1 = text_block(fig, 0.6, ty - 0.25, 3.55, print_txt, size=7.9, bullet=True)
        fig.text(4.35 / W_IN, ty / H_IN, "Checked (tools/check_all.py)", fontsize=10.5, weight="bold", va="top")
        y2 = text_block(fig, 4.35, ty - 0.25, 3.55, check_txt, size=7.9, bullet=True)
        steps_top = min(y1, y2) - 0.15

    # folding sequence
    seq = A[M.get("step_variant", names[0])]["seq"]
    fig.text(0.6 / W_IN, steps_top / H_IN, "Folding the unit", fontsize=11, weight="bold", va="top")
    fig.text((W_IN - 0.6) / W_IN, steps_top / H_IN,
             "white: printed face   grey: back   - - - valley   -·· mountain",
             fontsize=7.5, color="0.3", va="top", ha="right")
    steps = seq.steps
    ncol = 4
    nrow = (len(steps) + 1 + ncol - 1) // ncol
    cell_w = 7.3 / ncol
    avail = steps_top - 0.3 - 0.45
    cell_h = min(2.3, avail / nrow)
    for k in range(len(steps) + 1):
        row, col = divmod(k, ncol)
        x = 0.6 + col * cell_w
        ytop = steps_top - 0.3 - row * cell_h
        cap_h = 0.42
        if k < len(steps):
            ax = axes_in(fig, x + 0.08, ytop - cell_h + cap_h, cell_w - 0.16, cell_h - cap_h - 0.05)
            foldseq.draw_step(ax, steps[k], None, lw=0.5)
            cap = steps[k].caption
        else:
            img = M["_unit_img"]
            ax = axes_in(fig, x + 0.08, ytop - cell_h + cap_h, cell_w - 0.16, cell_h - cap_h - 0.05)
            ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
            ax.axis("off")
            cap = M["_unit_cap"]
        text_block(fig, x + 0.05, ytop - cell_h + cap_h - 0.02, cell_w - 0.1, [cap], size=7.4,
                   numbered=False) if k >= len(steps) else \
            text_block(fig, x + 0.05, ytop - cell_h + cap_h - 0.02, cell_w - 0.1, [f"{k + 1}. {cap}"], size=7.4)
    rel = os.path.relpath(scad, ROOT)
    fig.text(0.5, 0.25 / H_IN, f"{rel}   •   page 1 of 2: the unit   •   turn over for the shapes",
             fontsize=7.5, color="0.35", ha="center")
    pdf.savefig(fig)
    plt.close(fig)


def page_back(pdf, folder, M, scad, A, images):
    fig = plt.figure(figsize=(W_IN, H_IN))
    fig.text(0.6 / W_IN, 10.55 / H_IN, f"{M['title']}: what to build", fontsize=15, weight="bold", va="top")
    y = 10.05
    # row A: the unit and partial assemblies
    rowA = images["rowA"]
    n = len(rowA)
    gap = 0.12
    w = (7.3 - gap * (n - 1)) / n
    hA = 1.95
    for k, (img, cap) in enumerate(rowA):
        show(fig, 0.6 + k * (w + gap), y - hA, w, hA, img, None)
        text_block(fig, 0.6 + k * (w + gap) + 0.05, y - hA + 0.17, w - 0.1, [cap], size=7.6)
    y -= hA + 0.32
    # the shapes
    shapes = images["shapes"]
    ncol = 4 if len(shapes) <= 8 else 5
    nrow = (len(shapes) + ncol - 1) // ncol
    w = (7.3 - gap * (ncol - 1)) / ncol
    hS = 2.05 if nrow > 1 else 2.6
    fig.text(0.6 / W_IN, y / H_IN, "Shapes", fontsize=11, weight="bold", va="top")
    y -= 0.22
    for k, (img, title, sub) in enumerate(shapes):
        row, col = divmod(k, ncol)
        x = 0.6 + col * (w + gap)
        yy = y - row * (hS + 0.1)
        show(fig, x, yy - hS + 0.18, w, hS - 0.18, img, None)
        fig.text((x + w / 2) / W_IN, (yy - hS + 0.34) / H_IN, title, fontsize=8.6, weight="bold",
                 ha="center", va="center")
        fig.text((x + w / 2) / W_IN, (yy - hS + 0.2) / H_IN, sub, fontsize=7.4, ha="center", va="top",
                 color="0.2", linespacing=1.25)
    y -= nrow * (hS + 0.1) + 0.12
    # text
    fig.text(0.6 / W_IN, y / H_IN, "Assembling", fontsize=11, weight="bold", va="top")
    text_block(fig, 0.6, y - 0.28, 4.3, M["assembly"], size=8.3, numbered=True)
    fig.text(5.15 / W_IN, y / H_IN, "Tips", fontsize=11, weight="bold", va="top")
    text_block(fig, 5.15, y - 0.28, 2.75, M["tips"], size=7.8, bullet=True)
    text_block(fig, 0.6, 0.62, 7.3, [
        "Light = the outside of the units, grey = inside. The 3D views are exact models (tools/polyhedra.py) "
        "drawn by tools/render3d.py; the paper's thickness is left out. Lines: unit edges; fainter lines: "
        "where a unit's two flaps meet."], size=6.8, color="0.35")
    rel = os.path.relpath(scad, ROOT)
    fig.text(0.5, 0.25 / H_IN, f"{rel}   •   page 2 of 2", fontsize=7.5, color="0.35", ha="center")
    pdf.savefig(fig)
    plt.close(fig)


# ------------------------------------------------------------------ pictures
def pictures(folder, M, A):
    px = lambda w, h: (int(w * DPI), int(h * DPI))
    shapes = []
    for shape in M["shapes"]:
        e = shape_edge(folder, M, shape, A)
        X, mesh = shape_model(shape, e)
        across = ph.size_across(X)
        img = render_shape(X, mesh, px(1.75 if len(M["shapes"]) <= 8 else 1.4, 1.8))
        size = f"edge {e:.3g} mm" if shape_flat(shape) else f"{across:.0f} mm tip to tip"
        sub = f"{shape[1]} units" + (f" of {shape[2].replace('-', '/')}\u00b0" if shape[2] else "") + f"\n{size}"
        shapes.append((img, shape[0], sub))
    rowA = []

    def units_img(V, F, T, edges, w, h, daz=28, del_=18):
        X, m = ph.units(V, F, T, edges)
        az, el = outside_view(V, X, daz, del_)
        return render3d.render(X, m, az=az, el=el, size=px(w, h))

    if folder == "sonobe":
        e = A[""]["params"]["side"] / 2
        V, F = ph.solid("octahedron", e)
        T = ph.tips(V, F, apexangle=90)
        ed = ph.face_edges(F, 0)
        rowA.append((units_img(V, F, T, [ed[0]], 2.35, 1.75),
                     "One unit folded for the stars: the square folded in half, the tabs behind."))
        rowA.append((units_img(V, F, T, ed, 2.35, 1.75, 20, 15),
                     "Three units: each tab in the next unit's pocket makes a pyramid."))
        X, m = ph.sonobe_cube_unit(e * 2 ** 0.5 / 2)
        rowA.append((render3d.render(X, m, az=-60, el=30, size=px(2.35, 1.75)),
                     "One unit folded for the cube: the square flat, the tabs at 90 degrees."))
        M["_unit_img"] = units_img(V, F, T, [ed[0]], 1.7, 1.5)
        M["_unit_cap"] = "The finished unit, opened for a star."
    else:
        e = A["90"]["params"]["edge"]
        V, F = ph.solid("dodecahedron", e)
        T = ph.tips(V, F, apexangle=72)
        ed = ph.face_edges(F, 0)
        rowA.append((units_img(V, F, T, [ed[0]], 1.75, 1.75),
                     "A 72 degree unit, folded for the dodecahedron."))
        rowA.append((units_img(V, F, T, ed, 1.75, 1.75, 15, 20),
                     "Five units make a face; the tabs meet in the middle."))
        V, F = ph.solid("octahedron", e)
        T = ph.tips(V, F, apexangle=60)
        ed = ph.face_edges(F, 0)
        rowA.append((units_img(V, F, T, [ed[0]], 1.75, 1.75),
                     "A 60 degree unit with its tabs folded, for a star."))
        rowA.append((units_img(V, F, T, ed, 1.75, 1.75, 20, 15),
                     "Three units make one spike of the stella octangula."))
        V, F = ph.solid("cube", e)
        T = ph.tips(V, F, apexangle=90)
        M["_unit_img"] = units_img(V, F, T, [ph.face_edges(F, 0)[0]], 1.7, 1.5)
        M["_unit_cap"] = "The finished unit (90 degrees), opened for the cube."
    return dict(rowA=rowA, shapes=shapes)


def make(folder, stl=True):
    M = MODULES[folder]
    print(folder, flush=True)
    scad, A = analyse(folder, M)
    images = pictures(folder, M, A)
    out = os.path.join(ROOT, "modular", folder, M["scad"][:-5] + "-guide.pdf")
    with PdfPages(out) as pdf:
        page_front(pdf, folder, M, scad, A)
        page_back(pdf, folder, M, scad, A, images)
        meta = pdf.infodict()
        meta["Title"] = f"{M['title']}: folding guide"
        meta["Subject"] = "3D printed modular origami"
    big = M["shapes"][-1] if folder == "sonobe" else M["shapes"][4]
    X, mesh = shape_model(big, shape_edge(folder, M, big, A))
    render3d.save(render_shape(X, mesh, (480, 360)), os.path.join(ROOT, "modular", folder, "preview.png"))
    print(f"  -> {os.path.relpath(out, ROOT)}", flush=True)
    if stl:
        make_stls(folder, M, scad)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    for f in MODULES:
        if not args or any(a in f for a in args):
            make(f, stl="--no-stl" not in sys.argv)


if __name__ == "__main__":
    main()
