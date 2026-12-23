#!/usr/bin/env python3
"""Verify every pattern and every listed variation.

    python3 tools/check_all.py              # everything
    python3 tools/check_all.py miura        # only files whose path contains "miura"
    python3 tools/check_all.py --png out    # also draw each one into the folder out/
    python3 tools/check_all.py --no-layers  # skip the (slower) layer check
    python3 tools/check_all.py modular      # only the modular units

For each variation (a set of OpenSCAD -D overrides, the first one being the
file's defaults) it runs
  * tools/verify_creases.py --solve: Kawasaki, Maekawa, big-little-big, the
    fold map, and the mountain/valley solver;
  * tools/layers.py: a stacking order of the folded layers exists, so the
    sheet folds flat without passing through itself.
For the modular units, the folding sequence of tools/modular_info.py is
also simulated (tools/foldseq.py) and the creases it makes must be the file's.
Patterns marked "3d" are not meant to be pressed flat (the hypar, tubes, the
vault): their layer result is reported but doesn't fail the run. Patterns
whose creases stop part-way (the Resch triangles) aren't flat-folded at all:
verify_creases.py checks only their structure and the layers are skipped;
tools/foldsim.py folds them into their shape.

Use plain values in the overrides, not expressions naming the pattern's
variables: OpenSCAD applies -D inside the used library files too, where those
variables don't exist.
Exit status 1 if anything fails.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# file -> (kind, [(name, [defines])]); kind "flat" = must fold flat, "3d" = meant to stay 3D
VARIATIONS = {
    "patterns/miura-ori/miuraori.scad": ("flat", [
        ("default", []),
        ("steep", ["zigzagangle=35", "columns=9", "rows=7"]),
        ("fine", ["columns=14", "rows=12", "zigzagangle=15"]),
    ]),
    "patterns/herringbone/herringbone.scad": ("flat", [
        ("default", []),
        ("12-folds", ["folds=12"]),
        ("30deg", ["chevronangle=30"]),
    ]),
    "patterns/arc-miura/arcmiura.scad": ("flat", [
        ("default", []),
        ("reversed", ["angle1=35", "angle2=10"]),
        ("strong", ["angle1=5", "angle2=45", "rows=10"]),
    ]),
    "patterns/zigzag-miura/zigzagmiura.scad": ("flat", [
        ("default", []),
        ("double", ["rowangle=25", "columnangle=25"]),
        ("columns", ["rowangle=10", "columnangle=20"]),
    ]),
    "patterns/radial-miura/radialmiura.scad": ("3d", [
        ("default", []),
        ("24-spokes", ["spokes=24", "growth=1.25"]),
        ("coarse", ["spokes=12", "growth=1.5", "amplitude=0.25"]),
    ]),
    "patterns/yoshimura/yoshimura.scad": ("3d", [
        ("default", []),
        ("equilateral", ["columns=5", "rows=round(150/(30*sqrt(3)/2))"]),
        ("shallow", ["rows=16"]),
    ]),
    "patterns/kresling/kresling.scad": ("3d", [
        ("default", []),
        ("8-sides", ["sides=8", "rows=6"]),
        ("strong-twist", ["shift=2.5"]),
        ("yoshimura", ["shift=12.5"]),
    ]),
    "patterns/resch-triangle/reschtriangle.scad": ("3d", [
        ("default", []),
        ("big-tiles", ["side=18.75", "columns=5", "rows=9"]),
        ("small-tiles", ["side=10", "columns=13", "rows=21"]),
    ]),
    "patterns/waterbomb/waterbomb.scad": ("flat", [
        ("default", []),
        ("6-cells", ["cells=6"]),
    ]),
    "patterns/hypar/hypar.scad": ("3d", [
        ("default", []),
        ("hexagonal", ["sides=6"]),
        ("octagonal", ["sides=8", "rings=10"]),
        ("fine", ["rings=12"]),
    ]),
    "patterns/triangle-twist/triangletwist.scad": ("flat", [
        ("default", []),
        ("70deg", ["twistangle=70"]),
        ("big", ["side=45"]),
    ]),
    "patterns/square-twist-tessellation/squaretwisttessellation.scad": ("flat", [
        ("default", []),
        ("50deg", ["twistangle=50"]),
        ("3x3", ["twists=3"]),
        ("narrow-pleats", ["pleatwidth=7.5", "twistangle=60"]),
        ("5x5-200mm", ["twists=5", "sheetwidth=200"]),
    ]),
    "patterns/rigid-square-twist/rigidsquaretwist.scad": ("flat", [
        ("default", []),
        ("50deg", ["twistangle=50"]),
        ("3x3", ["twists=3"]),
        ("narrow-pleats", ["pleatwidth=7.5", "twistangle=60"]),
        ("6x6-200mm", ["twists=6", "sheetwidth=200"]),
    ]),
    "patterns/triangle-twist-tessellation/triangletwisttessellation.scad": ("flat", [
        ("default", []),
        ("70deg", ["twistangle=70", "twistside=10"]),
        ("200mm", ["tileside=40", "sheetwidth=200", "twistside=12"]),
    ]),
    "patterns/hex-twist-tessellation/hextwisttessellation.scad": ("flat", [
        ("default", []),
        ("70deg", ["twistangle=70", "pleatlength=36"]),
        ("150mm", ["sheetwidth=150", "side=12", "pleatlength=26"]),
    ]),
    "patterns/grid-triangle-twists/gridtriangletwists.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8121,0.1864]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8121,0.1864]"]),
    ]),
    "patterns/grid-hexagon-twists/gridhexagontwists.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.1693,0.615]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.1693,0.615]"]),
    ]),
    "patterns/grid-trihexagonal-twists/gridtrihexagonaltwists.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.0264,0.4721]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.0264,0.4721]"]),
    ]),
    "patterns/grid-hexagon-columns/gridhexagoncolumns.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.455,0.3293]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.455,0.3293]"]),
    ]),
    "patterns/grid-hexagon-stairs/gridhexagonstairs.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8121,0.0436]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.5264,0.7579]"]),
    ]),
    "patterns/grid-hexagon-rows/gridhexagonrows.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.0979,0.4721]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.3836,0.3293]"]),
    ]),
    "patterns/grid-hexagon-columns-spaced/gridhexagoncolumnsspaced.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.455,0.2579]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.0264,0.1864]"]),
    ]),
    "patterns/grid-hexagon-diagonals/gridhexagondiagonals.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8836,0.9721]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8836,0.9721]"]),
    ]),
    "patterns/grid-snub-hexagonal/gridsnubhexagonal.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8121,0.6864]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8121,0.615]"]),
    ]),
    "patterns/grid-hexagon-zigzag/gridhexagonzigzag.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8121,0.2579]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.5264,0.3293]"]),
    ]),
    "patterns/grid-hexagon-rows-spaced/gridhexagonrowsspaced.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.3121,0.615]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8836,0.4721]"]),
    ]),
    "patterns/grid-hexagon-rows-offset/gridhexagonrowsoffset.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.0979,0.7579]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.455,0.2579]"]),
    ]),
    "patterns/grid-hexagon-scatter/gridhexagonscatter.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.455,0.5436]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.3836,0.5436]"]),
    ]),
    "patterns/grid-hexagon-columns-wide/gridhexagoncolumnswide.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.8836,0.4007]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8121,0.7579]"]),
    ]),
    "patterns/grid-hexagon-chains/gridhexagonchains.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.7407,0.3293]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.0979,0.4007]"]),
    ]),
    "patterns/grid-hexagon-bands/gridhexagonbands.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.5979,0.9007]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.3121,0.115]"]),
    ]),
    "patterns/grid-hexagon-sparse/gridhexagonsparse.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.3121,0.3293]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.3121,0.2579]"]),
    ]),
    "patterns/grid-hexagon-weave/gridhexagonweave.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.955,0.1864]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.1693,0.9007]"]),
    ]),
    "patterns/grid-hexagon-clusters/gridhexagonclusters.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.6693,0.4007]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.3121,0.4007]"]),
    ]),
    "patterns/grid-hexagon-braid/gridhexagonbraid.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.0979,0.615]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.1693,0.8293]"]),
    ]),
    "patterns/grid-hexagon-dots/gridhexagondots.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.7185,0.3805]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.5185,0.1305]"]),
    ]),
    "patterns/grid-hexagon-rosettes/gridhexagonrosettes.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.1185,0.8305]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.9685,0.1305]"]),
    ]),
    "patterns/grid-hexagon-islands/gridhexagonislands.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.0685,0.8305]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.6685,0.2305]"]),
    ]),
    "patterns/grid-hexagon-ripples/gridhexagonripples.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.2185,0.0805]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.1185,0.6305]"]),
    ]),
    "patterns/grid-hexagon-slats/gridhexagonslats.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.2685,0.6805]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.8185,0.4305]"]),
    ]),
    "patterns/grid-hexagon-pairs/gridhexagonpairs.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.5685,0.5305]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.2185,0.6805]"]),
    ]),
    "patterns/grid-hexagon-rows-double/gridhexagonrowsdouble.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.1185,0.7305]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.9185,0.7805]"]),
    ]),
    "patterns/grid-hexagon-rows-wide/gridhexagonrowswide.scad": ("flat", [
        ("default", []),
        ("small", ["grid=6", "shift=[0.2685,0.9305]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.9185,0.9305]"]),
    ]),
    "patterns/flagstone-square/flagstonesquare.scad": ("flat", [
        ("default", []),
        ("big-flagstones", ["rotation=20", "shrink=0.7"]),
        ("22.5deg", ["rotation=22.5", "shrink=0.6"]),
        ("big-twists", ["rotation=45", "shrink=0.4"]),
        ("rectangles", ["aspect=1.5"]),
    ]),
    "patterns/rigid-flagstone-square/rigidflagstonesquare.scad": ("flat", [
        ("default", []),
        ("big-flagstones", ["rotation=20", "shrink=0.7"]),
        ("big-twists", ["rotation=45", "shrink=0.4"]),
        ("7x7", ["tiles=7"]),
        ("rectangles", ["aspect=1.5"]),
    ]),
    "patterns/rigid-triangle-hexagon/rigidtrianglehexagon.scad": ("flat", [
        ("default", []),
        ("small", ["cellsize=40", "shift=[0.4583,0.25]"]),
        ("big", ["cellsize=56", "shift=[0.9028,0.3472]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.875,0.625]"]),
    ]),
    "patterns/rigid-square-triangle-hexagon/rigidsquaretrianglehexagon.scad": ("flat", [
        ("default", []),
        ("small", ["cellsize=36", "shift=[0.2083,0.9167]"]),
        ("big", ["cellsize=56", "shift=[0.3889,0.5278]"]),
        ("200mm", ["sheetwidth=200", "sheetheight=200", "shift=[0.25,0.7917]"]),
    ]),
    "patterns/rigid-square-rows/rigidsquarerows.scad": ("flat", [
        ("default", []),
        ("big", ["cellsize=48", "shift=[0.4583,0.2917]"]),
        ("150mm", ["sheetwidth=150", "sheetheight=150", "shift=[0.3333,0.5278]"]),
    ]),
    "patterns/flagstone-hexagon/flagstonehexagon.scad": ("flat", [
        ("default", []),
        ("big-flagstones", ["rotation=20", "shrink=0.8"]),
        ("25deg", ["rotation=25", "shrink=0.7"]),
        ("big-twists", ["rotation=40", "shrink=0.4"]),
    ]),
    "patterns/flagstone-octagon/flagstoneoctagon.scad": ("flat", [
        ("default", []),
        ("big-flagstones", ["rotation=15", "shrink=0.8"]),
        ("30deg", ["rotation=30", "shrink=0.5"]),
    ]),
    "patterns/flagstone-dodecagon/flagstonedodecagon.scad": ("flat", [
        ("default", []),
        ("big-flagstones", ["rotation=5", "shrink=0.85"]),
        ("25deg", ["rotation=25", "shrink=0.6"]),
    ]),
    # modular units: also checked against their folding sequence (tools/modular_info.py)
    "modular/sonobe/sonobe.scad": ("flat", [
        ("default", []),
        ("60mm", ["side=60"]),
    ]),
    "modular/pyramid-unit/pyramidunit.scad": ("flat", [
        ("90deg", ["apexangle=90"]),
        ("120deg", ["apexangle=120"]),
        ("72deg", ["apexangle=72"]),
        ("60deg", ["apexangle=60"]),
        ("100deg-30mm", ["apexangle=100", "edge=30"]),
        ("120-90", ["apexangle=120", "apexangle2=90"]),
        ("120-72", ["apexangle=120", "apexangle2=72"]),
        ("72-60", ["apexangle=72", "apexangle2=60"]),
        ("90-45", ["apexangle=90", "apexangle2=45"]),
    ]),
}


def sequence_check(scad, defines):
    """For a modular unit: the creases its folding sequence makes must be the
    file's, mountains and valleys included. Returns a list of problems."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import foldseq
    import verify_creases as vc
    from modular_info import MODULES
    folder = os.path.basename(os.path.dirname(scad))
    sheet, creases, _ = vc.run_openscad(os.path.join(ROOT, scad), defines)
    try:
        seq = MODULES[folder]["sequence"](sheet["params"])
    except ValueError as err:
        return [f"folding sequence: {err}"]
    return [f"folding sequence: {d}" for d in foldseq.same_pattern(seq.creases(), creases)]


