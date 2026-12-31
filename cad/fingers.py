# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: sliding finger parts (CadQuery).

Generates the left-comb finger, the right-comb finger (mirror), a
five-clearance fit test, with a rod a short rod test, and the two lock
fingers: a front finger with a pin hole right through it and its neighbour
with a stowed hole and an extended hole. The lock fingers also carry the
travel stop: an M3 screw through the front one, its tip in a slot in the
neighbour's tongue. Neighbouring
fingers lock together with a dovetail on their side faces, so the deck stays
flat. All geometry is driven by the parameters below, which match the guide's
Parameters tab. Output in millimetres.
"""
import math
import cadquery as cq

IN = 25.4

# ---- parameters (inches unless noted) -----------------------------------
FINGER_W = 1.2         # pitch across the tray depth (TrayDepth / FingerCount)
FINGER_T = 0.5         # same as the tray plywood, as measured (--thickness, in mm)
FINGER_LEN = 11.4      # exposed length (Extension + MinOverlap)
ROOT_LEN = 1.25        # half-lap root that sits under the plywood lip
CLR = 0.15             # mm, side clearance between neighbours (pick yours with the fit test)
FIT_CLEARANCES = (0.1, 0.15, 0.2, 0.3, 0.4)  # mm, one fit test pair each
INSERT_D = 5.6         # mm, heat-set insert hole (M4 x 5.7), pressed from below
TIP_CHAMFER = 1.0      # mm, lead-in on the free end
ROD_D = 4.7625         # mm, stiffener rod diameter (0 = none). 3/16" = 4.7625
ROD_METHOD = "pause"   # "pause" (sealed channel, drop the rod in at a print pause) or "bore" (open at the tip)
ROD_CLR = 0.2          # mm, radial clearance around the rod
OVERLAP = 3.0          # in, finger overlap at full extension (FingerMinimumOverlap, after bed trimming)
SIDE = "L"             # chair arm the tray mounts on; the default chair is a left mount
LOCK_R = 1.75          # mm, finger lock pin hole radius (1/8" pin, LockHoleDiameter 3.5)
LOCK_WALL = 2.5        # mm, plastic kept between a blind lock hole and the rod channel

# ---- dovetail joint (mm). Keep identical to index.html: dvProfile, dvSection, filletPts
DOVETAIL_ANGLE = 40.0  # degrees, flank angle off square; also the print overhang from horizontal
DOVETAIL_DEPTH = 3.0   # how far the tongue sticks out of the finger face
DOVETAIL_FILLET = 0.5  # tongue corner radius (groove floor gets r + clearance; neck and groove lip stay square); 0 = sharp
DV_SKIN = 1.6          # plastic left above and below the groove; the neck takes the rest
DV_NECK_MIN = 3.0
DV_SKIN_MIN = 1.2


def dv_profile(a, d, r, c):
    """Return the dovetail numbers for flank angle a, depth d, fillet r and clearance c."""
    a = min(60.0, max(15.0, a))
    d = min(4.0, max(1.0, d))
    r = min(1.5, max(0.0, r))
    t = FINGER_T * IN
    rad = math.radians(a)
    ta, se = math.tan(rad), 1 / math.cos(rad)
    g = c * (ta + se)                 # how far the groove mouth sits past the neck
    d_req, r_req, limited = d, r, False
    neck = max(DV_NECK_MIN, t - 2 * DV_SKIN - 2 * d * ta - 2 * g)
    skin = (t - neck - 2 * d * ta - 2 * g) / 2
    if skin < DV_SKIN_MIN:
        skin = DV_SKIN_MIN
        d = (t - neck - 2 * skin - 2 * g) / (2 * ta)
        limited = True
    T = math.tan(math.radians(90 + a) / 2)
    cap = d * ta
    r = min(r, d * se / (2 * T), (neck + 2 * cap) / (2 * T))
    lock = dv_lock(a, d, r, c, neck, cap, g)
    return dict(a=a, d=d, r=r, d_req=d_req, r_req=r_req, cap=cap, neck=neck, skin=skin, g=g, limited=limited, lock=lock)


def dv_lock(a, d, r, c, neck, cap, g):
    """How far the tongue's widest point overlaps the groove lip (mm). Above 0 the fingers
    can't pull apart sideways; the fillet on the tongue tip eats into it. The lip is square."""
    rad = math.radians(a)
    k = 1 / math.sin(math.radians(90 - a) / 2)   # corner to arc centre, per mm of radius
    def bis_z(u, v):
        sx, sz = u[0] + v[0], u[1] + v[1]
        return sz / math.hypot(sx, sz)
    low = -neck / 2 - cap                          # tongue tip, bottom corner
    if r > 0:
        low += bis_z((-math.cos(rad), math.sin(rad)), (0, 1)) * r * k - r
    top = -neck / 2 - g                            # groove lip of the neighbour
    return top - low


