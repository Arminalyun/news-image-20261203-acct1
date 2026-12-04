#!/usr/bin/env python3
"""Derive land.py from Natural Earth 110m land GeoJSON (public data).

Reads /tmp/ne110_land.geojson (nvkelso/natural-earth-vector), simplifies
each ring with Douglas-Peucker (tol 0.9 deg), drops Antarctica and tiny
islands, rounds coords to 0.1 deg, and writes LAND_POLYS to land.py.
Run once: python3 derive_land.py  (writes ./land.py next to this file)
"""
import json
import math
import os

SRC = "/tmp/ne110_land.geojson"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "land.py")
TOL = 0.9


def _perp_dist(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    seg = dx * dx + dy * dy
    if seg == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def _dp(pts, tol):
    """Douglas-Peucker on a list of (x, y); returns simplified list."""
    if len(pts) <= 2:
        return list(pts)
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        a, b = stack.pop()
        if b - a < 2:
            continue
        ax, ay = pts[a]
        bx, by = pts[b]
        worst, wi = -1.0, -1
        for i in range(a + 1, b):
            dd = _perp_dist(pts[i][0], pts[i][1], ax, ay, bx, by)
            if dd > worst:
                worst, wi = dd, i
        if worst > tol:
            keep[wi] = True
            stack.append((a, wi))
            stack.append((wi, b))
    return [p for p, k in zip(pts, keep) if k]


def _bbox_area(ring):
    xs = [p[0] for p in ring]
    ys = [p[1] for p in ring]
    return (max(xs) - min(xs)) * (max(ys) - min(ys))


def main():
    with open(SRC) as fh:
        data = json.load(fh)
    polys = []
    for feat in data["features"]:
        geom = feat["geometry"]
        if geom is None:
            continue
        gtype = geom["type"]
        plist = geom["coordinates"]
        if gtype == "Polygon":
            plist = [plist]
        for poly in plist:
            rings_out = []
            for ring in poly:
                pts = [(round(x, 2), round(y, 2)) for x, y in ring]
                # Antarctica: all points below -60 -> drop whole polygon
                if all(y < -60 for _x, y in pts):
                    continue
                # closed ring: simplify open chain (drop duplicated last pt)
                closed = pts[0] == pts[-1]
                core = pts[:-1] if closed else pts
                simp = _dp(core, TOL)
                if len(simp) < 3:
                    continue
                if _bbox_area(simp) < 0.35:
                    continue  # tiny island
                simp = [(round(x, 1), round(y, 1)) for x, y in simp]
                if closed:
                    simp.append(simp[0])
                rings_out.append(simp)
            if rings_out:
                polys.append(rings_out)
    # Guarantee Taiwan + Falklands survive (dots must sit on land).
    def _has_near(lon, lat, tol=2.0):
        for poly in polys:
            for ring in poly:
                for x, y in ring:
                    if abs(x - lon) < tol and abs(y - lat) < tol:
                        return True
        return False
    if not _has_near(121.0, 25.0):
        polys.append([[(120.0, 25.2), (120.8, 25.3), (121.6, 25.1),
                       (122.0, 24.6), (121.9, 23.8), (121.5, 23.0),
                       (121.0, 22.6), (120.4, 22.6), (120.1, 23.2),
                       (120.0, 24.2), (120.0, 25.2)]])
    if not _has_near(-58.0, -51.8):
        polys.append([[( -57.7, -51.7), (-58.0, -51.6), (-58.8, -51.8),
                       (-59.2, -52.0), (-58.8, -52.3), (-58.0, -52.2),
                       (-57.7, -51.9), (-57.7, -51.7)]])
        polys.append([[(-59.5, -51.8), (-60.0, -51.7), (-60.8, -51.9),
                       (-61.2, -52.1), (-60.5, -52.3), (-59.8, -52.2),
                       (-59.5, -51.8)]])
    with open(OUT, "w") as fh:
        fh.write("# Natural Earth 110m land, simplified (Douglas-Peucker tol 0.9 deg),\n")
        fh.write("# Antarctica dropped, tiny islands dropped, coords rounded to 0.1 deg.\n")
        fh.write("# Derived from public data: natural-earth-vector ne_110m_land.\n")
        fh.write("# Taiwan + Falkland outlines kept so their dots sit on land.\n")
        fh.write("# Each polygon is a list of rings; ring is a list of (lon, lat).\n")
        fh.write("LAND_POLYS = %r\n" % (polys,))
    npts = sum(len(r) for p in polys for r in p)
    print("wrote", OUT, "polys:", len(polys), "points:", npts)


if __name__ == "__main__":
    main()
