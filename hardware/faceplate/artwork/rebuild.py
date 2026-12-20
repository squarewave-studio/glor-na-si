"""Rebuild the local artwork review board from the two outlined SVG masters."""

import sys
import xml.etree.ElementTree as E
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import numpy as np
from shapely import LineString, Point, Polygon, get_parts, make_valid, unary_union
from shapely.affinity import affine_transform
from shapely.geometry.polygon import orient
from svgpathtools import parse_path
from svgpathtools.parser import parse_transform

base = Path(__file__).resolve().parent
src = base / "Sources"


def read(n):
    return E.parse(src / ("Glor-na-Si-" + n + ".svg")).getroot()


get = lambda g, k: g.find(f'.//*[@id="{k}"]')


def xy(p):
    return np.array(
        [
            (z.real, z.imag)
            for z in [
                s.point(i / n)
                for s in p
                for n in [1 if type(s).__name__ == "Line" else 36]
                for i in range(n)
            ]
            + [p.end]
        ]
    )


def unpack(g, m=None, parent="", f="black", sw=0):
    if m is None:
        m = np.eye(3)
    m = m @ parse_transform(g.get("transform", ""))
    f = g.get("fill", f)
    sw = float(g.get("stroke-width", sw))
    if g.get("id"):
        parent = g.get("id")
    if len(g):
        for j, e in enumerate(g):
            yield from unpack(e, m, parent + "-" + str(j), f, sw)
        return
    if g.tag.endswith("circle"):
        x, y, r = [float(g.get(attr)) for attr in ["cx", "cy", "r"]]
        obj = Point(x, y).buffer(r + sw / 2, quad_segs=96)
        if f == "none":
            obj = obj.difference(Point(x, y).buffer(r - sw / 2, quad_segs=96))
    elif g.tag.endswith("path"):
        obj = Polygon()
        for p in parse_path(g.get("d")).continuous_subpaths():
            pts = xy(p)
            if f != "none" and len(pts) > 2:
                obj = obj.symmetric_difference(make_valid(Polygon(pts)))
            if sw:
                obj = obj.union(LineString(pts).buffer(sw / 2))
    elif g.tag.endswith(("title", "desc")):
        return
    else:
        raise ValueError(g.tag)
    yield parent, affine_transform(obj, [*m[0, :2], *m[1, :2], *m[:2, 2]])


front = read("Front")
rear = read("Reverse-Ink-Only")


def uid(key):
    return str(uuid5(NAMESPACE_URL, "glor-na-si/plate/" + key))


def fracture(p):
    """Cut each void back to the nearest earlier boundary along a horizontal ray."""
    p = orient(p)
    out = list(p.exterior.coords)[:-1]
    for ring in sorted(p.interiors, key=lambda r: r.bounds[0]):
        hole = list(ring.coords)[:-1]
        i = min(range(len(hole)), key=hole.__getitem__)
        x, y = hole[i]
        candidates = []
        for j, ((xa, ya), (xb, yb)) in enumerate(zip(out, out[1:] + out[:1])):
            if (ya > y) != (yb > y):
                hit = xa + (xb - xa) * (y - ya) / (yb - ya)
                if hit <= x:
                    candidates.append((hit, j))
        hit, j = max(candidates)
        out[j + 1 : j + 1] = [(hit, y)] + hole[i:] + hole[: i + 1] + [(hit, y)]
    assert abs(Polygon(out).area - p.area) < 0.00001
    return out


def pos(p):
    return f"{p[0] + 108:.6f} {p[1] + 70:.6f}"


# Centres from the open template contours. Diameter estimated from the photo only.
LOWER_CENTRES = ((13.1798, 65.5671), (67.4492, 65.5671))
LOWER_DIAMETER = 3.0
FADER_ENDS = {5, 6, 15, 16}


def end_caps():
    # Complete the round ends at the original radii when there is no fastener.
    for x in (5.078, 75.769):
        for r in (2.68, 3.36):
            for y, sign in ((36.99, -1), (58.97, 1)):
                theta = np.linspace(-0.685, 0.685, 56)
                pts = list(zip(x + r * np.sin(theta), y + sign * r * np.cos(theta)))
                yield LineString(pts).buffer(0.13)


