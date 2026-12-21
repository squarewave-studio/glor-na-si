"""Rebuild the local artwork review board from the two outlined SVG masters."""

import re
import xml.etree.ElementTree as E
from collections import defaultdict
from itertools import pairwise
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

import numpy as np
from shapely import box, LineString, Point, Polygon, get_parts, make_valid, unary_union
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
            if sw and g.get("stroke", "none") != "none":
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


def build():
    path = base / "Review" / "Glor-na-Si.kicad_pcb"
    path.parent.mkdir(exist_ok=True)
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
        if i in FADER_ENDS:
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

    # A true rounded rectangle, so the profile plot retains the four milling arcs.
    x, y = 40.45, 55.20
    window = box(x - 0.5, y - 0.445, x + 0.5, y + 0.445).buffer(0.50, quad_segs=72)
    routes.append(window)
    for i, (cx, cy) in enumerate(
        [
            (x + 0.5, y - 0.445),
            (x + 0.5, y + 0.445),
            (x - 0.5, y + 0.445),
            (x - 0.5, y - 0.445),
        ]
    ):

        def arcpoint(t):
            a = (i - 1 + t) * np.pi / 2
            return cx + 0.5 * np.cos(a), cy + 0.5 * np.sin(a)

        a, b, c = map(arcpoint, [0, 0.5, 1])
        end = [
            (x + 1, y + 0.445),
            (x - 0.5, y + 0.945),
            (x - 1, y - 0.445),
            (x + 0.5, y - 0.945),
        ][i]
        for kind, body in [
            ("arc", f"(start {pos(a)}) (mid {pos(b)}) (end {pos(c)})"),
            ("line", f"(start {pos(c)}) (end {pos(end)})"),
        ]:
            shapes.append(
                f'(gr_{kind} {body} (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid(kind+str(i))}"))'
            )
    plate = routes[0].difference(unary_union(routes[1:]))
    assert plate.is_valid and len(plate.interiors) == 14
    for e in get(front, "hardware-study"):
        circle(
            *[float(e.get(k)) for k in ("cx", "cy", "r")],
            "User.3",
            "Unmeasured hardware envelopes",
        )
    safe = plate.buffer(-0.28, quad_segs=24)

    layers = defaultdict(list)

    def draw(group, objs, targets, clip):
        raw = unary_union(objs)
        trimmed = raw.intersection(clip)
        # Open the small gap at the top of each lower-case a in the
        # two-line rear inscription. Centres are in front-view millimetres.
        if group.startswith("B artwork"):
            counters = [
                (30.174, 60.977),
                (46.861, 60.978),
                (52.936, 60.977),
                (35.435, 63.129),
                (40.138, 63.127),
                (42.235, 63.128),
                (53.046, 63.129),
                (29.845, 65.627),
                (36.597, 65.628),
                (50.840, 65.628),
            ]
            for x0, y0 in counters:
                channel = LineString([(x0 - 0.13, y0 - 0.034), (x0 + 0.13, y0 + 0.034)])
                trimmed = trimmed.difference(channel.buffer(0.076))
        # Round sharp letter tips and internal notches so that a 0.10 mm
        # feature survives etching. Work on artwork only, never on the lands,
        # tracks, drill coordinates or mechanical routes.
        radius = 0.056
        gap_radius = 0.070
        trimmed = (
            trimmed.buffer(gap_radius, quad_segs=10)
            .buffer(-gap_radius - radius, quad_segs=10)
            .buffer(radius, quad_segs=10)
            .simplify(0.0006)
        )
        if group.endswith("artwork Cu"):
            trimmed = trimmed.union(unary_union(layers[targets[0][0] + ".Mask"]))
        for part in get_parts(trimmed):
            if part.geom_type != "Polygon" or part.area < 0.002:
                continue
            coords = fracture(part)
            for layer in targets:
                poly(coords, layer, group)
                layers[layer].append(part)
        print(group, "area (mm2)", round(raw.area, 3), "to", round(trimmed.area, 3))

    # SVG masters are viewed from outside. The rear base layer is already
    # reflected inside its SVG, while the actual circuit is in rear coordinates.
    def master(name):
        return E.parse(base.parent / "svg" / f"Glor-na-Si-{name}.svg").getroot()[0]

    f, r = master("Front"), master("Rear")
    assert float(get(f, "roof-box-front").get("width")) == 2
    for side, face in [("F", f), ("B", r)]:
        for index, layer in [(2, "Mask"), (1, "Cu")]:
            ink = [p for _, p in unpack(face[0][index])]
            if index == 1:
                ink.extend(p for _, p in unpack(face[0][2]))
            # The first entrance spiral joins the left dial. Round their
            # shared outline together so the join has no acute recess.
            if side == "F" and index == 1:
                ink.extend(p for _, p in unpack(f[1]))
            draw(side + " artwork " + layer, ink, [side + "." + layer], safe)
    k1 = get(f, "K1")
    (_, stone), *grooves = unpack(k1)
    stone = stone.simplify(0.001)
    engraving = unary_union([p for _, p in grooves])
    drill = get(f, "P01-drill")
    via = tuple(float(drill.get(k)) for k in ("cx", "cy"))
    assert stone.contains(Point(via).buffer(0.31))
    exposed = stone.difference(engraving).difference(Point(via).buffer(0.23))
    draw("Stone engraving", [exposed], ["F.Mask"], safe)
    layers["F.Cu"].append(stone)
    for node in [*f[14:18], *f[2:14]]:
        if node.tag.endswith(("rect", "circle")) or node == k1:
            continue
        targets = ["F.Cu"]
        if node.get("fill") == "#f0c879":
            targets.append("F.Mask")
        # Leave a clear channel between the carved shoulders and the knob tails.
        clip = safe.difference(stone.buffer(0.22))
        if node.get("stroke") == "#595346":
            clip = clip.difference(unary_union(layers["F.Cu"]).buffer(0.17))
        draw("Entrance", [p for _, p in unpack(node)], targets, clip)

    nets = {"3V3": 1, "OUT": 2, "GND": 3, "P01": 4, "unconnected-(U1-NC-Pad4)": 5}

    def net(n):
        return f'(net {nets[n]} "{n}")'

    def rear_xy(x, y):
        return 80.90 - x, y

    def points(node):
        return [rear_xy(*map(float, s.split(","))) for s in node.get("points").split()]

    def local(p, origin):
        return f"{p[0]-origin[0]:.6f} {p[1]-origin[1]:.6f}"

    def footprint(ref, value, centre, pads, side="B", fab=""):
        name = ref.rstrip("0123456789") + "_" + value.replace(" ", "_")
        props = ""
        for i, (key, v) in enumerate(
            [
                ("Reference", ref),
                ("Value", value),
                (
                    "Datasheet",
                    "https://docs.broadcom.com/doc/AV02-0053EN" if ref == "U1" else "",
                ),
            ]
        ):
            props += f'(property "{key}" "{v}" (at 0 {3+i*1.5} 0) (layer "{side}.Fab") (hide yes) (effects (font (size 1 1) (thickness 0.15))))'
        body = (
            f'(layer "{side}.Cu") (uuid "{uid("pcb"+ref)}") (at {pos(centre)}) {props} (path "/{uid("sym"+ref)}") (attr smd dnp) {fab} '
            + " ".join(pads)
        )
        shapes.append(f'(footprint "K1:{name}" {body})')
        directory = path.parent / "K1.pretty"
        directory.mkdir(exist_ok=True)
        lib = body[body.index("(attr") :]
        lib = re.sub(r'\(net \d+ "[^"]+"\)', "", lib)
        lib = lib.replace(" dnp)", " )")
        (directory / (name + ".kicad_mod")).write_text(
            f'(footprint "{name}" (version 20240108) (generator "pcbnew") (layer "{side}.Cu") {lib})\n'
        )

    def custom(num, n, poly, anchor, origin, side):
        coords = " ".join(
            f"(xy {local(pt,anchor)})" for pt in list(poly.exterior.coords)[:-1]
        )
        mask = '"B.Mask"' if side == "B" else ""
        return f'(pad "{num}" smd custom (at {local(anchor,origin)}) (size 0.45 0.45) (layers "{side}.Cu" {mask}) {net(n)} (options (clearance outline) (anchor circle)) (primitives (gr_poly (pts {coords}) (width 0) (fill yes))))'

    footprint("TP1", "K1", via, [custom(1, "P01", stone, via, via, "F")], "F")
    shapes.append(
        f'(via (at {pos(via)}) (size 0.6) (drill 0.25) (layers "F.Cu" "B.Cu") (net 4) (uuid "{uid("spiral-via")}"))'
    )
    circuit = get(r, "rear-sensor-and-touch")
    for index, line in enumerate(circuit):
        if not line.tag.endswith("polyline"):
            continue
        pts = points(line)
        for j, (a, b) in enumerate(pairwise(pts)):
            shapes.append(
                f'(segment (start {pos(a)}) (end {pos(b)}) (width 0.2) (layer "B.Cu") (net {nets[line.get("data-net")]}) (uuid "{uid(f"track{index}-{j}")}"))'
            )
    for ref, value, centre, number in [
        ("U1", "APDS-9006-020", (x, y), 4),
        ("C1", "100nF_0805", rear_xy(44, 56.48), 2),
    ]:
        pads = []
        for i in range(1, number + 1):
            node = get(circuit, f"{ref}-{i}")
            a, b, w, h = [float(node.get(k)) for k in ["x", "y", "width", "height"]]
            n = node.get("data-net")
            if n == "NC":
                n = "unconnected-(U1-NC-Pad4)"
            loc = local(rear_xy(a + w / 2, b + h / 2), centre)
            pads.append(
                f'(pad "{i}" smd roundrect (at {loc}) (size {w} {h}) (layers "B.Cu" "B.Mask") (roundrect_rratio {.04/min(w,h)}) {net(n)})'
            )
        mark = (
            '(fp_circle (center 1.15 -1.7) (end 1.29 -1.7) (stroke (width 0.1) (type solid)) (fill solid) (layer "B.Fab"))'
            if ref == "U1"
            else ""
        )
        footprint(ref, value, centre, pads, fab=mark)
    harness = []
    origin = rear_xy(43.9, 54.48)
    for node in circuit:
        if node.tag.endswith("polygon"):
            poly = Polygon(points(node))
            harness.append(
                custom(
                    len(harness) + 1,
                    node.get("data-net"),
                    poly,
                    poly.centroid.coords[0],
                    origin,
                    "B",
                )
            )
    assert len(harness) == 4
    footprint("J1", "Wire_pads", origin, harness)
    for name, ids in groups.items():
        members = " ".join(f'"{id}"' for id in ids)
        shapes.append(f'(group "{name}" (uuid "{uid(name)}") (members {members}))')
    header = """(kicad_pcb (version 20240108) (generator "pcbnew")
 (general (thickness 1.6)) (paper "A4")
 (title_block (title "Glór na Sí | Simple Touch 2") (rev "K1.2 | BARE FACEPLATE") (comment 1 "Unpopulated. Check mechanical fit and optional parts on sample before batch."))
 (layers (0 "F.Cu" signal) (31 "B.Cu" signal)
 (34 "B.Paste" user) (35 "F.Paste" user)
 (36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen")
 (38 "B.Mask" user) (39 "F.Mask" user) (44 "Edge.Cuts" user)
 (48 "B.Fab" user) (49 "F.Fab" user) (50 "User.1" user "Rear-muted-ink") (51 "User.2" user "Open-DXF-references") (52 "User.3" user "Hardware-assumptions"))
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
    header += "".join(f'(net {idx} "{n}")\n' for n, idx in nets.items())
    # Fixed, floating copper in board coordinates on both faces. Keep the
    # rear in board view and preserve the bridges across internal voids.
    # check_plots.py verifies the combined artwork and fill after plotting.
    identifiers = set(re.findall(r'\(uuid "([^"]+)"', "\n".join(shapes)))
    for side in "FB":
        fill = E.parse(src / f"K1-Fill-{side}.svg").getroot()
        for polygon in fill.findall("{*}polygon"):
            ident = str(UUID(polygon.get("id", "").removeprefix("fill-")))
            if ident in identifiers:
                raise ValueError(f"Duplicate copper polygon ID {ident}")
            identifiers.add(ident)
            coords = polygon.get("points").split()
            if len(coords) < 6 or len(coords) % 2:
                raise ValueError(f"Invalid copper polygon {ident}")
            pts = " ".join(f"(xy {x} {y})" for x, y in zip(coords[::2], coords[1::2]))
            shapes.append(
                f'(gr_poly (pts {pts}) (stroke (width 0) (type solid)) '
                f'(fill yes) (layer "{side}.Cu") (uuid "{ident}"))'
            )
    path.write_text(header + "\n".join(shapes) + "\n)\n")
    for side in "FB":
        cu, mask = (unary_union(layers[side + "." + k]) for k in ["Cu", "Mask"])
        assert mask.difference(cu.buffer(0.003)).area < 0.0001
        print(side, "Artwork to route", round(plate.boundary.distance(cu), 4))


if __name__ == "__main__":
    build()
