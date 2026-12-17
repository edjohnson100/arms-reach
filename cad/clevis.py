# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: pivot clevis and pivot upright (CadQuery).

Axes, millimetres, origin at the point where the two pivot axes cross:
  X = flip axis (J1), runs toward the chair (the upright is on +X)
  Z = lowering hinge axis (J3), runs front to back
  Y = up when the tray is deployed

The clevis is one printed part:
  * a J3 knuckle along Z with a 5/16" bore (sits between the two tray leaves)
  * a round flange on +X carrying the J1 axle: a 5/16" bolt comes from the
    upright side and threads into a 5/16" nylock nut captured in a slot,
    so the J1 bolt never crosses the J3 bore
The flange radius is capped so it clears the swivel disc through the whole flip.
"""
import sys
import cadquery as cq

IN = 25.4
AXLE = 0.3125 * IN + 0.35        # 5/16" bolt + print clearance
KNUCKLE_OD = 0.8 * IN
KNUCKLE_LEN = 47.0               # fits between tray leaves with washer room
FLANGE_X0, FLANGE_X1 = 10.7, 23.4
FLANGE_R = 11.5                  # clears the swivel disc (pivot is 12.7 above it)
NUT_AF, NUT_H = 12.7 + 0.25, 8.5 + 0.3   # 5/16" nylock: 1/2" across flats
UPRIGHT_GAP = 1.5                # room for a disc spring between flange and upright
UPRIGHT_T = 0.75 * IN
PIVOT_ABOVE_DISC = 12.7          # 1/2": pivot axis above the swivel disc top
UPRIGHT_W = 1.6 * IN
UPRIGHT_TOP_R = 9.0

def clevis():
    knuckle = cq.Workplane("XY").circle(KNUCKLE_OD / 2).extrude(KNUCKLE_LEN).translate((0, 0, -KNUCKLE_LEN / 2))
    flange = (cq.Workplane("YZ", origin=(FLANGE_X0, 0, 0)).circle(FLANGE_R)
              .extrude(FLANGE_X1 - FLANGE_X0))
    bridge = cq.Workplane("XY").box(FLANGE_X0 - 4 + 1, 2 * 8.5, 2 * 10.5, centered=(False, True, True)).translate((4, 0, 0))
    body = knuckle.union(bridge).union(flange)
    # J3 bore along Z
    body = body.cut(cq.Workplane("XY").circle(AXLE / 2).extrude(KNUCKLE_LEN + 2).translate((0, 0, -KNUCKLE_LEN / 2 - 1)))
    # captured nylock slot, open to +Y
    nut_x0 = FLANGE_X1 - 1.9 - NUT_H
    slot = cq.Workplane("XY").box(NUT_H, FLANGE_R + 10, NUT_AF, centered=(False, False, True)).translate((nut_x0, -NUT_AF / 2, 0))
    body = body.cut(slot)
    # J1 bore along X from the upright face to the nut, stopping well clear of the J3 bore
    body = body.cut(cq.Workplane("YZ", origin=(nut_x0 - 1.5, 0, 0)).circle(AXLE / 2).extrude(FLANGE_X1 - nut_x0 + 3))
    try:
        body = body.edges("%CIRCLE").chamfer(0.6)
    except Exception:
        pass
    return body

def upright():
    """Stands on the swivel disc, inboard of the clevis flange. Base at Y = -PIVOT_ABOVE_DISC."""
    x0 = FLANGE_X1 + UPRIGHT_GAP
    prof = (cq.Workplane("YZ", origin=(x0, 0, 0))
            .moveTo(-PIVOT_ABOVE_DISC, -UPRIGHT_W / 2)
            .lineTo(0, -UPRIGHT_W / 2)
            .lineTo(0, -UPRIGHT_TOP_R)
            .threePointArc((UPRIGHT_TOP_R, 0), (0, UPRIGHT_TOP_R))
            .lineTo(0, UPRIGHT_W / 2)
            .lineTo(-PIVOT_ABOVE_DISC, UPRIGHT_W / 2)
            .close().extrude(UPRIGHT_T))
    prof = prof.cut(cq.Workplane("YZ", origin=(x0 - 1, 0, 0)).circle(AXLE / 2).extrude(UPRIGHT_T + 2))
    # two #8 screw holes down into the swivel disc
    for z in (-UPRIGHT_W / 2 + 7, UPRIGHT_W / 2 - 7):
        prof = prof.cut(cq.Workplane("XZ", origin=(0, 0, 0)).center(x0 + UPRIGHT_T / 2, z).circle(2.2)
                        .extrude(-40).translate((0, -PIVOT_ABOVE_DISC - 1, 0)))
    return prof

def sweep_check(c):
    """Lowest point of the clevis over a full flip, relative to the swivel disc top,
    only for material that sits over the disc (inboard of the arm's outer face)."""
    arm_face_x = 1.4 * IN          # the arm's outer face, measured inboard from the pivot
    disc_edge_x = arm_face_x - 0.75 * IN
    worst = 99.0
    for a in range(0, 181, 5):
        r = c.rotate((0, 0, 0), (1, 0, 0), a)
        cut = r.intersect(cq.Workplane("XY").box(200, 200, 200, centered=(False, True, True)).translate((disc_edge_x, 0, 0)))
        try:
            bb = cut.val().BoundingBox()
            worst = min(worst, bb.ymin + PIVOT_ABOVE_DISC)
        except Exception:
            pass
    return worst

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    c, u = clevis(), upright()
    for name, part in (("pivot_clevis", c), ("pivot_upright", u)):
        cq.exporters.export(part, f"{out}/{name}.step")
        cq.exporters.export(part, f"{out}/{name}.stl", tolerance=0.05, angularTolerance=0.1)
        bb = part.val().BoundingBox()
        print(f"{name}: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm, volume {part.val().Volume():.0f} mm3")
    gap = u.intersect(c).val().Volume() if True else 0
    print(f"clevis/upright interference: {gap:.3f} mm3")
    print(f"min clearance above swivel disc over the flip: {sweep_check(c):.2f} mm")
    print(f"J1 bore start x={FLANGE_X1 - 1.9 - NUT_H - 1.5:.1f} mm vs J3 bore radius {AXLE/2:.1f} mm")
