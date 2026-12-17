"""The modular origami units: folding sequences, shapes and guide texts.

Each module has
  folder, scad        : where it lives (modular/<folder>/<scad>)
  variants            : [(name, OpenSCAD -D overrides)]: one STL each
                        (the first is the file's defaults)
  sequence(params)    : the folding sequence (tools/foldseq.py), in the
                        coordinates of the .scad file (mm), built from the
                        CP_PARAM values the file echoes. The crease pattern it
                        ends with must be the file's: tools/check_all.py
                        compares them.
  shapes              : what to build: (name, units, variant, model)
  texts               : title, tagline, about, assembly steps, tips
"""
import math

import numpy as np

from foldseq import Sheet


# ------------------------------------------------------------------ Sonobe
def sonobe_sequence(p):
    u = p["side"] / 4

    def P(x, y):
        return (x * u, y * u)

    s = Sheet([[P(0, 0), P(4, 0), P(4, 4), P(0, 4)]])
    Fb = lambda f: f.centroid()[1] < 1 * u           # the bottom flap (paper coordinates)
    Ft = lambda f: f.centroid()[1] > 3 * u
    s.fold(P(0, 1), P(4, 1), P(2, 0.5), "valley", caption="Valley-fold the bottom edge to the middle.")
    s.fold(P(0, 3), P(4, 3), P(2, 3.5), "valley", caption="Valley-fold the top edge to the middle.")
    s.fold(P(0, 1), P(1, 2), P(0.2, 1.8), "valley", select=Fb,
           caption="Fold the corner of the bottom flap down over the flap.")
    s.fold(P(3, 2), P(4, 3), P(3.8, 2.2), "valley", select=Ft,
           caption="Same with the corner of the top flap.")
    s.fold(P(2, 1), P(4, 3), P(3.5, 1.2), "tuck", under=Ft,
           caption="Fold the bottom right corner up and tuck it under the top flap.")
    s.fold(P(0, 1), P(2, 3), P(0.5, 2.5), "tuck", under=Fb,
           caption="Fold the top left corner down and tuck it under the bottom flap.")
    s.mark([(P(2, 1), P(1, 2), "mountain"), (P(2, 3), P(3, 2), "mountain"), (P(2, 1), P(2, 3), "valley")],
           caption="Crease the tabs behind and the square in half, then open them.")
    s.fold(P(2, 1), P(1, 2), P(0.5, 1.2), "mountain", record=False)
    s.fold(P(2, 3), P(3, 2), P(3.5, 2.8), "mountain", record=False)
    s.fold(P(2, 0), P(2, 4), P(3, 2), "valley", record=False)
    return s


# ------------------------------------------------------------ pyramid unit
def pyramid_geometry(a1, a2, e):
    """The unit's points (before the shift into the sheet), as in pyramidunit.scad."""
    r1, r2 = math.radians(a1), math.radians(a2)
    h1, h2 = (e / 2) / math.tan(r1 / 2), (e / 2) / math.tan(r2 / 2)
    B, D = np.array([0.0, 0.0]), np.array([0.0, e])
    M1, M2 = np.array([-h1, e / 2]), np.array([h2, e / 2])
    A = e * np.array([-math.sin(r1), -math.cos(r1)])
    C = np.array([0.0, e]) + e * np.array([math.sin(r2), math.cos(r2)])

    def refl(p, q, x):
        d = (q - p) / np.linalg.norm(q - p)
        v = x - p
        return p + 2 * (v @ d) * d - v

    return dict(B=B, D=D, M1=M1, M2=M2, A=A, C=C, O=np.array([0.0, e / 2]),
                M1b=refl(A, B, M1), M2b=refl(A, B, M2), M2t=refl(C, D, M2), M1t=refl(C, D, M1),
                straightb=abs(a1 + a2 / 2 - 90) < 1e-6, straightt=abs(a2 + a1 / 2 - 90) < 1e-6)


def pyramid_sequence(p):
    g = pyramid_geometry(p["apexangle"], p.get("apexangle2", p["apexangle"]), p["edge"])
    off = np.array([p["ox"], p["oy"]])
    G = {k: (v + off if isinstance(v, np.ndarray) else v) for k, v in g.items()}
    A, B, C, D, M1, M2 = (G[k] for k in ("A", "B", "C", "D", "M1", "M2"))
    pieces = [[A, B, M1], [B, D, M1], [B, M2, D], [D, C, M2]]
    pieces.append([A, G["M1b"], M2] if G["straightb"] else [A, G["M1b"], G["M2b"], B])
    pieces.append([C, G["M2t"], M1] if G["straightt"] else [C, G["M2t"], G["M1t"], D])
    s = Sheet(pieces)
    fb = (G["M1b"] + G["M2b"]) / 2
    ft = (G["M1t"] + G["M2t"]) / 2
    s.fold(A, B, fb, "valley", caption="Valley-fold the bottom flap onto the unit.")
    s.fold(C, D, ft, "valley", caption="Valley-fold the top flap onto the unit.")
    s.mark([(B, M1, "mountain"), (D, M2, "mountain"), (B, D, "valley")],
           caption="Crease the tabs behind and the middle line, then open them.")
    s.fold(B, M1, A, "mountain", record=False)
    s.fold(D, M2, C, "mountain", record=False)
    s.fold(B, D, M2, "valley", record=False)
    return s


