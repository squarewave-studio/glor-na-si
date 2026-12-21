"""Read the actual K1 Gerbers and drill file independently of the board generator."""

from pathlib import Path
import math
import klayout.db as kdb
from gerbonara import GerberFile, ExcellonFile
from gerbonara.graphic_primitives import Arc, Line, Circle
from shapely import Point, LineString, Polygon, unary_union, get_parts
from shapely.ops import polygonize_full, nearest_points

prefix = Path(__file__).resolve().parents[1] / "review-gerbers"


def objects(name):
    for o in GerberFile.open(prefix / f"Glor-na-Si-{name}.gbr").objects:
        for p in o.to_primitives():
            assert p.polarity_dark
            yield p


def line(p):
    pts = [(p.x1, p.y1)]
    if isinstance(p, Arc):
        a, b = [math.atan2(y - p.cy, x - p.cx) for x, y in [(p.x1, p.y1), (p.x2, p.y2)]]
        r = math.hypot(p.x1 - p.cx, p.y1 - p.cy)
        direction = -1 if p.clockwise else 1
        length = direction * ((direction * (b - a)) % (2 * math.pi))
        for i in range(1, 240):
            t = a + length * i / 240
            pts.append((p.cx + r * math.cos(t), p.cy + r * math.sin(t)))
    return LineString(pts + [(p.x2, p.y2)])


def region(p):
    if isinstance(p, Circle):
        return Point(p.x, p.y).buffer(p.r, quad_segs=96)
    if isinstance(p, (Line, Arc)):
        return line(p).buffer(p.width / 2, quad_segs=64)
    poly = p.to_arc_poly()
    assert not any(poly.arc_centers)
    return Polygon(poly.outline).buffer(0)


def gap(g):
    parts = [p for p in get_parts(g) if p.area > 0.00001]
    from shapely import STRtree

    tree = STRtree(parts)
    candidates = [
        (p.distance(parts[j]), i, j)
        for i, p in enumerate(parts)
        for j in tree.query(p, predicate="dwithin", distance=0.5)
        if j > i
    ]
    d, i, j = min(candidates)
    print("Closest distinct regions", round(d, 5), nearest_points(parts[i], parts[j]))
    assert d > 0.14999, "Less than 0.15 mm between distinct regions"
    return d


def check_details(g, layer):
    """Check opposing edges in plotted polygons, in integer nanometres."""

    def ring(coords):
        return [kdb.Point(round(x * 1e6), round(y * 1e6)) for x, y in list(coords)[:-1]]

    region = kdb.Region()
    for part in get_parts(g):
        poly = kdb.Polygon(ring(part.exterior.coords))
        for void in part.interiors:
            poly.insert_hole(ring(void.coords))
        region.insert(poly)
    region.merge()
    # Positive projection excludes non-facing adjacent facets of a curve.
    widths = region.width_check(102000, False, kdb.Region.Projection, 90, 1)
    assert widths.is_empty(), (layer, widths.size(), "width")
    mask = layer.endswith("Mask")
    spacing = 130000 if mask else 102000
    spaces = region.space_check(spacing, False, kdb.Region.Projection, 90, 1)
    # A track entering its own pad can form an acute, zero-distance corner.
    # Only accept a shared vertex on a single connected rear copper island.
    joins = 0
    for pair in spaces.each():
        same_vertex = {pair.first.p1, pair.first.p2} & {pair.second.p1, pair.second.p2}
        assert layer == "B.Cu" and same_vertex and pair.distance() == 0, (
            layer,
            str(pair),
        )
        joins += 1
    print(
        layer,
        "width >= 0.102 mm, spacing >=",
        spacing / 1e6,
        "mm, shared vertices",
        joins,
    )
    # Independent negative and positive checks for disappearing or splitting
    # shapes. Include internal slots and counters in the reversed image.
    for image, radius in [
        (g, 0.051),
        (g.envelope.buffer(1).difference(g), spacing / 2e6),
    ]:
        for poly in get_parts(image):
            core = poly.buffer(-radius)
            assert not core.is_empty and core.geom_type == "Polygon", (
                layer,
                poly.bounds,
            )


def check():
    outlines, *extra = polygonize_full([line(p) for p in objects("Edge_Cuts")])
    assert all(o.is_empty for o in extra)
    board = max(outlines.geoms, key=lambda p: p.area)
    assert len(board.interiors) == 14 and board.is_valid
    window = next(
        Polygon(r)
        for r in board.interiors
        if Polygon(r).contains(Point(148.45, -125.2))
    )
    assert all(
        abs(a - b) < 0.0001
        for a, b in zip(window.bounds, (147.45, -126.145, 149.45, -124.255))
    )
    assert abs(window.area - (2 * 1.89 - (4 - math.pi) * 0.25)) < 0.0002
    print("14 closed internal cuts. Roof box", window.bounds)
    holes = ExcellonFile.open(prefix / "Glor-na-Si-PTH.drl").objects
    assert len(holes) == 1
    hit = holes[0]
    assert (
        "TF.FileFunction,Plated,1,2,PTH" in (prefix / "Glor-na-Si-PTH.drl").read_text()
    )
    assert abs(hit.tool.diameter - 0.25) < 1e-6
    pt = Point(hit.x, hit.y)
    assert pt.distance(Point(144.082, -134.34)) < 0.0001
    print("Plated via", pt)
    for side in "FB":
        cu, mask = [
            unary_union([region(p) for p in objects(side + "_" + key)])
            for key in ["Cu", "Mask"]
        ]
        # A missing masked fill can leave the artwork looking correct.
        coverage = 100 * cu.area / board.area
        expected = 55.39 if side == "F" else 51.48
        assert abs(coverage - expected) < 0.1, (side, "coverage", coverage)
        print(side, "copper coverage (%)", round(coverage, 2))
        assert board.contains(cu)
        print(
            side,
            "Cu edge",
            round(cu.distance(board.boundary), 5),
            "aperture",
            round(cu.distance(window), 5),
            "mask outside Cu",
            mask.difference(cu).area,
        )
        assert cu.distance(board.boundary) > 0.24999 and cu.distance(window) > 0.29999
        assert cu.contains(pt.buffer(0.299))
        for z, kind in [(cu, "Cu"), (mask, "Mask")]:
            gap(z)
            check_details(z, side + "." + kind)
        assert mask.difference(cu.buffer(0.003)).area < 0.0001
        island = next(p for p in get_parts(cu) if p.contains(pt))
        if side == "F":
            assert 69 < island.area < 80
        else:

            def pad(x, y):
                return next(
                    p for p in get_parts(cu) if p.contains(Point(188.9 - x, -70 - y))
                )

            v, out, gnd, touch = [pad(x, 54.48) for x in [43.9, 46.9, 49.9, 55.06]]
            assert len({v, out, gnd, touch}) == 4 and island == touch
            assert v == pad(41, 53.555) == pad(41, 56.845) == pad(43.05, 56.48)
            assert out == pad(39.9, 53.555) and gnd == pad(44.95, 56.48)
            assert pad(39.9, 56.845) not in [v, out, gnd, touch]
        expected_area = 74.164 if side == "F" else 6.650
        assert abs(island.area - expected_area) < 0.01, (side, "P01", island.area)
        print("P01 area", round(island.area, 3))


if __name__ == "__main__":
    check()
