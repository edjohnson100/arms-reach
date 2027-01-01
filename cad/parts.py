# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: every part that isn't a finger or the pivot, as STEP solids (CadQuery).

fingers.py makes the fingers, lock fingers, fit test and rod test, and clevis.py the
pivot clevis and upright. This script makes the rest from a spec the web page writes
for your design (the build package's cad/arms-reach-step-spec.json, or the page's
Download STEP files button through serve.py):

  printed parts   swivel disc, far-arm foot and shim, knuckle leaf, cord clip,
                  and any accessories you ticked (twist key, laptop stand
                  risers and stops, cupholder). Millimetres, flat on the bed like the STLs.
  plywood parts   both tray solids and the three saddle pieces, with their rabbets,
                  pockets and countersunk screw holes. Millimetres, top face up.

    python cad/parts.py OUT_FOLDER SPEC.json

Each part's geometry matches the page's STL code (stlParts, keyGeo, socket, riserGeo,
stopGeo, cupGeo and plyParts in index.html). Keep them in step.
"""
import json
import math
import os
import re
import sys

import cadquery as cq

IN = 25.4
AX = 0.3125 * IN / 2 + 0.15  # J3 bolt hole radius in the knuckle leaf


def num(x, lo=-1e4, hi=1e4):
    v = float(x)
    if not (lo <= v <= hi) or math.isnan(v):
        raise ValueError(f"value {x} is out of range")
    return v


def prism(wp2d, z0, z1):
    """A 2D sketch on XY extruded from z0 to z1."""
    return wp2d.extrude(z1 - z0).translate((0, 0, z0))


def disc(r, z0, z1, x=0.0, y=0.0):
    return prism(cq.Workplane("XY").center(x, y).circle(r), z0, z1)


def box(x0, y0, x1, y1, z0, z1):
    return prism(cq.Workplane("XY").center((x0 + x1) / 2, (y0 + y1) / 2).rect(x1 - x0, y1 - y0), z0, z1)


def hex_prism(af, z0, z1):
    # vertices at 30 + k*60 degrees, like hexPts() in the page
    r = af / math.sqrt(3)
    pts = [(r * math.cos(math.pi / 6 + k * math.pi / 3), r * math.sin(math.pi / 6 + k * math.pi / 3)) for k in range(6)]
    return prism(cq.Workplane("XY").polyline(pts).close(), z0, z1)


def sector(cx, cy, r_out, a0, a1, z0, z1):
    """Wedge of a disc from angle a0 to a1 (radians, counter-clockwise), used to trim rings."""
    n = 24
    pts = [(cx, cy)] + [(cx + 2 * r_out * math.cos(a0 + (a1 - a0) * i / n), cy + 2 * r_out * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]
    return prism(cq.Workplane("XY").polyline(pts).close(), z0, z1)


def ring(cx, cy, ri, ro, z0, z1):
    return disc(ro, z0, z1, cx, cy).cut(disc(ri, z0, z1, cx, cy))


def rrect(w, h, r, t):
    return box(0, 0, w, h, 0, t).edges("|Z").fillet(r)


# ---- printed parts ---------------------------------------------------------
def swivel_disc(p):
    """4-1/2" round with corner ears for a lazy Susan with 3-3/4" plates and holes on a
    3-1/4" square. The ears take M4 inserts from below; the notches reach the bottom
    plate's screws with the disc turned 45 degrees. Pivot side is -X.
    p["af"], p["nd"]: width across the flats and depth of the upright's two nut pockets
    (7.2 x 3.3 for M4, 8.94 x 3.4 for #8-32)."""
    af, nd = num(p.get("af", 7.2), 6, 10), num(p.get("nd", 3.3), 2, 4)
    R, t, h, a = 2.25 * IN, 0.25 * IN, 1.625 * IN, 1.875 * IN + 2
    d = disc(R, 0, t).union(box(-a, -a, a, a, 0, t).edges("|Z").fillet(8))
    q = h * math.sqrt(2)
    for x, y in ((q, 0), (0, q), (-q, 0), (0, -q)):
        d = d.cut(disc(6, 0, t, x, y))
    for x in (-h, h):
        for y in (-h, h):
            d = d.cut(disc(2.8, 0, t, x, y))
    for y in (-13.32, 13.32):  # pivot upright: M4 or #8 clearance holes, hex nut pockets underneath
        d = d.cut(disc(2.2, 0, t, -39.21, y)).cut(hex_prism(af, 0, nd).translate((-39.21, y, 0)))
    return d


FOOT_SEAT = 6.0  # plastic under the foot's screw heads, the same as a hinge leaf, so the same #8 screws fit


def foot(p):
    """Tray side down on the bed. The two recesses take the pan heads and the driver."""
    fl, fw, h = num(p["fl"], 10, 2000), 1.5 * IN, num(p["fh"], FOOT_SEAT + 1, 500)
    f = rrect(fl, fw, 4, h)
    for x in (fl * 0.2, fl * 0.8):
        f = f.cut(disc(2.2, 0, h, x, fw / 2)).cut(disc(5, FOOT_SEAT, h, x, fw / 2))
    return f


def foot_shim(p):
    """1/8" spacer taped under the foot, with holes over its recesses."""
    fl, fw = num(p["fl"], 10, 2000), 1.5 * IN
    f = rrect(fl, fw, 4, 3.175)
    for x in (fl * 0.2, fl * 0.8):
        f = f.cut(disc(5, 0, 3.175, x, fw / 2))
    return f


LEAF = dict(r=0.45 * IN, w=30.0, L=46.0, t=6.0, g=20.0, screws=((27, 7.5), (27, 22.5), (39, 15)))


def knuckle_leaf(p):
    """Hinge leaf that sits on top of the tray. Printed on its side: bore along Z, +X onto the
    tray, +Y up. p["o"] is the tray's top face above the hinge axis (sheet thickness - 12.7),
    because the tray's underside always rests 12.7 below the axis. Same part front and back."""
    r, w, L, t, g = (LEAF[k] for k in ("r", "w", "L", "t", "g"))
    o = num(p.get("o", 0), -6, 9)
    q = math.hypot(g, o + t)
    a = math.atan2(o + t, g) + math.acos(r / q)  # tangent from the plate up to the barrel
    s = disc(r, 0, w).union(box(0, o, L, o + t, 0, w).edges("|Y and >X").fillet(4))
    s = s.union(prism(cq.Workplane("XY").polyline([(0, o), (g, o), (g, o + t), (r * math.cos(a), r * math.sin(a)), (0, 0)]).close(), 0, w))
    for x, z in LEAF["screws"]:
        s = s.cut(cq.Workplane("XZ", origin=(0, 60, 0)).center(x, z).circle(2.2).extrude(120))
    return s.cut(disc(AX, 0, w)).clean()


# half width, tab thickness, height, body half width, cord hole radius and centre, slot half width, length, screws
CLIP = dict(w=19.0, t=6.0, h=11.0, b=6.0, r=3.5, z=5.5, s=2.0, len=14.0, scr=13.0)


def cord_clip(p):
    """Screwed on top of the tray, slot up. Printed on its side: +Y up from the tray, cord along Z."""
    w, t, h, b, r, z, s, ln, scr = (CLIP[k] for k in ("w", "t", "h", "b", "r", "z", "s", "len", "scr"))
    a = math.acos(s / r)
    c = (cq.Workplane("XY").moveTo(-w, 0).lineTo(w, 0).lineTo(w, t).lineTo(b, t).lineTo(b, h - 1).lineTo(b - 1, h).lineTo(s + 1, h).lineTo(s, h - 1)
         .lineTo(s, z + r * math.sin(a)).threePointArc((0, z - r), (-s, z + r * math.sin(a)))
         .lineTo(-s, h - 1).lineTo(-s - 1, h).lineTo(-b + 1, h).lineTo(-b, h - 1).lineTo(-b, t).lineTo(-w, t).close().extrude(ln))
    for x in (-scr, scr):
        c = c.cut(cq.Workplane("XZ", origin=(0, t + 1, 0)).center(x, ln / 2).circle(2.2).extrude(t + 2))
    return c


def twist_key(k):
    Lb, s, tb, grip, hx, boss = (num(k[n], 0, 200) for n in ("Lb", "s", "tb", "grip", "hex", "boss"))
    key = box(-Lb / 2, -s / 2, Lb / 2, s / 2, 0, tb - 0.45)
    for i in range(1, 4):  # stepped lead-in along the top edges of the toggle bar
        w = s - 0.8 * i
        key = key.union(box(-Lb / 2, -w / 2, Lb / 2, w / 2, tb - 0.45 + 0.15 * (i - 1), tb - 0.45 + 0.15 * i))
    key = key.union(disc(s / 2, tb, tb + grip)).union(
        hex_prism(hx, tb + grip, tb + grip + boss).rotate((0, 0, 0), (0, 0, 1), 30))  # corners along the bar: it locks a quarter turn from the accessory
    top = tb + grip + boss
    return key.cut(disc(1.9, 0, top)).cut(disc(3.7, 0, 2))


def socket(plan, top, hx):
    """Hex pocket 4.3 deep for the twist key, then a 2.8 mm pilot to 11 mm, solid above."""
    return plan(0, top).cut(hex_prism(hx + 0.3, 0, 4.3)).cut(disc(1.4, 4.3, 11))


def riser(r):
    h0, h1, hx = num(r["h0"], 0, 300), num(r["h1"], 0, 300), num(r["hex"], 1, 50)
    base = socket(lambda z0, z1: box(-15, -14, 15, 14, z0, z1), 16, hx)
    wedge = cq.Workplane("YZ").polyline([(-14, 16), (14, 16), (14, h1), (-14, h0)]).close().extrude(30).translate((-15, 0, 0))
    return base.union(wedge)


def stand_stop(q):
    back, lip, hx = num(q["back"], -300, 300), num(q["lip"], -300, 300), num(q["hex"], 1, 50)
    return socket(lambda z0, z1: box(-15, back, 15, lip, z0, z1), 12, hx)


def cupholder(c):
    OD, ID, base, ht, hx = (num(c[n], 0, 500) for n in ("OD", "ID", "base", "ht", "hex"))
    ro, ri = OD / 2, ID / 2
    cup = socket(lambda z0, z1: disc(ro, z0, z1), base, hx).union(ring(0, 0, ri, ro, base, base + 15))
    upper = ring(0, 0, ri, ro, base + 15, base + ht).cut(box(0, -14, ro + 1, 14, base + 15, base + ht))  # mug handle slot
    return cup.union(upper)


PRINTED = {"swivel_disc": swivel_disc, "far_arm_foot": foot, "foot_shim": foot_shim,
           "knuckle_leaf": knuckle_leaf, "cord_clip": cord_clip,
           "twist_key": twist_key, "stand_riser_pivot_side": riser, "stand_riser_far_side": riser,
           "stand_stop_pivot_side": stand_stop, "stand_stop_far_side": stand_stop, "cupholder": cupholder}


# ---- plywood parts (inches in the spec, millimetres out) ------------------------
def outline(pts, t):
    """Closed outline of [x, y, bulge] vertices (DXF bulge: tan of a quarter of the arc angle, + = counter-clockwise)."""
    P = [(num(x) * IN, num(y) * IN, num(b, -10, 10)) for x, y, b in pts]
    wp = cq.Workplane("XY").moveTo(P[0][0], P[0][1])
    for i, (x0, y0, b) in enumerate(P):
        x1, y1, _ = P[(i + 1) % len(P)]
        if abs(b) < 1e-9:
            wp = wp.lineTo(x1, y1)
        else:
            dx, dy = x1 - x0, y1 - y0
            d = math.hypot(dx, dy)
            s = b * d / 2  # sagitta, to the right of the chord for a counter-clockwise arc
            wp = wp.threePointArc(((x0 + x1) / 2 + dy / d * s, (y0 + y1) / 2 - dx / d * s), (x1, y1))
    return wp.close().extrude(t)


def plywood(p):
    t = num(p["t"], 0.1, 2) * IN
    L = num(p["L"], 0, 200) * IN
    part = outline(p.get("body") or p["out"], t)
    for q in p.get("pins", []):  # dovetail tabs on a saddle leg: they taper through the thickness (half width b underneath, t on top)
        x, y, h, b, w = (num(q[k], 0, 200) * IN for k in ("x", "y", "h", "b", "t"))
        part = part.union(cq.Workplane("XZ", origin=(x, y + h, 0)).polyline([(-b, 0), (b, 0), (w, t), (-w, t)]).close().extrude(h))
    big = 1000.0
    for ln in p.get("lines", []):  # rabbet underneath, from the line to the nearer end, half the sheet deep
        if ln.get("l") != "RABBET":
            continue
        x = num(ln["a"][0]) * IN
        part = part.cut(box(x, -big, L + big, big, -1, t / 2) if x > L / 2 else box(-big, -big, x, big, -1, t / 2))
    for c in p.get("circ", []):
        x, y, r = num(c["x"]) * IN, num(c["y"]) * IN, num(c["r"], 0, 20) * IN
        if c.get("l") == "POCKET":  # round swivel pocket, cut from the top
            part = part.cut(disc(r, t - num(c.get("d", 0.5), 0, 2) * IN, t + 1, x, y))
        elif c.get("l") == "DRILL":  # through hole, countersunk from the top for an M4 flat head
            cs = cq.Workplane("XY").add(cq.Solid.makeCone(r, 4.2, 4.2 - r, cq.Vector(x, y, t - (4.2 - r)), cq.Vector(0, 0, 1)))
            part = part.cut(disc(r, -1, t + 1, x, y)).cut(cs)
    return part


def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")


def main():
    out, spec_path = sys.argv[1], sys.argv[2]
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    os.makedirs(out, exist_ok=True)
    jobs = [(name, PRINTED[name], p) for name, p in spec.get("parts", {}).items() if name in PRINTED]
    jobs += [("plywood_" + slug(p["name"]), plywood, p) for p in spec.get("ply", [])]
    bad = 0
    for name, fn, p in jobs:
        try:
            part = fn(p)
            solid = part.val()
            ok = solid.isValid()
            cq.exporters.export(part, os.path.join(out, name + ".step"))
            bb = solid.BoundingBox()
            print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {solid.Volume():.0f} mm3" + ("" if ok else "  (NOT VALID)"), flush=True)
            bad += not ok
        except Exception as e:  # keep going, report the part
            print(f"{name}: failed: {e}", flush=True)
            bad += 1
    if bad:
        sys.exit(f"{bad} part(s) need a look")


if __name__ == "__main__":
    main()
