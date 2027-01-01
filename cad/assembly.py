# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: positioned STEP assemblies for Fusion (CadQuery).

Two assemblies, both from the design open in the page:

  arms-reach-full-assembly.step    the whole build, stowed beside the chair, one component
                                   per part, grouped by what moves together:
                                     saddle, swivel, clevis, tray_pivot_end, tray_free_end
                                   so four joints bring it to life (swivel, J1 flip, J3 hinge,
                                   slider). Plus an optional low-poly chair_mockup, and
                                   loose_parts for parts whose place isn't designed yet or
                                   that come off to stow.
  arms-reach-pivot-assembly.step   just the lazy Susan and two-axis pivot with the saddle top
                                   plate and the pivot-end solid, tray lowered flat, one flat
                                   list of parts.

With --no-hardware only the 3D printed and plywood parts are written (names end in
-no-hardware). The parts come straight from fingers.py, clevis.py and parts.py.

    python cad/assembly.py OUT_FOLDER SPEC.json [--which full|pivot|both]
                           [--no-hardware] [--no-chair] [--check] [fingers.py options]

Frame, millimetres: origin where the flip axis (J1, along X) crosses the hinge axis (J3,
along Y). X points to the sitter's right, Y to the front of the chair, Z up. Everything is
laid out for a left-arm mount; a right-arm mount is the mirror image.

