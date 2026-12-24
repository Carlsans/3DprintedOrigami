#!/usr/bin/env python3
"""Make the folding guide of every pattern: one US-letter sheet, both sides,
black and white, saved as patterns/<folder>/<file>-guide.pdf, plus
patterns/<folder>/preview.png for the README.

    python3 tools/make_guides.py            # all patterns
    python3 tools/make_guides.py hypar      # only folders containing "hypar"

Front: the crease pattern (at 1:1 when the sheet fits), the legend, what the
print is and what was checked. Back: the folded shape in 3D (bar-and-hinge
simulation, tools/fold3d.py, drawn by tools/render3d.py), the finished
front, back and backlit views of flat tessellations (from the layer order
found by tools/layers.py), and how to fold it.

Texts and view settings are in tools/guide_info.py.
"""
import glob
import math
import os
import sys
import textwrap

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Circle, Polygon, Rectangle  # noqa: E402

import fold3d  # noqa: E402
import layers  # noqa: E402
import render3d  # noqa: E402
import rigid  # noqa: E402
import verify_creases as vc  # noqa: E402
from guide_info import COMMON_TIPS, GUIDES, LEVEL_INFO, PRECREASE  # noqa: E402
import levels as levels_of  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W_IN, H_IN = 8.5, 11.0
MM = 1 / 25.4
DPI = 250
BW = dict(color="black")
plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})


# ------------------------------------------------------------------ analysis
def analyse(folder, info, level=None):
    scad = glob.glob(os.path.join(ROOT, "patterns", folder, "*.scad"))[0]
    sheet, creases, holes = vc.run_openscad(scad, levels_of.defines(folder, level) if level else [])
    g = vc.build_graph(sheet, creases)
    faces, inner, T, worst, unreached = vc.fold(g, sheet.get("cutouts", []))
    verr, vinfo = vc.check_vertices(g, sheet)
    notes, warns = vc.physical(g, sheet, holes, vinfo["real"])
    sol = vc.solve_mv(g, sheet, prefer={e: mv for e, mv in g.edges.items() if mv != vc.BOUNDARY})
    pts = np.vstack([(T[k][:2, :2] @ np.array([g.pts[v] for v in faces[k]]).T).T + T[k][:2, 2] for k in inner])
    folded = pts.max(0) - pts.min(0)
    d = dict(scad=scad, name=os.path.basename(scad)[:-5] + (f"-{level}" if level else ""), sheet=sheet, creases=creases, holes=holes,
             g=g, faces=faces, inner=inner, T=T, ok=not verr and worst < 1e-3 and not unreached,
             vertices=vinfo["vertices"], min_sector=vinfo["min_sector"], solver=sol is not None,
             folded=folded, notes=notes, warns=warns)
    narrow = [n for n in notes if n.startswith("narrowest panel")]
    d["narrowest"] = float(narrow[0].split()[2]) if narrow else None
    if sheet.get("fold"):
        res = dict(ok=None, message="3D pattern: not folded flat")
    else:
        res = layers.solve_layers(g, faces, inner, T, budget=20000)
    d["layers"] = res
    d["rigid"] = None
    if not sheet.get("cutouts") and not sheet.get("fold"):
        worst, undecided = rigid.check(g)
        d["rigid"] = None if undecided else worst < 1e-6
    print(f"  {d['name']}: {len(creases)} creases, {len(inner)} panels; layers: {res['message']}", flush=True)
    return d


