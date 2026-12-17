# Archive

The first versions, cut from full square and triangle grids
(`lib/base_grids.scad`), kept for reference. They are replaced by the
following patterns:

| Archived | Replaced by | Why |
|---|---|---|
| `herringbones.scad` | `patterns/herringbone/` | same pattern; the new file lists each crease with its mountain/valley, so it can be checked and has a folding guide |
| `waterbomb.scad` | `patterns/waterbomb/` | an early test (a square grid with one X); the new file is the full waterbomb tessellation |
| `triangletwist.scad` | `patterns/triangle-twist/` | a triangle twist on a 60° grid has its pleats at 30°, and the layer check shows a triangle twist needs 60° or more to fold flat |
| `triangletwisttessellation.scad` | `patterns/triangle-twist-tessellation/` | same 30° limit, for every twist |

`stl/` has the old test prints.