Hardware is simplified: no threads, and wood screws run into plywood without pilot holes.
Not drawn: tapes, felt, glue, lanyard and the level wedge.
"""
import argparse
import json
import math
import os
import sys

import cadquery as cq
from OCP.gp import gp_Trsf

import clevis as CV
import fingers as FG
import parts as PT

IN = 25.4
DISC_TOP = -CV.PIVOT_ABOVE_DISC              # the tray's underside rests here
SADDLE_TOP = DISC_TOP - IN / 16              # the disc stands 1/16" proud
FLOOR = SADDLE_TOP - 0.5 * IN                # swivel pocket floor
ARM_X = 1.4 * IN                             # arm's outer face, inboard of J3
SWIVEL_X = ARM_X + 1.5 * IN
R516 = 0.3125 * IN / 2
UP_X0 = CV.FLANGE_X1 + CV.UPRIGHT_GAP        # upright, clevis side and seat side
UP_X1 = UP_X0 + CV.UPRIGHT_T
O = (0, 0, 0)
PLY, PRINT, FINGER, STEEL, RUBBER, CHAIR = ((.90, .83, .67), (.95, .62, .38), (.56, .42, .91), (.68, .71, .74), (.2, .2, .22), (.55, .53, .62))


# ---- small shapes ------------------------------------------------------------
def rod(axis, r, a, b, c=(0, 0), r2=None):
    """Cylinder (or cone, r at a to r2 at b) along an axis. c = the two other coordinates, in x, y, z order."""
    p, d = {"x": ((a, *c), (1, 0, 0)), "y": ((c[0], a, c[1]), (0, 1, 0)), "z": ((*c, a), (0, 0, 1))}[axis]
    s = cq.Solid.makeCylinder(r, b - a, cq.Vector(*p), cq.Vector(*d)) if r2 is None else \
        cq.Solid.makeCone(r, r2, b - a, cq.Vector(*p), cq.Vector(*d))
    return cq.Workplane(obj=s)


def tube(axis, ro, ri, a, b, c=(0, 0)):
    return rod(axis, ro, a, b, c).cut(rod(axis, ri, a - 1, b + 1, c))


def hexa(axis, af, a, b, bore=0):
    """Hex along x or y through the origin, one point up."""
    w = PT.hex_prism(af, a, b)               # a point along +Y
    w = w.rotate(O, (0, 0, 1), 90) if axis == "x" else w
    w = w.rotate(O, (0, 1, 0), 90) if axis == "x" else w.rotate(O, (1, 0, 0), -90)
    if bore:
        w = w.cut(rod(axis, bore, a - 1, b + 1))
    return w


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def flat_head(d, length, head):
    """Countersunk screw, head top at z = 0, pointing down."""
    r = d / 2
    return rod("z", r, -length, 0).union(rod("z", r, -(head - r), 0, r2=head))


def pan_head(d, length, head, h):
    """Pan or button head, seat at z = 0, pointing down."""
    return rod("z", d / 2, -length, 0.01).union(rod("z", head, 0, h))


def moved(x=0, y=0, z=0):
    return cq.Location(cq.Vector(x, y, z))


def about(axis, deg):
    return cq.Location(cq.Vector(0, 0, 0), cq.Vector(*axis), deg)


def rodrange(a, b, n):
    return [a + (b - a) * i / (n - 1) for i in range(n)] if n > 1 else [(a + b) / 2]


# ---- assembly builder ----------------------------------------------------------
class Build:
    """Collects groups of (name, solid, location, colour, is it hardware) and writes the STEP.
    A solid used more than once is one part with several instances."""

    def __init__(self, hardware, mirror):
        self.hardware, self.mirror, self.groups, self.cache = hardware, mirror, [], {}

    def group(self, name, loc=None):
        self.groups.append((name, loc or cq.Location(), []))

    def add(self, name, solid, colour=PRINT, loc=None):
        self.groups[-1][2].append((name, solid, loc or cq.Location(), colour))

    def hw(self, name, solid, loc=None, colour=STEEL):
        if self.hardware:
            self.add(name, solid, colour, loc)

    def _solid(self, w):
        if id(w) not in self.cache:
            s = w.mirror("YZ") if self.mirror else w
            vals = s.solids().vals()
            if not vals or not all(v.isValid() for v in vals):
                raise ValueError("a part came out as an invalid solid")
            self.cache[id(w)] = (vals[0] if len(vals) == 1 else cq.Compound.makeCompound(vals), w)
        return self.cache[id(w)][0]

    def _loc(self, loc):
        if not self.mirror:
            return loc
        t = loc.wrapped.Transformation()
        m = [[t.Value(i, j) * (-1 if (i == 1) != (j == 1) else 1) for j in range(1, 5)] for i in (1, 2, 3)]
        g = gp_Trsf()
        g.SetValues(*(v for row in m for v in row))
        return cq.Location(g)

    def placed(self):
        """Every part as (group, name, solid in its final place), for the checks."""
        return [(g, n, self._solid(w).moved(self._loc(gl) * self._loc(l))) for g, gl, items in self.groups for n, w, l, _ in items]

    def write(self, path, name, flat=False):
        top, count = cq.Assembly(name=name), 0
        for g, gl, items in self.groups:
            if not items:
                continue
            node = top if flat or g is None else cq.Assembly(name=g)
            for n, w, l, c in items:
                node.add(self._solid(w), name=n, loc=self._loc(gl) * self._loc(l) if node is top else self._loc(l), color=cq.Color(*c))
                count += 1
            if node is not top:
                top.add(node, name=g, loc=self._loc(gl))
        top.export(path)
        return count


# ---- the parts, in place, tray lowered flat -------------------------------------
class Design:
    def __init__(self, spec):
        a, n = spec["asm"], PT.num
        self.spec, self.parts = spec, spec["parts"]
        self.S, self.F, self.E, self.dp, self.pF = (n(a[k], 0, 100) * IN for k in ("S", "F", "E", "depth", "pF"))
        self.aM, self.inner, self.SL, self.sP = (n(a[k], 0, 100) * IN for k in ("aM", "inner", "SLen", "sP"))
        self.t, self.angle, self.n = n(a["tMM"], 5, 30), n(a["angle"], 0, 45), int(n(a["n"], 2, 60))
        self.scr, self.brg, self.leaf = (n(a[k], 1, 60) for k in ("scr", "brgScr", "leafScr"))
        self.ins = n(a["insert"], 1, 10)
        self.outer, self.legscr = n(a["outer"], 1, 40) * IN, n(a["legScr"], 10, 100)
        self.screw_o, self.screw_i = bool(a["screwO"]), bool(a["screwI"])      # False: a finger or dovetail joint instead
        self.rod = {k: n(v, 0, 2000) for k, v in a["rod"].items()} if a.get("rod") else None
        self.pin = n(a["pin"], 1, 200)
        self.lock_x = n(a["lockX"], 0, 100) * IN
        self.sup, self.side, self.chair = bool(a["sup"]), a["side"], a["chair"]
        self.R, self.fw = FG.ROOT_LEN * IN, self.dp / self.n
        self.brg_sink, self.stop_len = n(a["brgSink"], 0, 5), n(a["stopScr"], 1, 60)
        self.stop_sink, self.stop_x = n(a["stopSink"], 0, 60), n(a["stopX"], 0, 100) * IN
        # hardware set: "mix" (M4 + 5/16"), "in" (#8-32 + 5/16") or "mm" (M4 + M8)
        kit = a.get("hw", "mix")
        self.inch, self.m8 = kit == "in", kit == "mm"
        self.m, self.mr = ("No8-32", 2.083) if self.inch else ("M4", 2)          # machine screws: name, radius
        self.stop_n, self.stop_r = ("No4-40", 1.42) if a.get("stopN") == "#4-40" else ("M3", 1.5)
        self.clip_x, self.clip_y = (n(a["clip"][k], 0, 100) * IN for k in ("x", "y"))
        # "Left tray solid (pivot end)" and the like: a right-arm chair swaps left and right, so go by the part in brackets
        ply = {(p["name"].split("(")[1].rstrip(")") if "(" in p["name"] else p["name"]).lower(): p for p in spec["ply"]}
        self.ply = {k: self.left_hand(ply[k]) for k in ply}
        self.top = ply["saddle top plate"]
        self.H = SADDLE_TOP - self.sP                     # arm top
        self.top_z = DISC_TOP + self.t                    # deck

    @staticmethod
    def left_hand(p):
        """The plywood part as laid out for a left-arm mount. Cut files for a right-arm chair are mirrored, and
        this file mirrors the whole assembly itself, so undo that here."""
        w, m = PT.plywood(p), p.get("mir")
        return w if not m else w.mirror("YZ").translate((p["L"] * IN, 0, 0)) if m == "x" else w.mirror("XZ").translate((0, p["W"] * IN, 0))

    def lane(self, i):
        return self.pF - (i + 0.5) * self.fw

    # plywood: saddle_top_plate etc. in the assembly frame
    def size(self, length, name=None):
        name = name or self.m
        return f"{name}x{length / IN:.3g}in" if name.startswith("No") else f"{name}x{length:.0f}"

    def saddle_top(self):
        pk = [c for c in self.top["circ"] if c["l"] == "POCKET"][0]
        y = self.top["W"] - pk["y"] if self.top.get("mir") == "y" else pk["y"]
        return self.ply["saddle top plate"].rotate(O, (0, 0, 1), -90).translate((SWIVEL_X - y * IN, self.pF, SADDLE_TOP - self.sP))

    def pivot_solid(self):
        return self.ply["pivot end"].translate((0, self.pF - self.dp, DISC_TOP))

    def swivel_parts(self, b, saddle):
        """The bearing half that stays with the saddle (saddle=True), or the disc side."""
        h, q, t = 1.875 * IN, 1.625 * IN, 1.5
        at = [(SWIVEL_X + x, y) for x in (-q, q) for y in (-q, q)]

        def plate(z):
            w = box(SWIVEL_X - h, SWIVEL_X + h, -h, h, z, z + t).edges("|Z").fillet(5).cut(rod("z", 22, z - 1, z + 3, (SWIVEL_X, 0)))
            for p in at:
                w = w.cut(rod("z", 2.3, z - 1, z + 3, p))
            return w
        if saddle:
            b.hw("bearing_bottom_plate", plate(FLOOR))
            b.hw("bearing_race", tube("z", 36, 26, FLOOR + t, FLOOR + 7.9375 - t, (SWIVEL_X, 0)))
            s, nut = flat_head(2 * self.mr, self.brg, 4).rotate(O, (1, 0, 0), 180), PT.hex_prism(*((6.35, 0, 2.38) if self.inch else (7, 0, 2.2))).cut(rod("z", self.mr, -1, 4))
            for i, p in enumerate(at, 1):
                b.hw(f"{self.size(self.brg)}_flat_head_bearing_{i}", s, moved(*p, self.H + self.brg_sink))
                b.hw(f"{self.m}_thin_nut_bearing_{i}", nut, moved(*p, FLOOR + t))
            return
        b.add("swivel_disc", PT.swivel_disc(self.parts.get("swivel_disc", {})).translate((SWIVEL_X, 0, DISC_TOP - 0.25 * IN)))
        b.add("pivot_upright", CV.upright().rotate(O, (1, 0, 0), 90))
        b.hw("bearing_top_plate", plate(DISC_TOP - 0.25 * IN - t))
        z = DISC_TOP - 0.25 * IN
        btn = 6.35 if self.inch else 6
        ins, s = tube("z", 2.8, self.mr, 0, 5.7), pan_head(2 * self.mr, btn, 3.96 if self.inch else 3.8, 2.21 if self.inch else 2.2).rotate(O, (1, 0, 0), 180)
        for i, p in enumerate(at, 1):
            b.hw(f"{self.m}_insert_disc_{i}", ins, moved(*p, z))
            b.hw(f"{self.size(btn)}_button_head_{i}", s, moved(*p, z - t))
        x, s, nut = (UP_X0 + UP_X1) / 2, flat_head(2 * self.mr, 18, 4), PT.hex_prism(*((8.74, 0, 3.3) if self.inch else (7, 0, 3.2))).cut(rod("z", self.mr, -1, 4))
        for i, y in enumerate((-13.32, 13.32), 1):
            b.hw(f"{self.size(18)}_flat_head_upright_{i}", s, moved(x, y, -CV.CSK_DEEP))
            b.hw(f"{self.m}_nut_upright_{i}", nut, moved(x, y, z + 0.05))

    def clevis_parts(self, b):
        # M8 x 35 needs a second washer under the head, or its tip reaches the end of the clevis bore
        w, r, af, ln, nut = (3.2, 4, 13, 35, 8) if self.m8 else (1.6, R516, 12.7, 1.25 * IN, 8.5)
        b.add("pivot_clevis", CV.clevis().rotate(O, (1, 0, 0), 90))
        x = UP_X1 + w
        b.hw("J1_bolt_M8x35" if self.m8 else "J1_bolt_5-16x1.25", rod("x", r, x - ln, x).union(hexa("x", af, x, x + 5.3)))
        b.hw("J1_washer", tube("x", 9.5, 4.2, UP_X1, x))
        b.hw("J1_disc_spring", tube("x", 8, 4.2, CV.FLANGE_X1 + 0.05, UP_X0 - 0.05))
        b.hw("J1_nylock", hexa("x", af, 21.5 - nut, 21.5, r))
        for s, n in ((1, "front"), (-1, "back")):
            a, c = sorted((s * 23.55, s * 25.3))
            b.hw("J3_disc_spring_" + n, tube("y", 8, 4.2, a, c))

    def hinge_parts(self, b):
        y1 = IN + PT.LEAF["w"]                             # outside faces of the leaves
        ye = y1 + 1.6
        r, af, ln, nut, yh = (4, 13, 130, 8, ye + 1.6) if self.m8 else (R516, 12.7, 5 * IN, 8.5, ye)   # M8: two washers under the head
        leaf = PT.knuckle_leaf(self.parts["knuckle_leaf"]).rotate(O, (1, 0, 0), 90)
        b.add("knuckle_leaf_front", leaf, PRINT, moved(0, y1, 0))
        b.add("knuckle_leaf_back", leaf, PRINT, moved(0, -IN, 0))
        b.hw("J3_bolt_M8x130" if self.m8 else "J3_bolt_5-16x5", rod("y", r, yh - ln, yh).union(hexa("y", af, yh, yh + 5.3)))
        b.hw("J3_nylock", hexa("y", af, -ye - nut, -ye, r))
        for s, n in ((1, "front"), (-1, "back")):
            a, c = sorted((s * y1, s * (yh if s > 0 else ye)))
            b.hw("J3_washer_" + n, tube("y", 9.5, 4.2, a, c))
        s, i = pan_head(4.1, self.leaf, 4, 2.4), 0
        for y0 in (y1, -IN):
            for x, z in PT.LEAF["screws"]:
                i += 1
                b.hw(f"No8_pan_head_leaf_{i}", s, moved(x, y0 - z, self.top_z + PT.LEAF["t"]))

    def comb(self, b, first):
        """One end's fingers with their screws, inserts and rods. first = 0 pivot end, 1 free end (stowed)."""
        clr = FG.CLR
        plain = FG.finger(clr, FG.FINGER_LEN, FG.ROOT_LEN)
        lock = FG.lock_fingers(clr)[first]                 # as exported for a left-arm mount
        x0, d, end = self.S - self.R, 1, "pivot"           # root's outer end, and which way the finger points
        if first:
            plain = plain.mirror("YZ")
            x0, d, end = self.S + self.F + self.R, -1, "free"
        ins, scr = tube("z", 2.8, self.mr, 0, self.ins), flat_head(2 * self.mr, self.scr, 4)
        rods = {}
        for k, i in enumerate(range(first, self.n, 2), 1):
            y, lk = self.lane(i), i == first
            b.add(f"finger_{end}_{k}" + (("_lock_front" if first == 0 else "_lock_neighbour") if lk else ""), lock if lk else plain, FINGER, moved(x0, y, DISC_TOP))
            for j, f in enumerate((0.3, 0.75), 1):
                x = x0 + d * self.R * f
                b.hw(f"{self.size(self.scr)}_flat_head_{end}_{k}_{j}", scr, moved(x, y, self.top_z))
                b.hw(f"{self.m}_insert_{end}_{k}_{j}", ins, moved(x, y, DISC_TOP))
            if self.rod and b.hardware:
                ln = self.rod["len"]
                if lk:                                     # lock fingers always seal the rod in, and the front one is short
                    ln = self.rod["front"] if first == 0 else min(ln, math.floor(self.F - 8))
                a = sorted((x0 + d * (self.R + 4), x0 + d * (self.R + 4 + ln)))
                if ln not in rods:
                    rods[ln] = rod("x", self.rod["d"] / 2, *a, (0, 0))
                b.hw(f"rod_{end}_{k}", rods[ln], moved(0, y, DISC_TOP + self.t / 2))

    def saddle_screws(self, b):
        """Four No. 8 screws down into each glued-and-screwed leg, clear of the swivel pocket. y positions are a suggestion."""
        s = flat_head(4.1, self.legscr, 4)
        y0, y1, m, keep = self.pF - self.SL, self.pF, 0.75 * IN, 2.25 * IN + 4
        front, back = max(0, y1 - m - keep), max(0, -keep - (y0 + m))
        nf = 0 if y1 - m < keep else max(1, min(2, round(4 * front / (front + back + 1e-9))))
        ys = rodrange(y0 + m, -keep, 4 - nf) + (rodrange(keep, y1 - m, nf) if nf > 1 else [y1 - m] * nf)
        size = f"No8x{self.legscr / IN:g}"
        for i, y in enumerate(ys if self.screw_o else [], 1):
            b.hw(f"{size}_outer_leg_{i}", s, moved(ARM_X - self.sP / 2, y, SADDLE_TOP))
        a = math.radians(self.angle)                       # inner screws follow a leaning leg
        head = moved(ARM_X + self.aM + self.sP / 2 / math.cos(a) - self.sP * math.tan(a), 0, SADDLE_TOP)
        for i, y in enumerate(rodrange(y0 + m, y1 - m, 4) if self.screw_i else [], 1):
            b.hw(f"{size}_inner_leg_{i}", s, moved(0, y, 0) * head * about((0, 1, 0), -self.angle))

    def saddle(self, b):
        b.add("saddle_top_plate", self.saddle_top(), PLY)
        # both legs hang under the top plate, as they come off the cut list; any joint tabs come up through it
        w, down = self.outer, lambda x, d: cq.Location(cq.Plane((x, self.pF, self.H - d), (0, -1, 0), (-1, 0, 0)))
        b.add("saddle_outer_leg", self.ply["saddle outer leg"], PLY, down(ARM_X, w))
        x, lean = ARM_X + self.aM, lambda p: p.rotate((ARM_X + self.aM, 0, self.H), (ARM_X + self.aM, 1, self.H), -self.angle)
        cap = box(x - 500, x + 500, -1000, 1000, self.H, self.H + 500)
        if self.angle:                                     # the cap is the bevel for a leaning arm
            b.add("saddle_inner_leg", lean(box(x, x + self.sP, self.pF - self.SL, self.pF, self.H - self.inner, self.H)).cut(cap), PLY)
        else:
            b.add("saddle_inner_leg", self.ply["saddle inner leg"], PLY, down(x + self.sP, self.inner))
        rb, e = IN / 16, 5
        b.hw("rubber_outer_leg", box(ARM_X, ARM_X + rb, self.pF - self.SL + e, self.pF - e, self.H - w + 25, self.H - 2), None, RUBBER)
        pad = lean(box(x - rb, x, self.pF - self.SL + e, self.pF - e, self.H - self.inner + e, self.H - 2))
        b.hw("rubber_inner_leg", pad, None, RUBBER)
        self.saddle_screws(b)
        self.swivel_parts(b, True)

    def pivot_end(self, b):
        b.add("tray_solid_pivot_end", self.pivot_solid(), PLY)
        self.hinge_parts(b)
        self.comb(b, 0)
        # cord clip: on top, near the corner, so nothing hangs under the tray to hit the saddle
        x, y = self.clip_x, self.pF - self.dp + self.clip_y
        b.add("cord_clip", PT.cord_clip({}).rotate(O, (1, 0, 0), 90), PRINT, moved(x, y + PT.CLIP["len"] / 2, self.top_z))
        s = pan_head(4.1, self.leaf, 4, 2.4)
        for i, k in enumerate((-1, 1), 1):
            b.hw(f"No8_pan_head_clip_{i}", s, moved(x + k * PT.CLIP["scr"], y, self.top_z + PT.CLIP["t"]))
        w = FG.FINGER_W * IN - FG.CLR
        y = self.lane(0) + w / 2 + FG.dv_profile(FG.DOVETAIL_ANGLE, FG.DOVETAIL_DEPTH, FG.DOVETAIL_FILLET, FG.CLR)["d"]   # the front tongue's face
        p = (self.S + self.lock_x, DISC_TOP + self.t / 2)
        tip = self.lane(0) + w / 2 - self.pin + 0.5
        seat, z = y - self.stop_sink, DISC_TOP + self.t / 2
        b.hw(f"{self.size(self.stop_len, self.stop_n)}_travel_stop", rod("y", self.stop_r, seat - self.stop_len, seat, (self.S + self.stop_x, z)).union(rod("y", 2.75, seat, seat + 3, (self.S + self.stop_x, z))))
        b.hw("lock_pin", rod("y", 1.5875, tip, y + 3, p).union(rod("y", 5, y + 0.5, y + 3, p)))

    def free_end(self, b):
        x = self.S + self.F
        b.add("tray_solid_free_end", self.ply["free end"].translate((x, self.pF - self.dp, DISC_TOP)), PLY)
        self.comb(b, 1)
        if self.sup:
            f = PT.foot(self.parts["far_arm_foot"])
            # it prints tray side down, so turn it over
            b.add("far_arm_foot", f.rotate(O, (1, 0, 0), 180).rotate(O, (0, 0, 1), 90), PRINT, moved(x + self.S - 1.5 * IN, self.pF - self.dp + IN, DISC_TOP))
            s, fl = pan_head(4.1, self.leaf, 4, 2.4).rotate(O, (1, 0, 0), 180), self.dp - 2 * IN
            for i, k in enumerate((0.2, 0.8), 1):
                b.hw(f"No8_pan_head_foot_{i}", s, moved(x + self.S - 0.75 * IN, self.pF - self.dp + IN + fl * k, DISC_TOP - PT.FOOT_SEAT))

    def chair_body(self):
        """Low-poly chair from the measurements, one solid: two arms, seat, front rail and back."""
        c, n = self.chair, PT.num
        H, a1, a2, inside, flat, seat = (n(c[k], 0, 100) * IN for k in ("armH", "armM", "armF", "inside", "flat", "seatDrop"))
        t, sl, style = math.tan(math.radians(self.angle)), math.tan(math.radians(n(c["slope"], 0, 45))), c["style"]
        top, yf, len_, z0 = self.H, self.pF, 30 * IN, self.H - H + 1.5 * IN
        flat = min(flat, len_ - 4 * IN)

        def arm(w, x_of):
            k = max(0.0, (top - z0) * t)
            if style == "open":
                secs = [[(0, top - IN), (w, top - IN), (w, top), (0, top)]]
            elif style == "rolled":                         # a box with an eight-sided roll outside
                r = min(2.8 * IN, w * 0.42)
                q = r * math.tan(math.pi / 8)
                secs = [[(r, z0), (w + k, z0), (w, top), (r, top)],
                        [(r + q, top), (r - q, top), (0, top - r + q), (0, top - r - q), (r - q, top - 2 * r), (r + q, top - 2 * r)]]
            else:
                e = {"pillow": 0.18 * w}.get(style, 0)
                d = w * sl
                secs = [[(0, z0), (w + k, z0), (w, top - d - e), (w - e, top - d), (e, top), (0, top - e)] if e else
                        [(0, z0), (w + k, z0), (w, top - d), (0, top)]]
            out = None
            for s in secs:
                p = cq.Workplane("XZ", origin=(0, yf, 0)).polyline([(x_of(x), z) for x, z in s]).close().extrude(len_)
                out = p if out is None else out.union(p)
            if style == "open":                             # posts and a low side rail tie the board to the seat
                for y in (yf - 3 * IN, yf - len_ + 2 * IN):
                    xs = sorted((x_of(w / 2 - IN), x_of(w / 2 + IN)))
                    out = out.union(box(*xs, y, y + 2 * IN, z0, top - IN / 2))
                xs = sorted((x_of(w / 2 - IN), x_of(w + 0.5 * IN)))
                out = out.union(box(*xs, yf - len_ + 2 * IN, yf - IN, z0, z0 + 4 * IN))
                return out
            # the arm top falls away behind the flat stretch
            cut = (cq.Workplane("YZ", origin=(-200, 0, 0)).polyline([(yf - flat, top), (yf - len_ - 1, top - 2.5 * IN), (yf - len_ - 1, top + 50), (yf - flat, top + 50)])
                   .close().extrude(4000))
            return out.cut(cut)
        x1, x2 = ARM_X + a1, ARM_X + a1 + inside
        body = arm(a1, lambda x: ARM_X + x).union(arm(a2, lambda x: x2 + a2 - x))
        st = top - seat
        body = body.union(box(x1 - 1, x2 + 1, yf - 25 * IN, yf - 0.6 * IN, max(z0, st - 5.5 * IN), st))
        body = body.union(box(x1 - 1, x2 + 1, yf - 25 * IN, yf - 2 * IN, z0, st - 1))
        back = cq.Workplane("YZ", origin=(x1 - 1, 0, 0)).polyline(
            [(yf - 20 * IN, z0 + 1), (yf - 20 * IN, st), (yf - 20 * IN - (top + 20 * IN - st) * 0.176, top + 20 * IN),
             (yf - 26 * IN - (top + 20 * IN - st) * 0.176, top + 20 * IN), (yf - 27 * IN, z0 + 1)]).close().extrude(x2 - x1 + 2)
        return body.union(back)

    def loose(self, b):
        """Parts with no set place in the stowed tray, laid out on the floor in front of the chair."""
        P, z = self.parts, self.H - PT.num(self.chair["armH"], 0, 100) * IN
        rows = []
        if "foot_shim" in P:
            rows.append(("foot_shim", PT.foot_shim(P["foot_shim"]), 1, PRINT))
        for k in ("stand_riser_pivot_side", "stand_riser_far_side", "stand_stop_pivot_side", "stand_stop_far_side", "cupholder"):
            if k in P:
                rows.append((k, PT.PRINTED[k](P[k]), 1, FINGER))
        keys = (4 if "stand_riser_far_side" in P else 0) + ("cupholder" in P)
        if keys:
            rows.append(("twist_key", PT.twist_key(P["twist_key"]), keys, PRINT))
        x = ARM_X
        for name, w, n, c in rows:
            bb = w.val().BoundingBox()
            for i in range(n):
                b.add(name + (f"_{i + 1}" if n > 1 else ""), w, c, moved(x - bb.xmin, self.pF + 8 * IN - bb.ymin, z - bb.zmin))
                x += bb.xlen + 15