def simulate(d, info):
    seam = info.get("tube") == "kresling"
    m = fold3d.load(d["scad"], [], seam)["mesh"] if seam else None
    if m is None:
        m = fold3d.Mesh(d["g"], d["faces"], d["inner"], fold=d["sheet"].get("fold"))
    model = fold3d.Model(m, table=info.get("table", 0.0))
    views = list(info.get("folds", [])) + [v[0] for v in info["hero"]] + [v[0] for v in info.get("row", [])]
    folds = sorted({f for f in views if not isinstance(f, str)})
    start = None
    if seam:
        P = d["sheet"]["params"]
        start = fold3d.kresling_tube(m, P["sides"], P["panel"], P["shift"], P["rowheight"])
    want = [f for f in folds if f > 0]
    states, model = fold3d.simulate(m, want, model=model, start=start) if want else ({}, model)
    if 0.0 in folds:
        states[0.0] = start if start is not None else m.initial()
    reports = {f: fold3d.fold_report(m, model, X, f) for f, X in states.items() if f > 0}
    for f, r in sorted(reports.items()):
        print("    " + fold3d.format_report(r), flush=True)
    if any(isinstance(f, str) for f in views):
        res = d["layers"]
        if not res.get("ok"):
            raise SystemExit(f"{d['name']}: a folded-flat view needs a layer order ({res['message']})")
        ext = np.ptp(np.vstack(list(res["poly"].values())), axis=0).max()
        Xs, ms = layers.stack_mesh(res, dz=min(1.2, 0.08 * ext / res["depth"]))
        states["stack"] = (Xs, ms)
        states["stack-back"] = (Xs * [1, -1, -1], ms)      # turned over, about the x axis
    return m, states, reports


def image(states, mesh, f, az, el, size):
    """A simulated state (fold amount) or the folded-flat stack ("stack", "stack-back").
    The models have the front on the grooved face; it is the smooth one, under it, so
    the real sheet is their mirror image, and so are the pictures."""
    if isinstance(f, str):
        X, m = states[f]
        return render3d.render(X, m, az=az, el=el, size=size, line_tol=2e-4)[:, ::-1].copy()
    return render3d.render(states[f], mesh, az=az, el=el, size=size)[:, ::-1].copy()


def caption(f, el):
    if f == "stack":
        return "folded flat"
    if f == "stack-back":
        return "folded flat, turned over"
    return f"folded {f:.0%}" + (", seen from the side" if el < 20 else ", from above" if el > 80 else "")


# ------------------------------------------------------------------- drawing
def text_block(fig, x, y, width_in, paragraphs, size=9.0, gap=0.35, numbered=False, bullet=False, color="black"):
    """Wrapped paragraphs from (x, y) in inches downwards; returns the y below."""
    chars = int(width_in * 72 / (size * 0.52))
    line_h = size * 1.32 / 72
    for k, p in enumerate(paragraphs):
        prefix = f"{k + 1}. " if numbered else ("• " if bullet else "")
        lines = textwrap.wrap(p, chars - len(prefix))
        for i, ln in enumerate(lines):
            fig.text(x / W_IN, y / H_IN, (prefix if i == 0 else " " * len(prefix) * 2 if prefix else "") + ln,
                     fontsize=size, va="top", color=color)
            y -= line_h
        y -= gap * line_h
    return y


def axes_in(fig, x, y, w, h):
    return fig.add_axes([x / W_IN, y / H_IN, w / W_IN, h / H_IN])


def draw_cp(ax, d):
    """The creases as seen while folding, with the grooved face towards you. That
    is the back of the folded sheet, so the file's valleys are mountains here."""
    sheet = d["sheet"]
    w, h = sheet["w"], sheet["h"]
    for (p, q, mv) in d["creases"]:
        mv = -mv
        if mv == 1:
            ax.plot([p[0], q[0]], [p[1], q[1]], color="black", lw=0.8, solid_capstyle="butt")
        elif mv == -1:
            ax.plot([p[0], q[0]], [p[1], q[1]], color="black", lw=0.8, ls=(0, (3.2, 1.8)))
        else:
            ax.plot([p[0], q[0]], [p[1], q[1]], color="0.5", lw=0.6)
    for poly in sheet.get("cutouts", []):
        ax.add_patch(Polygon(poly, closed=True, facecolor="white", edgecolor="black", lw=1.2, hatch="////"))
    if sheet["holediameter"] > 0:
        for hx, hy in d["holes"]:
            ax.add_patch(Circle((hx, hy), sheet["holediameter"] / 2, fill=False, color="0.35", lw=0.35))
    ax.add_patch(Rectangle((0, 0), w, h, fill=False, edgecolor="black", lw=1.4))
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.set_aspect("equal")
    ax.axis("off")