def build(separate=False, rear_gold=False, plain_ends=False):
    path = base / "Glor-na-Si.kicad_pcb"
    if separate:
        path = base / "Review" / "Ink-Separations.kicad_pcb"
    if rear_gold:
        path = base / "Review" / "Rear-ENIG-Study" / path.name
        path.parent.mkdir(parents=True, exist_ok=True)
    if plain_ends:
        path = base / "Review" / "Fader-Study" / path.name
        path.parent.mkdir(parents=True, exist_ok=True)
    shapes = []
    groups = defaultdict(list)

    def shape(geom, layer, group, width=0, fill="yes"):
        ident = uid(group + str(len(groups[group])))
        groups[group].append(ident)
        shapes.append(
            f'({geom} (stroke (width {width}) (type solid)) (fill {fill}) (layer "{layer}") (uuid "{ident}"))'
        )

    def poly(pts, layer, group, width=0, fill="yes"):
        coords = [pos(p) for p in pts]
        pairs = " ".join(
            f"(xy {v})" for i, v in enumerate(coords) if v != coords[i - 1]
        )
        shape(f"gr_poly (pts {pairs})", layer, group, width, fill)

    def circle(x, y, r, layer, group):
        shape(
            f"gr_circle (center {pos((x, y))}) (end {pos((x + r, y))})",
            layer,
            group,
            0.05,
            "no",
        )

    mech = get(front, "mechanical-A1")
    assert [e.get("d") for e in mech] == [
        e.get("d") for e in get(rear, "mechanical-A1")
    ]
    routes = []
    for i, e in enumerate(mech):
        if plain_ends and i in FADER_ENDS:
            continue
        curve = parse_path(e.get("d"))
        if i in (1, 2):
            assert not curve.isclosed()
            pts = list(LineString(xy(curve)).simplify(0.003).coords)
            for a, b in pairwise(pts):
                ident = uid("ref" + str(len(groups["Open DXF references"])))
                groups["Open DXF references"].append(ident)
                shapes.append(
                    f'(gr_line (start {pos(a)}) (end {pos(b)}) (stroke (width 0.05) (type solid)) (layer "User.2") (uuid "{ident}"))'
                )
            continue
        assert curve.isclosed()
        p = Polygon(xy(curve)).simplify(0.002)
        if i in (3, 4, 8, 9, 10, 11, 12, 13, 14):
            a, b, c, d = p.bounds
            x, y, r = (a + c) / 2, (b + d) / 2, (c - a) / 2
            disk = Point(x, y).buffer(r, quad_segs=160)
            assert p.hausdorff_distance(disk) < 0.012
            circle(x, y, r, "Edge.Cuts", "Template routes")
            p = disk
        else:
            poly(
                list(p.exterior.coords)[:-1], "Edge.Cuts", "Template routes", 0.05, "no"
            )
        routes.append(p)
    for x, y in LOWER_CENTRES:
        circle(
            x, y, LOWER_DIAMETER / 2, "Edge.Cuts", "Lower bolt holes - verify diameter"
        )
        routes.append(Point(x, y).buffer(LOWER_DIAMETER / 2, quad_segs=160))
    plate = routes[0].difference(unary_union(routes[1:]))
    assert plate.is_valid and len(plate.interiors) == (13 if plain_ends else 17)
    for e in get(front, "hardware-study"):
        circle(
            *[float(e.get(k)) for k in ("cx", "cy", "r")],
            "User.3",
            "Unmeasured hardware envelopes",
        )
    safe = plate.buffer(-0.28, quad_segs=24)
    safeink = plate.buffer(-0.18, quad_segs=24)
    layers = defaultdict(list)

    def draw(group, objs, targets, clip):
        raw = unary_union(objs)
        trimmed = raw.intersection(clip)
        # Round only the cropped carving tips. Leave lettering and controls as drawn.
        if group in ("Front shoulder", "Front threshold", "Rear shoulder"):
            band = clip.difference(clip.buffer(-0.21))
            trimmed = trimmed.difference(band).union(
                trimmed.buffer(-0.082).buffer(0.082)
            )
        trimmed = trimmed.simplify(0.002)
        for part in get_parts(trimmed):
            if part.geom_type != "Polygon" or part.area < 0.002:
                continue
            coords = fracture(part)
            for layer in targets:
                poly(coords, layer, group)
                layers[layer].append(part)
        print(group, "area (mm2)", round(raw.area, 3), "to", round(trimmed.area, 3))

    gold = ["F.Cu", "F.Mask"]

    # Keep both triple spirals selectable independently of their surrounding fields.
    def split_field(g, transform, spiral_id):
        objs = list(unpack(g, transform))
        field = [p for name, p in objs if name != spiral_id]
        spiral = [p for name, p in objs if name == spiral_id]
        if g.get("id") == "shoulder":
            assert len(spiral) == 1
        return field, spiral

    for g in front[4:-1]:
        key = g.get("id")
        # These icons occupy the four optional fader-end mounting positions.
        if key == "fader-icons" and not plain_ends:
            continue
        parts, spiral = split_field(g, None, "three-joined-spirals")
        if plain_ends and key == "surrounds":
            parts.extend(end_caps())
        draw(
            "Front " + key,
            parts,
            ["F.Cu"] if key in ["shoulder", "threshold"] else gold,
            safe,
        )
        if spiral:
            draw("Front triple spiral", spiral, ["F.Cu"], safe)
            # Same 12 micrometre inset as the selected B preview.
            draw("Front triple spiral", [spiral[0].buffer(-0.012)], ["F.Mask"], safe)
    mirror = np.array([[-1.0, 0.0, 80.9], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
    light = ["B.Cu", "B.Mask"] if rear_gold else ["B.SilkS"]
    muted = ["B.Cu"] if rear_gold else ["User.1" if separate else "B.SilkS"]
    clip = safe if rear_gold else safeink
    for g in rear[4:-1]:
        key = g.get("id")
        parts, spiral = split_field(g, mirror, "rear-three-spirals")
        if plain_ends and key == "surrounds":
            parts.extend(end_caps())
        draw("Rear " + key, parts, muted if key == "shoulder" else light, clip)
        if spiral:
            draw("Rear triple spiral", spiral, light, clip)
    if rear_gold:
        assert (
            unary_union(layers["B.Mask"]).difference(unary_union(layers["B.Cu"])).area
            < 1e-6
        )
    for name, ids in groups.items():
        members = " ".join(f'"{id}"' for id in ids)
        shapes.append(f'(group "{name}" (uuid "{uid(name)}") (members {members}))')
    header = """(kicad_pcb (version 20240108) (generator "pcbnew")
 (general (thickness 1.6)) (paper "A4")
 (title_block (title "Glór na Sí | Simple Touch 2") (rev "FIT REVIEW") (comment 1 "Provisional thickness and lower mounts. Do not fabricate."))
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (34 "B.Paste" user) (35 "F.Paste" user)
 (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen")
 (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user)
 (50 "User.1" user "Rear-muted-ink") (51 "User.2" user "Open-DXF-references") (52 "User.3" user "Hardware-assumptions"))
 (setup
 (stackup
 (layer "F.SilkS" (type "Top Silk Screen") (color "White"))
 (layer "F.Paste" (type "Top Solder Paste"))
 (layer "F.Mask" (type "Top Solder Mask") (color "Black") (thickness 0.01))
 (layer "F.Cu" (type "copper") (thickness 0.035))
 (layer "dielectric 1" (type "core") (thickness 1.51) (material "FR4") (epsilon_r 4.5) (loss_tangent 0.02))
 (layer "B.Cu" (type "copper") (thickness 0.035))
 (layer "B.Mask" (type "Bottom Solder Mask") (color "Black") (thickness 0.01))
 (layer "B.Paste" (type "Bottom Solder Paste"))
 (layer "B.SilkS" (type "Bottom Silk Screen") (color "#E1C793"))
 (copper_finish "ENIG") (dielectric_constraints no))
 (pad_to_mask_clearance 0) (aux_axis_origin 108 70) (grid_origin 108 70))
 (net 0 "")
"""
    if rear_gold:
        header = header.replace("FIT REVIEW", "B REAR ENIG STUDY").replace(
            "Provisional thickness and lower mounts.",
            "Rear metal clearance unverified.",
        )
    if plain_ends:
        header = header.replace("B REAR ENIG STUDY", "NO FADER HOLES STUDY").replace(
            "FIT REVIEW", "NO FADER HOLES STUDY"
        )
    path.write_text(header + "\n".join(shapes) + "\n)\n")
    for name, parts in layers.items():
        g = unary_union(parts)
        print(
            name,
            len(parts),
            round(g.area, 4),
            "edge clearance",
            round(plate.boundary.distance(g), 4),
        )
        if name == "F.Mask":
            assert g.difference(unary_union(layers["F.Cu"])).area < 1e-6
        if not separate and "--audit" in sys.argv:
            (base / "Review" / (name + ".wkb")).write_bytes(g.wkb)


if __name__ == "__main__":
    (base / "Review").mkdir(exist_ok=True)
    if "--separate" in sys.argv and "--rear-gold" in sys.argv:
        raise SystemExit("Select only one rear finish")
    if "--plain-ends" in sys.argv and "--separate" in sys.argv:
        raise SystemExit("Fader study does not produce ink separations")
    build(
        "--separate" in sys.argv, "--rear-gold" in sys.argv, "--plain-ends" in sys.argv
    )