def dv_section(w, dv, c):
    """Finger cross-section corners (y across, z up) and the fillet radius at each.
    Tongue on +Y, groove on -Y. The groove is the neighbour's tongue grown by c.
    Tongue tips and groove floor are filleted; the tongue's neck and the groove lip are square."""
    t = FINGER_T * IN
    zc, n = t / 2, dv["neck"] / 2
    d, cap, g, r = dv["d"], dv["cap"], dv["g"], dv["r"]
    rg = r + c
    pts = [(-w / 2, 0), (w / 2, 0), (w / 2, zc - n), (w / 2 + d, zc - n - cap), (w / 2 + d, zc + n + cap),
           (w / 2, zc + n), (w / 2, t), (-w / 2, t), (-w / 2, zc + n + g), (-w / 2 + d, zc + n + cap + g),
           (-w / 2 + d, zc - n - cap - g), (-w / 2, zc - n - g)]
    return pts, [0, 0, 0, r, r, 0, 0, 0, 0, rg, rg, 0]


def fillet(P, radii):
    """Round each corner; a radius is capped so its tangent stays within half of each edge.
    Returns a list of ('line', end) and ('arc', mid, end) segments starting at segs[0][1]."""
    N, segs = len(P), []
    for i in range(N):
        p, a, b = P[i], P[i - 1], P[(i + 1) % N]
        la, lb = math.dist(a, p), math.dist(b, p)
        u = ((a[0] - p[0]) / la, (a[1] - p[1]) / la)
        v = ((b[0] - p[0]) / lb, (b[1] - p[1]) / lb)
        th = math.acos(max(-1.0, min(1.0, u[0] * v[0] + u[1] * v[1])))
        r = radii[i]
        if r <= 1e-6 or th > math.pi - 1e-6:
            segs.append(("pt", p))
            continue
        tl = r / math.tan(th / 2)
        tm = min(la, lb) / 2
        if tl > tm:
            tl = tm
            r = tl * math.tan(th / 2)
        t1 = (p[0] + u[0] * tl, p[1] + u[1] * tl)
        t2 = (p[0] + v[0] * tl, p[1] + v[1] * tl)
        bl = math.hypot(u[0] + v[0], u[1] + v[1])
        h = r / math.sin(th / 2)
        cx, cy = p[0] + (u[0] + v[0]) / bl * h, p[1] + (u[1] + v[1]) / bl * h
        mx, my = (t1[0] + t2[0]) / 2 - cx, (t1[1] + t2[1]) / 2 - cy
        ml = math.hypot(mx, my)
        segs.append(("arc", t1, (cx + mx / ml * r, cy + my / ml * r), t2))
    return segs


def section_wp(w, dv, c, x0):
    pts, radii = dv_section(w, dv, c)
    segs = fillet(pts, radii)
    start = segs[0][1]
    wp = cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(*start)
    last = start
    for k, s in enumerate(segs):
        if k and math.dist(s[1], last) > 1e-6:
            wp = wp.lineTo(*s[1])
        last = s[1]
        if s[0] == "arc":
            wp = wp.threePointArc(s[2], s[3])
            last = s[3]
    return wp.close()


def lock_depth(clr=CLR):
    """Depth of the neighbour's blind lock holes, from its body face (LockHoleDepth)."""
    w = FINGER_W * IN - clr
    return max(4.0, min(10.0, w / 2 - ((ROD_D / 2 + ROD_CLR) if ROD_D > 0 else 0) - LOCK_WALL))


def stop_of(clr=CLR):
    """Travel stop: an M3 cap screw in from the front face of the front lock finger, 12 mm behind the pin hole.
    Its tip rides in a slot along the neighbour's tongue and meets the slot's end at full extension.
    Same numbers as stopOf() in index.html. Millimetres; y values are measured from the finger's middle."""
    dv, w = dv_profile(DOVETAIL_ANGLE, DOVETAIL_DEPTH, DOVETAIL_FILLET, clr), FINGER_W * IN - clr
    L, ov, h, ta = FINGER_LEN * IN, OVERLAP * IN, 1.7, math.tan(math.radians(dv["a"]))
    sd = min(2.2, max(1.2, 2.2 if dv["neck"] >= 2 * h + 1.5 else dv["d"] - (2 * h + 1.5 - dv["neck"]) / (2 * ta)))
    reach = w + clr + sd - 0.3
    screw = next((k for k in (50, 45, 40, 35, 30, 25, 20, 16, 12, 10, 8, 6) if reach - k >= 3.4), 6)
    tip = ov / 2 + 12
    return dict(h=h, sd=sd, screw=screw, sink=reach - screw, x=L - tip, seat=w / 2 + dv["d"] - (reach - screw),
                bite=-w / 2 + dv["d"] + min(10, screw - 4), slot=w / 2 + dv["d"] - sd, u0=ov / 2, u1=tip + L - ov + 1.7)