def page_front(pdf, d, info):
    fig = plt.figure(figsize=(W_IN, H_IN))
    sheet = d["sheet"]
    w, h = sheet["w"], sheet["h"]
    fig.text(0.6 / W_IN, 10.68 / H_IN, info["title"], fontsize=22, weight="bold", va="top")
    fig.text(0.6 / W_IN, 10.22 / H_IN, info["tagline"], fontsize=11.5, style="italic", va="top")
    fig.text((W_IN - 0.6) / W_IN, 10.62 / H_IN, "3D printed origami\nfolding guide", fontsize=8,
             ha="right", va="top", color="0.3")
    y = text_block(fig, 0.6, 9.9, 7.3, [info["about"]], size=9.0)
    # crease pattern, at 1:1 when it fits
    top, bottom = y - 0.08, 3.12
    avail_w, avail_h = 7.3, top - bottom
    scale = min(1.0, avail_w / (w * MM), avail_h / (h * MM))
    cw, ch = w * MM * scale, h * MM * scale
    ax = axes_in(fig, (W_IN - cw) / 2, top - ch, cw, ch)
    draw_cp(ax, d)
    # legend
    ly = top - ch - 0.22
    lx = (W_IN - cw) / 2
    items = [("mountain", dict(color="black", lw=1.0)),
             ("valley", dict(color="black", lw=1.0, ls=(0, (3.2, 1.8))))]
    lax = axes_in(fig, lx, ly - 0.12, 7.3, 0.22)
    lax.set_xlim(0, 7.3)
    lax.set_ylim(0, 1)
    lax.axis("off")
    xx = 0
    for label, st in items:
        lax.add_line(Line2D([xx, xx + 0.45], [0.5, 0.5], **st))
        lax.text(xx + 0.55, 0.5, label, fontsize=8.5, va="center")
        xx += 1.45
    if sheet["holediameter"] > 0 and d["holes"]:
        lax.plot([xx + 0.1], [0.5], "o", mfc="none", mec="0.35", ms=5, mew=0.7)
        lax.text(xx + 0.25, 0.5, "hole", fontsize=8.5, va="center")
        xx += 0.95
    if sheet.get("cutouts"):
        lax.add_patch(Rectangle((xx, 0.15), 0.3, 0.7, facecolor="white", edgecolor="black", hatch="////", lw=0.8))
        lax.text(xx + 0.4, 0.5, "cut out", fontsize=8.5, va="center")
        xx += 1.2
    scale_txt = ("Seen from the grooved face, the back. "
                 + (f"Actual size ({w:g} x {h:g} mm) at 100 % print scale: lay the print on it to check."
                    if scale >= 0.999 else f"Scale 1:{1 / scale:.2f} (the sheet is {w:g} x {h:g} mm)."))
    fig.text(min(lx, 1.3) / W_IN, (ly - 0.2) / H_IN, scale_txt, fontsize=7.8, color="0.25", va="top")

    # what the print is / what was checked
    sh = sheet
    params = sheet.get("params", {})
    stl = d["name"] + ".stl"
    left = [f"Sheet {w:g} x {h:g} mm, {sh['sheetthickness']:g} mm thick. Grooves {sh['creasewidth']:g} mm wide on every crease leave a "
            f"{sh['creasethickness']:g} mm hinge"
            + (f"; {len(d['holes'])} holes of {sh['holediameter']:g} mm at the crease vertices."
               if sh["holediameter"] > 0 and d["holes"] else "."),
            f"{len(d['creases'])} crease lines, {d['vertices']} vertices, {len(d['inner'])} panels; "
            f"narrowest panel {d['narrowest']:.1f} mm.",
            f"Files: {os.path.basename(d['scad'])} (OpenSCAD source, every size is a parameter), {stl} (ready to "
            f"print), {d['name']}-thick.stl (0.3 mm smooth layer + 0.2 mm grooved layer).",
            "Print flat, grooved face up, 0.2 mm layers (-thick: first layer 0.3), in PETG, not ASA, on "
            "hairsprayed glass. The first layer is half the sheet: fine Z offset, level bed; cancel if it "
            "lifts (README). Let the bed cool before peeling."]
    res = d["layers"]
    if res.get("ok"):
        lay = (f"The folded layers can be stacked without crossing: a stacking order exists "
               f"({len(res['cells'])} folded regions, up to {res['depth']} layers).")
    elif res.get("ok") is False:
        lay = ("The layers can't all be pressed flat: the sheet would pass through itself. "
               "That's expected here: this is a 3D shape." if info["kind"] == "3d" else
               "WARNING: the layers can't be stacked flat.")
    else:
        lay = ("Whether it presses completely flat was not decided (the layer search gave up); "
               "it is meant as a 3D shape." if info["kind"] == "3d" else "Layer order not decided.")
    if sheet.get("fold"):
        fr = sorted({round(f[2], 2) for f in sheet["fold"]})
        right = ["A 3D pattern: the creases stop part-way ("
                 + ", ".join(f"{f:g}" for f in fr) + " of a full fold, the rest all the way), so it "
                 "isn't meant to fold flat; every crease ends on the sheet's edge or on other creases.",
                 "Folded into that shape in a simulation of the PETG sheet (tools/foldsim.py): it gets "
                 "there in one smooth motion with every panel flat, far below PETG's elastic limit."]
    else:
        right = ["Every vertex satisfies Kawasaki's and Maekawa's theorems and the big-little-big lemma "
                 "with the mountain/valley assignment shown.",
                 "Folding the whole sheet panel by panel gives one consistent folded state"
                 + (f", {d['folded'][0]:.0f} x {d['folded'][1]:.0f} mm." if info["kind"] == "flat" else "."),
                 lay]
        if d.get("rigid"):
            right.append("It folds rigidly: every panel stays flat from the flat sheet to the folded one, in "
                         "one motion (the fold-angle ratios agree around every loop, tools/rigid.py).")
    fig.text(0.6 / W_IN, 2.5 / H_IN, "The print", fontsize=10.5, weight="bold", va="top")
    text_block(fig, 0.6, 2.26, 3.55, left, size=7.6, bullet=True)
    fig.text(4.35 / W_IN, 2.5 / H_IN, "Checked (tools/check_all.py)", fontsize=10.5, weight="bold", va="top")
    text_block(fig, 4.35, 2.26, 3.55, right, size=7.9, bullet=True)
    rel = os.path.relpath(d["scad"], ROOT)
    fig.text(0.5, 0.25 / H_IN, f"{rel}   •   page 1 of 2: crease pattern   •   turn over for the folded shape",
             fontsize=7.5, color="0.35", ha="center")
    pdf.savefig(fig)
    plt.close(fig)


