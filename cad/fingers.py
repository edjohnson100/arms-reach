# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: sliding finger parts (CadQuery).

Generates the left-comb finger, the right-comb finger (mirror), and a
three-clearance fit test. All geometry is driven by the parameters below,
which match the guide's Parameters tab. Output in millimetres.
"""
import math
import sys
import cadquery as cq

IN = 25.4

# ---- parameters (inches unless noted) -----------------------------------
FINGER_W = 0.75        # pitch across the tray depth (TrayDepth / FingerCount)
FINGER_T = 0.5         # same as the plywood
FINGER_LEN = 11.4      # exposed length (Extension + MinOverlap)
ROOT_LEN = 1.25        # half-lap root that sits under the plywood lip
CLR = 0.15             # mm, side clearance between neighbours (pick yours with the fit test)
FIT_CLEARANCES = (0.1, 0.15, 0.2, 0.3, 0.4)  # mm, one fit test pair each
TONGUE_P = 2.0         # mm, tongue protrusion from the finger face
TONGUE_BASE = 3.2      # mm, half-height of the tongue where it meets the face
INSERT_D = 5.6         # mm, heat-set insert hole (M4 x 5.7), pressed from below
TIP_CHAMFER = 1.0      # mm, lead-in on the free end
JOINT = "hook"         # "hook" (captive, default) or "simple" (45 degree tongue and groove)
# hook profile, mm (z measured from the finger's mid-height)
HOOK_TB = 4.2          # tongue underside starts this far below mid-height, rises at 45 degrees
HOOK_TP = 4.0          # tongue protrusion
HOOK_NECK = 0.6        # neck top above mid-height (neck is about 2.6 mm thick at the lip)
HOOK_LIP = 2.2         # lip top above mid-height (lip stands 1.6 mm over the neck)
HOOK_LW = 1.8          # lip width at the tip
HOOK_CH = 0.5          # 45 degree chamfer on the lip's outer top corner
ROD_D = 0.0            # mm, stiffener rod diameter (0 = none). 3/16" = 4.7625
ROD_METHOD = "pause"   # "pause" (sealed channel, drop the rod in at a print pause) or "bore" (open at the tip)
ROD_CLR = 0.2          # mm, radial clearance around the rod

def hook_male(zc):
    """Tongue outline as (u, z): u = distance out from the finger's own face."""
    zb, tp, zn, zl, lw, ch = zc - HOOK_TB, HOOK_TP, zc + HOOK_NECK, zc + HOOK_LIP, HOOK_LW, HOOK_CH
    return [(0, zb), (tp, zb + tp), (tp, zl - ch), (tp - ch, zl), (tp - lw, zl), (tp - lw, zn), (0, zn)]

def hook_cavity(zc, c):
    """Groove outline as (v, z): v = distance into this finger from its face.
    It is the neighbour's tongue grown by c on every face, shifted by the c gap."""
    zb, tp, zn, zl, lw, ch, s2 = zc - HOOK_TB, HOOK_TP, zc + HOOK_NECK, zc + HOOK_LIP, HOOK_LW, HOOK_CH, math.sqrt(2)
    return [(0, zb - c * s2 + c), (tp, zb - c * s2 + tp + c), (tp, zl - ch + c * s2 - c),
            (tp - ch + c * s2 - 2 * c, zl + c), (tp - lw - 2 * c, zl + c), (tp - lw - 2 * c, zn + c), (0, zn + c)]

def finger(clr=CLR, length_in=FINGER_LEN, root_in=ROOT_LEN, holes=True, marks=0):
    w = FINGER_W * IN - clr          # body width, so neighbours sit clr apart
    t = FINGER_T * IN
    L = length_in * IN
    R = root_in * IN
    zc = t / 2
    tb, tp = TONGUE_BASE, TONGUE_P
    tt = tb - tp                     # 45 degree flanks: half-height at the tip

    body = cq.Workplane("XY").box(R + L, w, t, centered=(False, True, False))
    if JOINT == "hook":
        m = hook_male(zc)
        pts = [(w / 2 - 0.01, m[0][1] - 0.01)] + [(w / 2 + u, z) for u, z in m[1:-1]] + [(w / 2 - 0.01, m[-1][1])]
        body = body.union(cq.Workplane("YZ", origin=(R, 0, 0)).polyline(pts).close().extrude(L))
        cv = hook_cavity(zc, clr)
        pts = [(-w / 2 - 0.5, cv[0][1] - 0.5)] + [(-w / 2 + v, z) for v, z in cv[1:-1]] + [(-w / 2 - 0.5, cv[-1][1])]
        body = body.cut(cq.Workplane("YZ", origin=(-1, 0, 0)).polyline(pts).close().extrude(R + L + 2))
        return finish(body, w, t, L, R, holes, marks, zc)

    # tongue on +Y, over the exposed length only (the root sits in the rabbet)
    tongue = (cq.Workplane("YZ", origin=(R, 0, 0))
              .polyline([(w / 2 - 0.01, zc - tb), (w / 2 + tp, zc - tt),
                         (w / 2 + tp, zc + tt), (w / 2 - 0.01, zc + tb)]).close()
              .extrude(L))
    body = body.union(tongue)

    # groove on -Y: the neighbour's tongue offset outward by clr on every face
    s2 = clr * math.sqrt(2)
    gb = tb + s2
    gd = tp + clr
    gt = max(0.4, gb - gd)
    groove = (cq.Workplane("YZ", origin=(-1, 0, 0))
              .polyline([(-w / 2 - 0.5, zc - gb - 0.5), (-w / 2 + gd, zc - gt),
                         (-w / 2 + gd, zc + gt), (-w / 2 - 0.5, zc + gb + 0.5)]).close()
              .extrude(R + L + 2))
    body = body.cut(groove)

    return finish(body, w, t, L, R, holes, marks, zc)