def full(D, hardware=True, chair=True):
    """The whole build, stowed: slid in, hinge up 90 degrees, flipped 180 over the front."""
    b = Build(hardware, D.side == "R")
    flip = about((1, 0, 0), 180)
    hang = flip * about((0, 1, 0), -90)
    b.group("saddle"); D.saddle(b)
    b.group("swivel"); D.swivel_parts(b, False)
    b.group("clevis", flip); D.clevis_parts(b)
    b.group("tray_pivot_end", hang); D.pivot_end(b)
    b.group("tray_free_end", hang); D.free_end(b)
    b.group("loose_parts"); D.loose(b)
    if chair:
        b.group(None); b.add("chair_mockup", D.chair_body(), CHAIR)
    return b


def pivot(D, hardware=True):
    """Lazy Susan and two-axis pivot, tray lowered flat."""
    b = Build(hardware, D.side == "R")
    b.group("pivot")
    b.add("saddle_top_plate", D.saddle_top(), PLY)
    D.swivel_parts(b, True)
    D.swivel_parts(b, False)
    D.clevis_parts(b)
    b.add("tray_solid_pivot_end", D.pivot_solid(), PLY)
    D.hinge_parts(b)
    return b


def meant(a, b):
    """Overlaps that belong there: wood screws and bearing screws bite into plywood that has no hole on
    the cut list (you drill it at assembly), the stop screw cuts its thread in the front lock finger, and the rubber squeezes into the arm."""
    s = {a, b}
    return any(n.startswith("No8") and not n.startswith("No8-32") for n in s) or (any("travel_stop" in n for n in s) and any("_lock_front" in n for n in s)) or (any("flat_head_bearing" in n for n in s) and "saddle_top_plate" in s) \
        or (any(n.startswith("rubber") for n in s) and "chair_mockup" in s)


