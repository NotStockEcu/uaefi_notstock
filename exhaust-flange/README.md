# Exhaust flange from a gasket photo

`cad/out/flange.dxf` is the cutting contour (mm, layer CUT, closed polylines
with true arcs, circles), `cad/out/flange.png` the same with dimensions.

**Not released for cutting.** The scale comes from the photo only.

- `cad/inputs/gasket.jpg`: the photo. The tilt of the camera (about 9 deg)
  was taken out with the three equal ports and the equal bolt pitches.
- The caliper scale in the photo lies above the gasket, by an unknown height.
  It gives a port pitch of 92 to 94.5 mm; 93.0 is used until it is measured.
- Hole R1 was under the caliper jaw: its place is fitted to the visible bottom
  of the hole and to the edge of the ear, its diameter is assumed.

## Regenerate

With the measured port pitch (needs `ezdxf`, `matplotlib`):

    python exhaust-flange/cad/gen_flange.py --pitch 93.0

Everything scales with the pitch. The shape itself is in `PAR` in
`cad/flange_geom.py`, in units where the pitch is 94.