def show(fig, x, y, w, h, img, caption=None):
    """Image in the box (x, y, w, h) inches, caption just under it."""
    ax = axes_in(fig, x, y + 0.2, w, h - 0.2)
    ax.imshow(img, cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
    ax.axis("off")
    if caption:
        fig.text((x + w / 2) / W_IN, (y + 0.12) / H_IN, caption, fontsize=8.5, ha="center", va="center")


def folded_views(d):
    res = d["layers"]
    return res.get("ok") and res["depth"] <= 14


def page_back(pdf, d, info, mesh, states):
    fig = plt.figure(figsize=(W_IN, H_IN))
    fig.text(0.6 / W_IN, 10.55 / H_IN, f"{info['title']}: what it looks like", fontsize=15, weight="bold", va="top")
    # row A: folding sequence
    fw, fh = 2.35, 2.45
    xs = [0.6, 0.6 + fw + 0.125, 0.6 + 2 * (fw + 0.125)]
    yA = 7.85
    view_az, view_el = info["hero"][0][1], info["hero"][0][2]
    row = info.get("row") or [(f, view_az, view_el) for f in info["folds"]]
    for x, view in zip(xs, row):
        f, az, el = view[:3]
        img = image(states, mesh, f, az, el, (int(fw * DPI), int((fh - 0.2) * DPI)))
        show(fig, x, yA, fw, fh, img, view[3] if len(view) > 3 else caption(f, el))
    # row B
    yB = 4.55
    if info["kind"] == "flat" and folded_views(d):
        res = d["layers"]
        bw = 2.35
        for x, (view, light, cap) in zip(xs, (("front", False, "folded flat: front (smooth side)"),
                                             ("back", False, "back (grooved side)"),
                                             ("front", True, "held against the light"))):
            ax = axes_in(fig, x, yB + 0.3, bw, 2.95)
            layers.draw_folded(res, ax, view, light=light, lw=0.35)
            ax.invert_xaxis()                             # as in image()
            fig.text((x + bw / 2) / W_IN, (yB + 0.17) / H_IN, cap, fontsize=8.5, ha="center", va="center")
    else:
        hw, hh = 3.6, 3.2
        for x, view in zip((0.6, 0.6 + hw + 0.1), (info["hero"] + info["hero"])[:2]):
            f, az, el = view[:3]
            img = image(states, mesh, f, az, el, (int(hw * DPI), int((hh - 0.2) * DPI)))
            show(fig, x, yB + 0.05, hw, hh, img, view[3] if len(view) > 3 else caption(f, el))
    text_block(fig, 0.6, 0.66, 7.3, [
             "Light = smooth face (the front), grey = grooved face. Part-folded views: bar-and-hinge simulation (tools/fold3d.py), "
             "the model of Origami Simulator. Folded-flat views: the layer order found by tools/layers.py, "
             "layers spread apart."], size=6.8, color="0.35")
    # text
    fig.text(0.6 / W_IN, 4.38 / H_IN, "How to fold", fontsize=11, weight="bold", va="top")
    y = text_block(fig, 0.6, 4.1, 4.3, [PRECREASE] + info["steps"], size=8.6, numbered=True)
    fig.text(5.15 / W_IN, 4.38 / H_IN, "Tips", fontsize=11, weight="bold", va="top")
    text_block(fig, 5.15, 4.1, 2.75, info["tips"] + COMMON_TIPS, size=8.0, bullet=True)
    rel = os.path.relpath(d["scad"], ROOT)
    fig.text(0.5, 0.25 / H_IN, f"{rel}   •   page 2 of 2", fontsize=7.5, color="0.35", ha="center")
    pdf.savefig(fig)
    plt.close(fig)


def make(folder, level=None):
    info = GUIDES[folder]
    if level:
        _, hexes, triangles = levels_of.LEVELS[folder][level]
        tag, about, steps = LEVEL_INFO[level]
        count = lambda k, what: f"{k or 'no'} whole {what} twist{'' if k == 1 else 's'}"
        only = {"grid-triangle-twists": "triangle", "grid-hexagon-twists": "hexagon"}.get(folder)      # one kind of twist
        n = count(hexes or triangles, only) if only else f"{count(hexes, 'hexagon')} and {count(triangles, 'triangle')}"
        if only and steps:
            about = about.replace("learn both twists", "learn the twist")
            steps = [s for s in steps if "Bring the triangle" not in s and "Start with" not in s]
            steps[1:1] = [f"Start with a {only} twist near the middle: turn it a little, all its pleats the same way. Bring the twists "
                          "round it along, each one a little at a time: every twist depends on its neighbours.",
                          "Then close from the sides and press flat."]
        info = dict(info, title=f"{info['title']}: {level}", tagline=tag, about=about.format(twists=n, title=info["title"]),
                    steps=steps or info["steps"])
    print(f"{folder}" + (f" ({level})" if level else ""), flush=True)
    d = analyse(folder, info, level)
    mesh, states, reports = simulate(d, info)
    out = os.path.join(ROOT, "patterns", folder, d["name"] + "-guide.pdf")
    with PdfPages(out) as pdf:
        page_front(pdf, d, info)
        page_back(pdf, d, info, mesh, states)
        meta = pdf.infodict()
        meta["Title"] = f"{info['title']}: folding guide"
        meta["Subject"] = "3D printed origami"
    f, az, el = info["hero"][0][:3]
    if not level:
        render3d.save(image(states, mesh, f, az, el, (480, 360)),
                      os.path.join(ROOT, "patterns", folder, "preview.png"))
    print(f"  -> {os.path.relpath(out, ROOT)}", flush=True)
    return d, reports


def main():
    args = sys.argv[1:]
    folders = [f for f in GUIDES if not args or any(a in f for a in args)]
    for f in folders:
        for level in [None, *levels_of.LEVELS.get(f, ())]:
            make(f, level)


if __name__ == "__main__":
    main()