def finger(clr=CLR, length_in=FINGER_LEN, root_in=ROOT_LEN, holes=True, marks=0, lock=None, slot=None):
    """lock: list of (x, a_min[, radius]) pin holes across the finger at mid thickness, x in mm from the body start,
    a_min where a blind hole stops (None = right through). A lock finger always uses the sealed (pause)
    rod channel, and a through hole stops the rod short of it.
    slot: (x0, x1, half height, a_min), the travel stop's slot along the tongue."""
    w = FINGER_W * IN - clr          # body width, so neighbours sit clr apart
    t = FINGER_T * IN
    L = length_in * IN
    R = root_in * IN
    zc = t / 2
    dv = dv_profile(DOVETAIL_ANGLE, DOVETAIL_DEPTH, DOVETAIL_FILLET, clr)
    body = section_wp(w, dv, clr, R).extrude(L)

    lock = lock or []
    bore = ROD_METHOD == "bore" and not lock
    if ROD_D > 0 and holes:
        rh = ROD_D / 2 + ROD_CLR
        x0, x1 = R + 3, (R + L if bore else R + L - 3)
        for x, a_min, *_ in lock:
            if a_min is None:
                x1 = min(x1, R + x - LOCK_R - 3)
        if bore:   # teardrop, prints without support, open at the tip
            s = math.sqrt(0.5)
            prof = (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(rh, zc)
                    .threePointArc((0, zc - rh), (-rh, zc)).lineTo(-rh * s, zc + rh * s)
                    .lineTo(0, zc + rh * 2 * s).lineTo(rh * s, zc + rh * s).close())
            x1 += 1
        else:                      # U channel with a flat roof that bridges over the rod
            prof = (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(rh, zc)
                    .threePointArc((0, zc - rh), (-rh, zc)).lineTo(-rh, zc + rh).lineTo(rh, zc + rh).close())
        body = body.cut(prof.extrude(x1 - x0))

    # finger lock pin holes, along Y (across the finger) from beyond the +Y tongue
    for x, a_min, *r in lock:
        y0 = w / 2 + 5
        y1 = -w / 2 - 5 if a_min is None else a_min
        body = body.cut(cq.Workplane(obj=cq.Solid.makeCylinder(r[0] if r else LOCK_R, y0 - y1, cq.Vector(R + x, y0, zc), cq.Vector(0, -1, 0))))

    if slot:
        x0, x1, h, a_min = slot
        body = body.cut(cq.Workplane("XY").box(x1 - x0, w, 2 * h, centered=(False, False, True)).translate((R + x0, a_min, zc)))

    # lead-in chamfer on the free end
    try:
        body = body.faces(">X").edges("|Y").chamfer(TIP_CHAMFER)
    except Exception:
        pass

    if R > 0:
        # half-lap root: a plain bottom-half bar that sits in the plywood rabbet, with two inserts
        root = cq.Workplane("XY").box(R + 0.02, w, t / 2, centered=(False, True, False))
        if holes:
            for x in (R * 0.3, R * 0.75):
                root = root.cut(cq.Workplane("XY").circle(INSERT_D / 2).extrude(t).translate((x, 0, -1)))
        body = body.union(root)

    # identification dimples on the top face (fit test only)
    for i in range(marks):
        body = body.cut(cq.Workplane("XY").circle(1.2).extrude(1.0).translate((R + 8 + i * 5, 0, t - 0.6)))
    return body


def lock_fingers(clr=CLR):
    """Front lock finger (pivot end) and its neighbour (free end), oriented like finger_left/right for SIDE.
    Seen from above with the tray's front edge (+Y) away from you, a left-arm mount has the pivot on the left (-X)."""
    w, L, ov = FINGER_W * IN - clr, FINGER_LEN * IN, OVERLAP * IN
    st = stop_of(clr)
    front = finger(clr, FINGER_LEN, ROOT_LEN, lock=[(L - ov / 2, None), (st["x"], None, 1.3), (st["x"], st["bite"], 1.7), (st["x"], st["seat"], 3.1)])
    nb = finger(clr, FINGER_LEN, ROOT_LEN, lock=[(ov / 2, w / 2 - lock_depth(clr)), (L - ov / 2, w / 2 - lock_depth(clr))],
                slot=(st["u0"], st["u1"], st["h"], st["slot"]))
    return (front, nb.mirror("YZ")) if SIDE == "L" else (front.mirror("YZ"), nb)


