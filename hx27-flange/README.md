# HX27 downpipe flange

The flange on the turbine outlet, for a 3" tube (76.2 mm outside) pressed to an
oval. In `cad/out/`: `HX27-downpipe.dxf` is the cutting contour (mm, layer CUT),
`HX27-downpipe.png` the drawing, `HX27-downpipe-photo.jpg` the contour over the
three merged photos, `HX27-downpipe-A4.pdf` the 1:1 paper check.

**Verified on paper:** the owner laid the 1:1 print on the turbine housing and it
fits. The DXF has the same contour as that print.

- `cad/inputs/view1..3.jpg`: the photos. The three views were matched on the
  texture of the machined face (0.5 px rms) and rectified together. The scale is
  the caliper's in the photos, taken as 3.5 mm above the face; good to about 1 %.
- The opening keeps the circumference of the tube: 45 mm wide, 94 mm long, and
  0.3 mm of clearance per side. It lies between bolts B and D and clears the
  wastegate flap (16.5 mm radius, turning about the shaft at y = 25).
- The left edge is cut back to x = -53: the wastegate rod moves in the notch of
  the casting there.
- Four 9 mm holes for the M8 threads in the housing.

## Regenerate

    python hx27-flange/cad/gen_hx27.py --od 76.2 --width 45 --gap 0.3 --hole 9.0 --scale 1.0

`--scale` is the measured distance divided by the drawn one. The line and arc
code is shared with `exhaust-flange/cad/flange_geom.py`.
