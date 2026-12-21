# Glór na Sí | K1.2 Faceplate

[KiCad project](kicad/Glor-na-Si.kicad_pro) · [A4 fit proof](Fit-Proof.pdf) · [Review archive](Glor-na-Si-Faceplate-Review.zip)

**Bare board. Check a sample before batch production.** The K1 entrance stone can extend P01. The opening above it accepts light for an optional rear sensor. Every feature in v0.9.0 works on the Simple Touch 2 with nothing soldered to the plate. Leave all four wire pads disconnected for normal use. Light sensor support is in development. Firmware v0.9.0 does not read the sensor.

| Front | Rear as seen from behind |
| --- | --- |
| [![Front](svg/Glor-na-Si-Front.svg)](svg/Glor-na-Si-Front.svg) | [![Rear](svg/Glor-na-Si-Rear.svg)](svg/Glor-na-Si-Rear.svg) |

## What Changed in K1.2

The spirals around In and Out are gold on both faces. The three mounting holes stay plain. Extra copper under the black mask covers the open areas for a more even finish. Total copper coverage is about 55% on the front and 51% on the rear.

The additional copper consists of fixed, electrically isolated polygons. The nearest new copper on the front is 8.18 mm from the entrance stone. On the rear it stays 1.95 mm from the P01 connection and clear of the sensor circuit. Check for missed touches and false triggers on a sample, both with and without P01 wired.

## What to Check

1. Print the proof at 100% and measure the 50 mm bar. Compare the 80.90 × 68.00 mm outline with the original. Check the estimated 1.60 mm thickness, both lower Ø3 mm holes and the three mounts. Check the jack nuts and knob caps against the guides on User.3. Try both faders through their full travel. The four fader bolt holes are omitted.
2. Check rear metal against the MPR121, screws and other hardware. The estimated 2 mm gap needs measuring at the sensor, cable route and solder joints. Allow for insulation and board flex. Keep the disconnect outside that gap.
3. Ask the supplier to review the internal routing, sensor pads, fine lettering, mask registration and copper setbacks against [JLCPCB capabilities](https://jlcpcb.com/capabilities/pcb-capabilities). Ask for the factory order number to be left off both faces. Check a sample for solderability, alignment, illumination, unwanted touches and shorts before ordering a batch.

## Layers and Drilling

Open the project with its local K1 libraries. The [board](kicad/Glor-na-Si.kicad_pcb) uses black solder mask and ENIG on both faces. F.Mask and B.Mask expose selected copper. The other carvings stay under the mask. Neither side uses silkscreen. User.2 records the open DXF contours and User.3 shows assumed hardware sizes.

The [review plots](review-gerbers/) are in board coordinates. Do not mirror them or upload the whole review archive to a fabricator. Edge.Cuts defines the perimeter and 14 unplated openings. Include the PTH drill file for the single 0.25 mm plated via in a 0.60 mm land. It runs from the centre of a spiral to the P01 track on the back.

## Optional Wiring

The [schematic](kicad/Glor-na-Si.kicad_sch) marks parts as unpopulated. The rear J1 diamonds read **3V3, OUT, GND, P01** from left to right. P01 can be wired on its own. It shares the existing electrode and cannot distinguish a touch on the stone from one on the original pad. Keep the wire short and verify sensitivity. Disconnect power before removing the plate.

U1 is a reverse-mounted [Broadcom APDS-9006-020](https://docs.broadcom.com/doc/AV02-0053EN#page=10). Viewed from the rear, pin 1 is upper left. Pin 1 is OUT, pins 2 and 3 share 3V3 and pin 4 is unconnected. U1 has no ground pin. The ground wire serves the 100 nF 0805 bypass capacitor C1 and the external load. The opening is 2.00 × 1.89 mm with 0.50 mm corner radii. Its centre is 40.45 mm right and 55.20 mm down from the front outline origin. **The solder lands are custom.** Each is 0.60 × 0.80 mm and starts 0.30 mm from the cut. Check terminal overlap and cutter tolerance on a sample.

For a bench trial, put the 10 kΩ load and 1 µF capacitor in parallel from OUT to ground on the instrument side of the removable lead. Confirm the spare ADC input and existing sync wiring first. The faceplate has no load resistor or automatic sensor detection. There are no paste plots for the bare board.

## Checks and Regeneration

KiCad 10.0.8 reported zero ERC and DRC violations, unconnected items or schematic parity issues. The plotted clearance is about 0.28 mm to the nearest routed edge and 0.30 mm at the roof box. Distinct copper and mask regions are at least 0.15 mm apart. KLayout checked opposing edges on all four plots at 0.102 mm width, 0.102 mm copper spacing and 0.13 mm black mask spacing. Four shared corners where tracks meet their own pads have zero separation by design. A second check erodes each region and its inverse to detect narrow necks. These checks cover nominal artwork, not fabrication tolerances. The plots round the tips and widen ten small counters in the back lettering. The drill reader flags KiCad’s G90 after the header but reads and verifies the single plated hit.

The [SVG masters](svg/) supply the artwork and wiring. The [original drawings](artwork/Sources/) supply the template and hardware guides. The generator trims the artwork for clearance. The two K1-Fill SVG files use KiCad board coordinates. Both faces are drawn from the front. Refilling zones in KiCad leaves these fixed polygons in place. If you move any artwork or wiring, check the fill again before plotting. Use the actual plots for fabrication review.

Run from this directory in a disposable copy with a Python 3.13 virtual environment and KiCad 10.0.8.

```sh
python -m pip install numpy==2.5.5 shapely==2.2.0 svgpathtools==1.8.0 gerbonara==1.6.3 klayout==0.30.14
python artwork/rebuild.py
cp -R artwork/Review/. kicad/
kicad-cli sch erc --exit-code-violations -o erc.txt kicad/Glor-na-Si.kicad_sch
kicad-cli pcb drc --all-track-errors --schematic-parity --exit-code-violations -o drc.txt kicad/Glor-na-Si.kicad_pcb
kicad-cli pcb export gerbers --no-protel-ext --layers F.Cu,B.Cu,F.Mask,B.Mask,Edge.Cuts -o review-gerbers/ kicad/Glor-na-Si.kicad_pcb
kicad-cli pcb export drill --format excellon --excellon-separate-th --excellon-units mm -o review-gerbers/ kicad/Glor-na-Si.kicad_pcb
python artwork/check_plots.py
```

The generator writes the PCB and local footprints only. Keep the schematic, project and library tables together. The empty NPTH drill export can be omitted. Regenerate the proof and archive separately after design changes.

The mechanical reference is the [Synthux AudreyTouch faceplate DXF](https://github.com/Synthux-Academy/AudreyTouch/tree/main/Faceplate) (Git blob `f7dd7a78aea73a8ba9b26765dbe5d6fd60aa160a`). The two lower arcs in that drawing are open, so their final diameters need a physical measurement. The upstream project’s [MIT licence and copyright notice](AudreyTouch-LICENSE.txt) are included.