def check_lock(clr=CLR):
    """Pin volume inside the lock fingers (mm^3) at travel 0, full and half: expect 0, 0 and > 0."""
    w, L, ov, R = FINGER_W * IN - clr, FINGER_LEN * IN, OVERLAP * IN, ROOT_LEN * IN
    E = L - ov
    front, nb = lock_fingers(clr)
    s = 1 if SIDE == "L" else -1                 # the free comb slides toward +X for a left mount
    xp = R + L - ov / 2 if SIDE == "L" else -(R + L - ov / 2)
    pin_len = w + clr + lock_depth(clr) - 0.3
    pin = cq.Workplane(obj=cq.Solid.makeCylinder(1.5875, pin_len + 3, cq.Vector(xp, w / 2 + 3, FINGER_T * IN / 2), cq.Vector(0, -1, 0)))
    out = []
    for e in (0.0, E, E / 2):
        # neighbour body over the front finger's body, one pitch behind (-Y), then slid out by e
        shift = (2 * R + L + s * e) if SIDE == "L" else (-(2 * R + L) + s * e)
        n = nb.translate((shift, -FINGER_W * IN, 0))
        vol = 0.0
        for part in (front, n):
            try:
                vol += pin.intersect(part).val().Volume()
            except Exception:
                pass
        out.append(vol)
    return out


def check_stop(clr=CLR):
    """Stop screw against the neighbour (mm^3): at eleven travels from closed to full (expect all 0) and 1 mm past full (> 0)."""
    L, R, st = FINGER_LEN * IN, ROOT_LEN * IN, stop_of(clr)
    E, s = L - OVERLAP * IN, 1 if SIDE == "L" else -1
    front, nb = lock_fingers(clr)
    tip = st["seat"] - st["screw"]
    screw = cq.Workplane(obj=cq.Solid.makeCylinder(1.5, st["screw"], cq.Vector(s * (R + st["x"]), tip, FINGER_T * IN / 2), cq.Vector(0, 1, 0)))
    vol = lambda e: sum(v.Volume() for v in screw.intersect(nb.translate((s * (2 * R + L + e), -FINGER_W * IN, 0))).vals())
    clash = sum(v.Volume() for v in front.intersect(nb.translate((s * (2 * R + L + E / 3), -FINGER_W * IN, 0))).vals())
    return max(vol(E * i / 10) for i in range(11)), vol(E + 1), clash


def check_mate(clr, dy=0.0, dz=0.0):
    """Place two neighbours side by side and report interference (mm^3).
    dy pulls them apart sideways, dz lifts one: a captive dovetail collides both ways."""
    a = finger(clr, 2.0, 0, holes=False)
    b = finger(clr, 2.0, 0, holes=False).translate((0, FINGER_W * IN + dy, dz))
    try:
        return a.intersect(b).val().Volume()
    except Exception:
        return 0.0


