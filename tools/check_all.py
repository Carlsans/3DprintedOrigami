#!/usr/bin/env python3
"""Verify every tessellation and every listed variation, and redraw the diagrams.

    python3 tools/check_all.py              # everything
    python3 tools/check_all.py miuraori     # only files whose name contains "miuraori"
    python3 tools/check_all.py --no-png     # skip drawing

Each variation is a set of OpenSCAD -D overrides. Use plain values, not
expressions naming the pattern's variables: OpenSCAD applies -D inside the
used library files too, where those variables don't exist.
The first variation of each file is its default (no overrides) and is drawn to
crease_patterns/<file>.png; the others go to
crease_patterns/variations/<file>-<name>.png.
Runs with --solve, so every pattern is also checked by the mountain/valley solver.
Exit status 1 if anything fails.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

VARIATIONS = {
    "miuraori.scad": [
        ("default", []),
        ("steep", ["zigzagangle=35", "columns=9", "rows=7"]),
        ("fine", ["columns=14", "rows=12", "zigzagangle=15"]),
    ],
    "yoshimura.scad": [
        ("default", []),
        ("equilateral", ["columns=5", "rows=round(150/(30*sqrt(3)/2))"]),
        ("shallow", ["rows=16"]),
    ],
    "squaretwisttessellation.scad": [
        ("default", []),
        ("angle30", ["twistangle=30"]),
        ("3x3", ["twists=3", "twistangle=20"]),
        ("5x5-200mm", ["twists=5", "sheetwidth=200"]),
        ("narrow-pleats", ["pleatwidth=7.5", "twistangle=35"]),
    ],
    "hextwisttessellation.scad": [
        ("default", []),
        ("long-pleats", ["pleatlength=3"]),
        ("fine-grid", ["steps=4", "pleatlength=4"]),
        ("150mm", ["sheetwidth=150"]),
    ],
    "triangletwistspread.scad": [
        ("default", []),
        ("37.5deg", ["twistangle=37.5"]),
        ("strong", ["twistangle=45", "twistside=9"]),
        ("200mm", ["tileside=40", "sheetwidth=200", "twistside=14"]),
    ],
    "flagstonesquare.scad": [
        ("default", []),
        ("big-flagstones", ["rotation=15", "shrink=0.7"]),
        ("22.5deg", ["rotation=22.5", "shrink=0.6"]),
        ("big-twists", ["rotation=45", "shrink=0.4"]),
        ("rectangles", ["aspect=1.5"]),
    ],
    "flagstonehexagon.scad": [
        ("default", []),
        ("big-flagstones", ["rotation=10", "shrink=0.8"]),
        ("30deg", ["rotation=30", "shrink=0.5"]),
        ("big-twists", ["rotation=40", "shrink=0.4"]),
    ],
    "flagstoneoctagon.scad": [
        ("default", []),
        ("big-flagstones", ["rotation=8", "shrink=0.8"]),
        ("25deg", ["rotation=25", "shrink=0.5"]),
    ],
    "flagstonedodecagon.scad": [
        ("default", []),
        ("big-flagstones", ["rotation=5", "shrink=0.85"]),
        ("20deg", ["rotation=20", "shrink=0.7"]),
    ],
    "hypar.scad": [
        ("default", []),
        ("hexagonal", ["sides=6"]),
        ("octagonal", ["sides=8", "rings=10"]),
        ("fine", ["rings=12"]),
    ],
    "radialmiura.scad": [
        ("default", []),
        ("24-spokes", ["spokes=24", "growth=1.25"]),
        ("coarse", ["spokes=12", "growth=1.5", "amplitude=0.25"]),
    ],
    "arcmiura.scad": [
        ("default", []),
        ("reversed", ["angle1=35", "angle2=10"]),
        ("strong", ["angle1=5", "angle2=45", "rows=10"]),
    ],
    "zigzagmiura.scad": [
        ("default", []),
        ("double", ["rowangle=25", "columnangle=25"]),
        ("columns", ["rowangle=10", "columnangle=20"]),
    ],
    "kresling.scad": [
        ("default", []),
        ("8-sides", ["sides=8", "rows=6"]),
        ("strong-twist", ["shift=2.5"]),
        ("yoshimura", ["shift=12.5"]),
    ],
}


def run(scad, name, defines, png, dpi=110):
    cmd = [sys.executable, os.path.join(ROOT, "tools", "verify_creases.py"), scad, "--solve"]
    for d in defines:
        cmd += ["-D", d]
    if png:
        cmd += ["--png", png, "--dpi", str(dpi)]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    ok = r.returncode == 0
    lines = r.stdout.strip().splitlines()
    warn = [l.strip() for l in lines if "WARNING" in l or l.strip().startswith("solver: NO")]
    summary = next((l.strip() for l in lines if l.strip().startswith("folds flat")), "")
    print(f"{'PASS' if ok else 'FAIL'}  {scad:34s} {name:16s} {summary}")
    for w in warn:
        print(f"      {w}")
    if not ok:
        print("\n".join("      " + l for l in (lines + r.stderr.splitlines())[-12:]))
    return ok


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    draw = "--no-png" not in sys.argv
    os.makedirs(os.path.join(ROOT, "crease_patterns", "variations"), exist_ok=True)
    failed = 0
    for scad, variations in VARIATIONS.items():
        if args and not any(a in scad for a in args):
            continue
        base = scad[:-5]
        for k, (name, defines) in enumerate(variations):
            png = None
            if draw:
                png = os.path.join("crease_patterns", base + ".png") if k == 0 else \
                    os.path.join("crease_patterns", "variations", f"{base}-{name}.png")
            failed += not run(scad, name, defines, png, 110 if k == 0 else 60)
    print("all passed" if not failed else f"{failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