MODULES = {
    "sonobe": dict(
        scad="sonobe.scad",
        title="Sonobe unit",
        tagline="The classic modular unit, folded from a square",
        about="Mitsunobu Sonobe's unit (1960s) is the most versatile unit of modular origami. "
              "Each unit is a parallelogram: a square in the middle, with a pocket under each flap, and "
              "a triangular tab at each end. Every tab slides into the pocket of another unit, and the "
              "units lock each other: no glue. Three units make Toshie's jewel, six a cube, twelve a "
              "stellated octahedron, thirty a stellated icosahedron.",
        variants=[("", [])],
        sequence=sonobe_sequence,
        step_view=None,
        shapes=[
            ("Toshie's jewel", 3, "", dict(solid="dihedron", apex=90)),
            ("Cube", 6, "", dict(solid="sonobe-cube")),
            ("Stellated octahedron", 12, "", dict(solid="octahedron", apex=90)),
            ("Stellated icosahedron", 30, "", dict(solid="icosahedron", apex=90)),
        ],
        assembly=[
            "Pyramids (jewel, octahedron, icosahedron): fold each unit's square in half (valley, "
            "the flaps outside) and its tabs behind, to about 90 degrees.",
            "Slide a tab into the pocket of the next unit, under its flap, until the tab's tip reaches "
            "the far corner. Three half-squares make a pyramid (a cube corner).",
            "Add units so that three meet at every pyramid tip; each pyramid sits on a triangle, "
            "and the base edges are the valleys between pyramids.",
            "Cube: leave the squares flat and fold the tabs to 90 degrees. Each square is a face; "
            "its tabs go round the cube edges into the pockets of the two neighbouring faces.",
        ],
        tips=[
            "Fold a few units first and build Toshie's jewel (3 units) to learn the lock.",
            "Print the units in two or three filament colours: the patterns of a Sonobe ball show "
            "best that way (stellated octahedron: 3 colours x 4).",
            "side sets the square (75 mm: a 26.5 mm cube); copies prints several units at once.",
            "Valley creases close their groove; mvsides = true moves the valley grooves to the back.",
        ],
    ),
    "pyramid-unit": dict(
        scad="pyramidunit.scad",
        title="Pyramid unit",
        tagline="A Sonobe unit cut to shape: Platonic solids, stars and Archimedean solids",
        about="The same lock as the Sonobe unit, printed as its outline: the parts the folded square "
              "hides inside are left out, so each unit has two layers at most and four creases. "
              "Because the outline is free, the angle of the triangles is too: with an apex angle of "
              "360/n the triangles of n units lie flat and make an n-sided face, so one unit shape "
              "builds the tetrahedron, octahedron and icosahedron (120), the cube (90), the "
              "dodecahedron (72); smaller angles raise a pyramid on every face (stars), and a unit with "
              "two different angles joins two kinds of face (Archimedean solids).",
        variants=[("90", ["apexangle=90"]), ("120", ["apexangle=120"]), ("72", ["apexangle=72"]),
                  ("60", ["apexangle=60"]), ("120-90", ["apexangle=120", "apexangle2=90"]),
                  ("120-72", ["apexangle=120", "apexangle2=72"])],
        sequence=pyramid_sequence,
        shapes=[
            ("Tetrahedron", 6, "120", dict(solid="tetrahedron", apex=120, pose="face")),
            ("Octahedron", 12, "120", dict(solid="octahedron", apex=120)),
            ("Icosahedron", 30, "120", dict(solid="icosahedron", apex=120, pose="vertex")),
            ("Cube", 12, "90", dict(solid="cube", apex=90)),
            ("Dodecahedron", 30, "72", dict(solid="dodecahedron", apex=72, pose="face")),
            ("Stellated octahedron", 12, "90", dict(solid="octahedron", apex=90)),
            ("Stella octangula", 12, "60", dict(solid="octahedron", apex=60)),
            ("Spiked icosahedron", 30, "60", dict(solid="icosahedron", apex=60, pose="vertex")),
            ("Cuboctahedron", 24, "120-90", dict(solid="cuboctahedron", apex={3: 120, 4: 90}, pose="face")),
            ("Icosidodecahedron", 60, "120-72", dict(solid="icosidodecahedron", apex={3: 120, 5: 72},
                                                    pose="face")),
        ],
        assembly=[
            "Each unit runs along one edge of the solid: fold its middle line (valley, flaps outside) "
            "to the angle between the two faces.",
            "Round each face, slide each unit's tab under the flaps of the next unit, until the tab "
            "covers the next triangle: the tips meet at the middle of the face.",
            "Flat faces (120, 90, 72): the tabs stay flat. Stars (60, or 90 on triangles): fold the "
            "tabs behind so that 3 triangles make a pyramid.",
            "Mixed units (120/90, 120/72): each unit joins a triangle to a square or a pentagon; "
            "the 120 side always goes on a triangle.",
            "Build one face, then the faces round one corner, then close the solid; the last units "
            "go in more easily with the solid held open a little.",
        ],
        tips=[
            "One STL per apex angle (two angles for the mixed units): pick the one named under the shape.",
            "edge sets the size: the solid's edge (40 mm: a 112 mm dodecahedron).",
            "Below 60 degrees (or apexangle + apexangle2 / 2 under 90) a flap would fold across "
            "its own unit: the file refuses it.",
            "Print each face's units in one colour, or each unit in a different one.",
        ],
    ),
}