def min_gap(clr):
    a = finger(clr, 2.0, 0, holes=False)
    b = finger(clr, 2.0, 0, holes=False).translate((0, FINGER_W * IN, 0))
    return a.val().distance(b.val())


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Arm's Reach dovetail fingers")
    ap.add_argument("out", nargs="?", default=".")
    ap.add_argument("--angle", type=float, default=DOVETAIL_ANGLE, help="dovetail flank angle off square, degrees (15-60)")
    ap.add_argument("--depth", type=float, default=DOVETAIL_DEPTH, help="dovetail tongue depth, mm (1-4)")
    ap.add_argument("--fillet", type=float, default=DOVETAIL_FILLET, help="dovetail fillet radius, mm (0 = sharp)")
    ap.add_argument("--rod", type=float, default=ROD_D, help="rod diameter in mm, 0 = none")
    ap.add_argument("--rod-method", choices=["pause", "bore"], default=ROD_METHOD)
    ap.add_argument("--length", type=float, default=FINGER_LEN, help="exposed finger length, inches")
    ap.add_argument("--pitch", type=float, default=FINGER_W, help="finger pitch, inches")
    ap.add_argument("--thickness", type=float, default=FINGER_T * IN, help="finger thickness in mm: the measured thickness of your tray plywood (9-19.05)")
    ap.add_argument("--clearance", type=float, default=CLR, help="finger side clearance in mm, from your fit test")
    ap.add_argument("--overlap", type=float, default=OVERLAP, help="finger overlap at full extension, inches (sets the lock holes)")
    ap.add_argument("--side", choices=["L", "R"], default=SIDE, help="chair arm the tray mounts on (sets which way the lock fingers face)")
    ap.add_argument("--no-check", action="store_true", help="skip the interference checks")
    a = ap.parse_args()
    out = a.out
    DOVETAIL_ANGLE, DOVETAIL_DEPTH, DOVETAIL_FILLET = a.angle, a.depth, a.fillet
    ROD_D, ROD_METHOD, FINGER_LEN, FINGER_W, CLR = a.rod, a.rod_method, a.length, a.pitch, a.clearance
    OVERLAP, SIDE = a.overlap, a.side
    if not 9 <= a.thickness <= 19.05:
        ap.error("--thickness must be 9 to 19.05 mm")
    FINGER_T = a.thickness / IN

    left = finger(CLR, FINGER_LEN, ROOT_LEN)
    right = left.mirror("YZ")
    cq.exporters.export(left, f"{out}/finger_left.step")
    cq.exporters.export(right, f"{out}/finger_right.step")
    cq.exporters.export(left, f"{out}/finger_left.stl", tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(right, f"{out}/finger_right.stl", tolerance=0.05, angularTolerance=0.1)

    # lock fingers: the pin goes through the front finger into the neighbour, stowed or fully out
    lf, ln = lock_fingers(CLR)
    for name, part in (("finger_lock_front", lf), ("finger_lock_neighbour", ln)):
        cq.exporters.export(part, f"{out}/{name}.step")
        cq.exporters.export(part, f"{out}/{name}.stl", tolerance=0.05, angularTolerance=0.1)

    # rod test: a short finger section with the same rod channel, to check the rod fit
    # and the print pause before committing to the full-length fingers
    if ROD_D > 0:
        rod_test = finger(CLR, 3.0, 0, holes=True)
        cq.exporters.export(rod_test, f"{out}/rod_test.step")
        cq.exporters.export(rod_test, f"{out}/rod_test.stl", tolerance=0.05, angularTolerance=0.1)

    # fit test: one pair per clearance, 3 in long
    # dimples on the left piece: 1 = 0.1, 2 = 0.15, 3 = 0.2, 4 = 0.3, 5 = 0.4 mm
    plate = None
    for i, c in enumerate(FIT_CLEARANCES):
        l = finger(c, 3.0, 0, holes=False, marks=i + 1).translate((0, i * 40, 0))
        r = finger(c, 3.0, 0, holes=False).mirror("YZ").translate((2 * 3.0 * IN + 15, i * 40, 0))
        plate = l if plate is None else plate.union(l)
        plate = plate.union(r)
    cq.exporters.export(plate, f"{out}/fit_test.step")
    cq.exporters.export(plate, f"{out}/fit_test.stl", tolerance=0.05, angularTolerance=0.1)

    dv = dv_profile(DOVETAIL_ANGLE, DOVETAIL_DEPTH, DOVETAIL_FILLET, CLR)
    print(f"dovetail {dv['a']:.0f} deg, depth {dv['d']:.2f} mm, fillet {dv['r']:.2f} mm: neck {dv['neck']:.2f} mm, "
          f"skins {dv['skin']:.2f} mm, capture {dv['cap']:.2f} mm, lock {dv['lock']:.2f} mm" + (" (depth limited)" if dv["limited"] else ""))
    if not a.no_check:
        for c in sorted(set(FIT_CLEARANCES) | {CLR}):  # the fit test clearances plus yours
            print(f"clearance {c} mm: interference {check_mate(c):.4f} mm^3, min gap {min_gap(c):.3f} mm, "
                  f"pulled apart 1 mm: {check_mate(c, dy=1.0):.1f} mm^3, lifted 1 mm: {check_mate(c, dz=1.0):.1f} mm^3")
        v0, v1, vh = check_lock(CLR)
        print(f"lock pin in the fingers: stowed {v0:.4f} mm^3, fully out {v1:.4f} mm^3, half way {vh:.1f} mm^3 (blocked)")
        st, (s0, s1, sc) = stop_of(CLR), check_stop(CLR)
        print(f"travel stop, M3 x {st['screw']}, head {st['sink']:.1f} mm deep: closed to fully out {s0:.4f} mm^3, 1 mm past {s1:.1f} mm^3 (blocked), fingers {sc:.4f} mm^3")
    bb = left.val().BoundingBox()
    print(f"finger bbox mm: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