def overlaps(b, least=0.5):
    """Pairs of parts that share more than `least` mm3 and shouldn't."""
    P = [(g, n, s, s.BoundingBox()) for g, n, s in b.placed()]
    out = []
    for i, (g, n, s, q) in enumerate(P):
        for h, m, r, w in P[i + 1:]:
            if q.xmin < w.xmax and w.xmin < q.xmax and q.ymin < w.ymax and w.ymin < q.ymax and q.zmin < w.zmax and w.zmin < q.zmax:
                v = s.intersect(r).Volume()
                if v > least and not meant(n, m):
                    out.append((n, m, round(v, 1)))
    return out


def main():
    ap = argparse.ArgumentParser(description="Arm's Reach positioned STEP assemblies")
    ap.add_argument("out")
    ap.add_argument("spec")
    ap.add_argument("--which", choices=["full", "pivot", "both"], default="both")
    ap.add_argument("--no-hardware", action="store_true", help="only the 3D printed and plywood parts")
    ap.add_argument("--no-chair", action="store_true", help="leave the chair mockup out")
    ap.add_argument("--check", action="store_true", help="list every pair of parts that overlap (slower)")
    # the same finger options as fingers.py
    for k in ("length", "pitch", "thickness", "clearance", "overlap", "angle", "depth", "fillet", "rod"):
        ap.add_argument("--" + k, type=float)
    ap.add_argument("--rod-method", choices=["pause", "bore"])
    ap.add_argument("--side", choices=["L", "R"])
    a = ap.parse_args()
    for k, g in dict(length="FINGER_LEN", pitch="FINGER_W", clearance="CLR", overlap="OVERLAP", angle="DOVETAIL_ANGLE", depth="DOVETAIL_DEPTH",
                     fillet="DOVETAIL_FILLET", rod="ROD_D", rod_method="ROD_METHOD", side="SIDE").items():
        if getattr(a, k) is not None:
            setattr(FG, g, getattr(a, k))
    if a.thickness is not None:
        FG.FINGER_T = a.thickness / IN
    with open(a.spec, encoding="utf-8") as f:
        spec = json.load(f)
    if "asm" not in spec:
        sys.exit("the spec file has no assembly data: download it again from the current page")
    os.makedirs(a.out, exist_ok=True)
    FG.SIDE = "L"                                          # laid out left, mirrored for a right-arm mount
    D, end = Design(spec), "-no-hardware" if a.no_hardware else ""
    for which in ("full", "pivot"):
        if a.which not in (which, "both"):
            continue
        b = full(D, not a.no_hardware, not a.no_chair) if which == "full" else pivot(D, not a.no_hardware)
        name = f"arms-reach-{which}-assembly{end}"
        n = b.write(os.path.join(a.out, name + ".step"), name, flat=which == "pivot")
        print(f"{name}: {n} parts in place, " + ("stowed" if which == "full" else "tray lowered flat"), flush=True)
        if a.check:
            bad = overlaps(b)
            for p, q, v in bad:
                print(f"  overlap {p} / {q}: {v} mm3", flush=True)
            print(f"  {len(bad)} unexpected overlaps", flush=True)


if __name__ == "__main__":
    main()
