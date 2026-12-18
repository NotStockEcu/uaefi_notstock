# Working in this repository

## The owner

- Answer in Czech: short, technical, no flattery, no em dashes.
- When something cannot be checked from here, ask for a photo or a log.
- No model names in commits, PRs or code. No car makers' logos.
- Files for the owner: single files (a `.bin` for Wi-Fi, STL, pictures);
  the phone cannot unzip. A zip only as an extra, `FLASH.txt` in it with
  CRLF line ends.

## Nothing lives outside git

The cloud container is thrown away when the session sits idle: the
scratchpad, installed tools and every file not pushed are gone. So:

- Everything that is part of the work goes into the repository and is
  pushed when it is made, not at the end: sources, and what is built from
  them for the owner.
  - Firmware releases: `dash/<project>/release/fwN/` (the bins and
    `FLASH.txt`, `git add -f`).
  - 3D housings: `cad/out/` (STL and STEP).
  - Boards: `fab/` and `docs/` (gen_fab.py).
  - Files the owner sends (a 3MF to build on, a vendor STEP, a
    datasheet): into the project's `cad/inputs/` or `docs/`, at once.
- Experiments that led nowhere need not be kept.
- The scratchpad is for scratch only.

## Tools

`tools/cloud-setup.sh` installs what a fresh container lacks: ESP-IDF 5.5
(`/root/esp/esp-idf`), LVGL 8.4.0 (`/root/esp/comps/lvgl`), KiCad 7 with
pcbnew, Freerouting (`/root/esp/freerouting.jar`), trimesh, manifold3d,
OCP. It skips what is there; run it when `idf.py` or `kicad-cli` is
missing.

- ESP32 gauges: `. /root/esp/idfenv.sh`, then in the project
  `idf.py -DEXTRA_COMPONENT_DIRS=/root/esp/comps -B build build`.
- Round gauge simulator: `dash/notstock-round/tools/sim`,
  `make LVGL_DIR=/root/esp/comps/lvgl`.
- CAN boards: `dash/notstock-can185/README.md` ("Regenerate"),
  Freerouting jar as above.

## The gauges

- **1.85" (ESP32-S3-Touch-LCD-1.85):**
  - Flash layout: the updater (`dash/notstock-updater185`) in factory at
    0x20000, the gauge in ota_0 at 0x200000.
  - Wi-Fi update: AP NOTSTOCK-185, password notstock, http://192.168.4.1.
  - Current firmware: fw17 (`dash/notstock-round-lcd185/release/fw17`).
- **1.75" AMOLED:** the same layout (`dash/notstock-updater175`), AP
  NOTSTOCK-175.
- **The owner's COM ports:** COM3 2.1", COM7 AMOLED 1.75, COM9 A4 1.32,
  COM13 / COM14 1.85.

## Boards: before any order

- No via in a solder pad (JLC, 2026-12-18: on ECU 4 rev b the solder ran
  down them, 224 weak joints). Run
  `python3 notstock-ecu4/tools/via_in_pad.py <board>.kicad_pcb` (in the
  notstock_work repository) on every board before its factory files are
  made: it must find 0. KiCad's DRC does not see it (the via and the pad
  are one net). Fix with `notstock-ecu4/tools/via_out.py`, then route what
  it took off, DRC 0 / 0 / 0, parity 0. The big thermal pads (vias meant)
  and the Hellen-One modules' pads (their own boards in the merge) are left
  out.
- The routers (`grid_route.py`, `route_pcb.py`) keep vias out of SMD pads
  since then; a new router or a copied project must do the same.

## Reminders for the owner

- **ECU 4 rev b boards (JLC order SMT026121165602, 5 pcs, made
  2026-12-18):** when the owner says the boards arrived, remind him at once
  to rework the joints with a via in the pad before powering up, in the
  order of the map `notstock-ecu4/docs/jlc/prepajeni_rev_b.png` (in the
  notstock_work repository; red first: the 5 V buck U420 FB/SS/GND, R423,
  C428, U2, U3, the fuses; power it the first time from a current-limited
  supply and measure 5 V and 3.3 V), and send him that picture.
