# Exhaust flange C20LET, from a gasket photo

`cad/out/C20LET.dxf` is the cutting contour (mm, layer CUT, closed polylines
with true arcs, circles), `cad/out/C20LET.png` the same with dimensions; the
gasket is dashed there. `cad/out/C20LET-A4.pdf` is the 1:1 paper check on two
A4 sheets, with 100 mm bars to check the printer.

**Not released for cutting.** The scale comes from the photo only.

- The plate is full, without the gasket's cut-outs between the bolts, with
  at least 6 mm of metal around every hole. Ten equal holes, four equal ports.
  The EGR extension of the gasket's long slot stays solid.
- `cad/inputs/gasket.jpg`: the photo. The tilt of the camera (about 9 deg)
  was taken out with the three equal ports and the equal bolt pitches.
- The caliper scale in the photo lies above the gasket, by an unknown height.
  It gives a port pitch of 92 to 94.5 mm; 93.0 is used until it is measured.
- Hole R1 was under the caliper jaw: its place is fitted to the visible bottom
  of the hole and to the edge of the ear.

## Regenerate

With the measured port pitch (needs `ezdxf`, `matplotlib`):

    python exhaust-flange/cad/gen_flange.py --pitch 93.0 --hole 10.8 --wall 6.0

The pattern scales with the pitch, the hole diameter and the wall do not. The
pattern itself is in `PAR` in `cad/flange_geom.py`, in units where the pitch
is 94.