def run(scad, kind, name, defines, png, layers):
    D = [x for d in defines for x in ("-D", d)]
    cmd = [sys.executable, os.path.join(ROOT, "tools", "verify_creases.py"), scad, "--solve"] + D
    if png:
        cmd += ["--png", png, "--dpi", "70"]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    ok = r.returncode == 0
    lines = r.stdout.strip().splitlines()
    warn = [l.strip() for l in lines if "WARNING" in l or l.strip().startswith("solver: NO")]
    summary = next((l.strip() for l in lines if l.strip().startswith("folds flat")), "")
    layer = ""
    if any(l.strip().startswith("PASS (3D pattern)") for l in lines):
        summary = "3D shape"
        layer = "not meant to press flat: layers not checked"
    elif ok and layers:
        budget = ["--budget", "20000"] if kind == "3d" else []
        lr = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "layers.py"), scad] + D + budget,
                            capture_output=True, text=True, cwd=ROOT)
        out = (lr.stdout.strip().splitlines() or ["?"])[-1].strip()
        stacks = out.startswith("a stacking order exists")
        layer = "layers stack" if stacks else ("layers can't stack" if out.startswith("no stacking") else "layers undecided")
        if kind == "flat" and not stacks:
            ok = False
            warn.append(out)
        elif kind == "3d":
            layer += " (3D pattern)"
    if ok and scad.startswith("modular/"):
        problems = sequence_check(scad, defines)
        if problems:
            ok = False
            warn += problems
        else:
            layer += ", sequence matches"
    print(f"{'PASS' if ok else 'FAIL'}  {os.path.basename(scad):30s} {name:15s} {summary:24s} {layer}", flush=True)
    for w in warn:
        print(f"      {w}")
    if r.returncode != 0:
        print("\n".join("      " + l for l in (lines + r.stderr.splitlines())[-12:]))
    return ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    png_dir = None
    if "--png" in sys.argv:
        png_dir = sys.argv[sys.argv.index("--png") + 1]
        args = [a for a in args if a != png_dir]
        os.makedirs(png_dir, exist_ok=True)
    layers = "--no-layers" not in sys.argv
    failed = 0
    for scad, (kind, variations) in VARIATIONS.items():
        if args and not any(a in scad for a in args):
            continue
        base = os.path.basename(scad)[:-5]
        for name, defines in variations:
            png = os.path.join(png_dir, f"{base}-{name}.png") if png_dir else None
            failed += not run(scad, kind, name, defines, png, layers)
    print("all passed" if not failed else f"{failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
