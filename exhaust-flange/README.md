# Exhaust flange Z20LET, from a gasket photo

`cad/out/Z20LET.dxf` is the cutting contour (mm, layer CUT, closed polylines
with true arcs, circles), `cad/out/Z20LET.png` the same with dimensions; the
gasket is dashed there. `cad/out/Z20LET-A4.pdf` is the 1:1 paper check on two
A4 sheets, with 100 mm bars to check the printer.

**Not released for cutting.** The scale comes from the photo only.

- The plate is full, without the gasket's cut-outs between the bolts, with
  at least 6 mm of metal around every hole. Ten equal holes, four equal ports.
  The EGR extension of the gasket's long slot stays solid.
- `cad/inputs/gasket.jpg`: the photo. The tilt of the camera (about 9 deg)
  was taken out with the three equal ports and the equal bolt pitches.
- The caliper scale in the photo lies above the gasket, by an unknown height.
  It gives a port pitch of 92 to 94.5 mm; 93.0 is used until it is measured.
- Paper check of the first print: L1 to L4, R2 and R3 fit, so the pitch of 93.0
  holds. R0, R1, L0 and R4 do not: the ends of the gasket were bent off the
  table in the photo.
- Corrected to distances measured on the gasket: R1 to R2 and R0 to R1 94.0 mm,
  L0 to L1 about 61.5 mm.
- R4 is an estimate (its end was lifted in the photo too): to be measured from
  R3 and L4.

## Regenerate

With the measured port pitch (needs `ezdxf`, `matplotlib`):

    python exhaust-flange/cad/gen_flange.py --pitch 93.0 --hole 10.8 --wall 6.0

The pattern scales with the pitch, the hole diameter and the wall do not. The
pattern itself is in `PAR` in `cad/flange_geom.py`, in units where the pitch
is 94.
