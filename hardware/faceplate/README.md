# Glór na Sí Faceplate

[Download the complete review ZIP](https://raw.githubusercontent.com/squarewave-studio/glor-na-si/main/hardware/faceplate/Glor-na-Si-Faceplate-Review.zip) · [Print the 1:1 fit proof](Fit-Proof.pdf)

**Hold the order until the physical checks below are complete.** This is the Simple Touch 2 design shown in the online manual. It has three mounting holes, two continuous fader surrounds and gold on both faces. The four holes at the ends of the faders are omitted.

On both Source and Listen, the sunrise marks the outside, the slot follows the passage and the mound marks the chamber.

| Front | Rear |
| --- | --- |
| [![Front of the faceplate](svg/Glor-na-Si-Front.svg)](svg/Glor-na-Si-Front.svg) | [![Rear with the Newgrange entrance](svg/Glor-na-Si-Rear.svg)](svg/Glor-na-Si-Rear.svg) |

## What to Open

- Open [Glor-na-Si.kicad_pro](kicad/Glor-na-Si.kicad_pro) in KiCad, then open the [PCB](kicad/Glor-na-Si.kicad_pcb). This is a mechanical plate. The schematic only identifies the project.
- The [front](svg/Glor-na-Si-Front.svg) and [rear](svg/Glor-na-Si-Rear.svg) SVGs show the plotted layers as viewed from each side. All lettering is outlined. The rear view has already been flipped for reading.
- The [Gerbers](review-gerbers/) are for supplier review. Use the plots as supplied without mirroring. The ZIP also contains source files, so keep it out of the fabricator’s automatic upload tool.

## Before Ordering

1. Print the A4 proof at 100% and check the 50 mm scale. Compare the outline, slots and holes with the blank. The nominal outline is 80.90 × 68.00 mm. The 1.60 mm thickness and both Ø3.0 mm lower holes are estimates. Check all three mounts and the edge distance of the lower pair.
2. Check that the plate sits flat, both sliders travel freely and no screw needs access at either end. Measure the widest knob cap and the jack nuts across the corners. The guides on User.3 assume 10 mm caps and 9.5 mm nuts. Check the spiral turns, centre triangles and In/Out labels.
3. Check that the exposed rear gold clears the electronics, spacers and fasteners. Verify insulation and touch response on a fitted sample before a production run.
4. Confirm the router limits, copper setbacks, solder mask registration and minimum line and gap with the supplier. Check the carving contrast and small lettering on a physical sample. After any changes, export and check fresh plots from the approved PCB.

## Layer Notes

The board uses black solder mask and an ENIG finish on both sides. Copper under the mask forms the darker carving. F.Mask and B.Mask expose the gold details. There is no silkscreen artwork. Edge.Cuts defines the perimeter and 13 unplated openings, including the two slots. There is no separate drill file. User.2 and User.3 are reference layers only.

KiCad 10.0.8 reported zero DRC and ERC violations. Both mask plots sit entirely over copper. The closest copper is about 0.28 mm from a routed edge and the closest mask opening is about 0.30 mm away. No separate regions on any one copper or mask plot were less than 0.15 mm apart. A 0.15 mm detail check flagged narrow tips and recesses within shapes, including lettering and markers. The supplier still needs to check those features.

## Rebuild From the Original Artwork

The [source SVGs](artwork/Sources/) retain the original template openings and ink layer names. The conversion script closes the four fader ends, adds the hidden `fader-icons` layer to front copper and mask and assigns the rear artwork to copper and mask. The icons only appear with `--plain-ends`. Use the [finished SVGs](svg/) for comparison with the board.

Run these commands from this folder in a disposable copy with Python 3.13 and a virtual environment.

```sh
python -m pip install numpy==2.5.5 shapely==2.2.0 svgpathtools==1.8.0
python artwork/rebuild.py --rear-gold --plain-ends
```

The output is `artwork/Review/Fader-Study/Glor-na-Si.kicad_pcb`. Both flags are required to reproduce the included board. The script overwrites its output and leaves the project in `kicad/`, the proof and the plots untouched.

The mechanical reference is the [Synthux AudreyTouch faceplate DXF](https://github.com/Synthux-Academy/AudreyTouch/tree/main/Faceplate) (Git blob `f7dd7a78aea73a8ba9b26765dbe5d6fd60aa160a`). The two lower arcs in that drawing are open, so their final diameters need a physical measurement. The upstream project’s [MIT licence and copyright notice](AudreyTouch-LICENSE.txt) are included.