def finish(body, w, t, L, R, holes, marks, zc):
    if ROD_D > 0 and holes:
        rh = ROD_D / 2 + ROD_CLR
        x0, x1 = R + 3, (R + L if ROD_METHOD == "bore" else R + L - 3)
        if ROD_METHOD == "bore":   # teardrop, prints without support, open at the tip
            s = math.sqrt(0.5)
            prof = (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(rh, zc)
                    .threePointArc((0, zc - rh), (-rh, zc)).lineTo(-rh * s, zc + rh * s)
                    .lineTo(0, zc + rh * 2 * s).lineTo(rh * s, zc + rh * s).close())
            x1 += 1
        else:                      # U channel with a flat roof that bridges over the rod
            prof = (cq.Workplane("YZ", origin=(x0, 0, 0)).moveTo(rh, zc)
                    .threePointArc((0, zc - rh), (-rh, zc)).lineTo(-rh, zc + rh).lineTo(rh, zc + rh).close())
        body = body.cut(prof.extrude(x1 - x0))
    if R > 0:
        # half-lap: remove the top half of the root
        body = body.cut(cq.Workplane("XY").box(R, w + 10, t / 2,
                        centered=(False, True, False)).translate((0, 0, t / 2)))
        if holes:
            for x in (R * 0.3, R * 0.75):
                body = body.cut(cq.Workplane("XY").circle(INSERT_D / 2)
                                .extrude(t).translate((x, 0, -1)))

    # lead-in chamfer on the free end
    try:
        body = body.faces(">X").edges("|Y").chamfer(TIP_CHAMFER)
    except Exception:
        pass

    # identification dimples on the top face (fit test only)
    for i in range(marks):
        body = body.cut(cq.Workplane("XY").sphere(1.2)
                        .translate((R + 8 + i * 5, 0, t)))
    return body

def check_mate(clr, pull=0.0):
    """Place two neighbours side by side and report interference (mm^3).
    pull > 0 drags them apart sideways: a captive joint shows interference."""
    a = finger(clr, 2.0, 0, holes=False)
    b = finger(clr, 2.0, 0, holes=False).translate((0, FINGER_W * IN + pull, 0))
    inter = a.intersect(b)
    try:
        v = inter.val().Volume()
    except Exception:
        v = 0.0
    return v

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Recliner tray fingers")
    ap.add_argument("out", nargs="?", default=".")
    ap.add_argument("--joint", choices=["hook", "simple"], default=JOINT)
    ap.add_argument("--rod", type=float, default=ROD_D, help="rod diameter in mm, 0 = none")
    ap.add_argument("--rod-method", choices=["pause", "bore"], default=ROD_METHOD)
    ap.add_argument("--length", type=float, default=FINGER_LEN, help="exposed finger length, inches")
    ap.add_argument("--pitch", type=float, default=FINGER_W, help="finger pitch, inches")
    ap.add_argument("--clearance", type=float, default=CLR, help="finger side clearance in mm, from your fit test")
    a = ap.parse_args()
    out, JOINT, ROD_D, ROD_METHOD, FINGER_LEN, FINGER_W, CLR = a.out, a.joint, a.rod, a.rod_method, a.length, a.pitch, a.clearance
    left = finger(CLR, FINGER_LEN, ROOT_LEN)
    right = left.mirror("YZ")
    cq.exporters.export(left, f"{out}/finger_left.step")
    cq.exporters.export(right, f"{out}/finger_right.step")
    cq.exporters.export(left, f"{out}/finger_left.stl", tolerance=0.05, angularTolerance=0.1)
    cq.exporters.export(right, f"{out}/finger_right.stl", tolerance=0.05, angularTolerance=0.1)

    # rod test: a short finger section with the same rod channel, to check the rod fit
    # and the print pause before committing to the full-length fingers
    if ROD_D > 0:
        rod_test = finger(CLR, 3.0, 0, holes=True)
        cq.exporters.export(rod_test, f"{out}/rod_test.step")
        cq.exporters.export(rod_test, f"{out}/rod_test.stl", tolerance=0.05, angularTolerance=0.1)

    # fit test: one pair per clearance, 3 in long
    # dimples on the left piece: 1 = 0.1, 2 = 0.15, 3 = 0.2, 4 = 0.3, 5 = 0.4 mm
    fit_test = cq.Assembly()
    plate = None
    for i, c in enumerate(FIT_CLEARANCES):
        l = finger(c, 3.0, 0, holes=False, marks=i + 1).translate((0, i * 40, 0))
        r = finger(c, 3.0, 0, holes=False).mirror("YZ").translate((2 * 3.0 * IN + 15, i * 40, 0))
        plate = l if plate is None else plate.union(l)
        plate = plate.union(r)
    cq.exporters.export(plate, f"{out}/fit_test.step")
    cq.exporters.export(plate, f"{out}/fit_test.stl", tolerance=0.05, angularTolerance=0.1)

    for c in FIT_CLEARANCES:
        print(f"{JOINT} clearance {c} mm: interference {check_mate(c):.4f} mm^3, pulled apart 1 mm: {check_mate(c, 1.0):.1f} mm^3")
    bb = left.val().BoundingBox()
    print(f"finger bbox mm: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f}")
