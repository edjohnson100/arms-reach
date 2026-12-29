# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Ed Johnson
"""Arm's Reach: dovetail fit test array (CadQuery).

Makes one fit test pair for every buildable combination of dovetail angle, depth,
fillet and clearance, as STL and STEP, and zips them with an index and a README.
A second, small zip holds just the starter set.
The joint comes from fingers.py, so these pairs match the fingers. Each piece has
its settings engraved on top: A angle, d depth, F fillet, C clearance.

    python cad/fit_array.py OUTDIR [--jobs 4]

A combination is left out when fingers.py would have to cut its depth to keep
1.2 mm of plastic above and below the groove: its file would be a shallower joint
than its label says.
"""
import argparse
import csv
import io
import multiprocessing
import os
import zipfile

import cadquery as cq
import fingers as f

ANGLES = range(35, 46)                                    # degrees
DEPTHS = [d / 10 for d in range(30, 41)]                  # mm
FILLETS = (0.5, 0.6, 0.7, 0.8)                            # mm
CLEARANCES = (0.15, 0.2, 0.25, 0.3)                       # mm
LENGTH = 3.0                                              # in, same as the page's fit tests
NAME = "arms-reach-dovetail-fit-test-array"
STARTER = "arms-reach-dovetail-fit-test-starter-set"

# starter set: every shape here is buildable at all four clearances
MIDDLE = (40, 3.5, 0.6)
SPREAD = [(35, 3.0), (35, 3.5), (35, 4.0), (37, 4.0), (38, 3.5), (40, 3.0), (42, 3.3), (44, 3.0)]

# label: seven-segment characters, so the engraving is a few flat faces and prints cleanly
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc",
       "7": "abc", "8": "abcdefg", "9": "abcdfg", "A": "abcefg", "d": "bcdeg", "F": "aefg", "C": "adef"}
CH_W, CH_H, STROKE, CH_GAP, LINE_GAP, ENGRAVE = 5.0, 8.0, 1.2, 1.7, 3.0, 0.6


def name_of(a, d, r, c):
    return f"A{a}_D{d:.1f}_F{r:.1f}_C{c:.2f}"


def profile(a, d, r, c):
    return f.dv_profile(a, d, r, c)


def char_boxes(ch):
    """Rectangles (x0, y0, x1, y1) that make up one character."""
    w, h, s, m = CH_W, CH_H, STROKE, (CH_H - STROKE) / 2
    if ch == ".":
        return [(0, 0, s, s)]
    box = {"a": (0, h - s, w, h), "d": (0, 0, w, s), "g": (0, m, w, m + s), "f": (0, m, s, h), "e": (0, 0, s, m + s),
           "b": (w - s, m, w, h), "c": (w - s, 0, w, m + s)}
    return [box[k] for k in SEG[ch]]


def label(lines, top):
    """Solid to cut from the top face, centred on the piece."""
    adv = lambda ch: (STROKE if ch == "." else 2.5 if ch == " " else CH_W) + CH_GAP
    total = len(lines) * CH_H + (len(lines) - 1) * LINE_GAP
    solids = []
    for i, line in enumerate(lines):
        x = LENGTH * f.IN / 2 - (sum(map(adv, line)) - CH_GAP) / 2
        y = total / 2 - CH_H - i * (CH_H + LINE_GAP)
        for ch in line:
            if ch != " ":
                parts = [cq.Workplane("XY").box(x1 - x0, y1 - y0, ENGRAVE + 1, centered=False)
                         .translate((x + x0, y + y0, top - ENGRAVE)).val() for x0, y0, x1, y1 in char_boxes(ch)]
                one = parts[0].fuse(*parts[1:]).clean() if len(parts) > 1 else parts[0]
                solids += one.Solids()
            x += adv(ch)
    return cq.Compound.makeCompound(solids)


def piece(a, d, r, c):
    """One labelled piece. Two of the same piece make a pair: each has a tongue and a groove."""
    f.DOVETAIL_ANGLE, f.DOVETAIL_DEPTH, f.DOVETAIL_FILLET = a, d, r
    text = label([f"A{a} d{d:.1f}", f"F{r:.1f} C{c:.2f}"], f.FINGER_T * f.IN)
    return cq.Workplane(obj=f.finger(c, LENGTH, 0, holes=False).val().cut(text))


def make(job):
    """Write the STL and STEP for one combination; return its check results."""
    out, a, d, r, c = job
    one = piece(a, d, r, c).val()
    if not one.isValid() or len(one.Solids()) != 1:
        raise RuntimeError(f"{name_of(a, d, r, c)}: bad solid")
    solid = one.Solids()[0]
    at = cq.Location(cq.Vector(0, 40, 0))
    path = lambda kind: os.path.join(out, kind, f"{a}deg", name_of(a, d, r, c) + "." + kind)
    # the STEP holds one body, placed twice; the STL has both pieces side by side
    asm = cq.Assembly(name=name_of(a, d, r, c))
    asm.add(solid, name="piece_1").add(solid, name="piece_2", loc=at)
    asm.export(path("step"), write_pcurves=False)   # pcurves only repeat the geometry and double the size
    cq.exporters.export(cq.Workplane(obj=cq.Compound.makeCompound([solid, solid.located(at)])), path("stl"),
                        tolerance=0.05, angularTolerance=0.1)
    return (name_of(a, d, r, c), f.check_mate(c), f.min_gap(c), f.check_mate(c, dy=1.0), f.check_mate(c, dz=1.0))


def rows():
    for a in ANGLES:
        for d in DEPTHS:
            for r in FILLETS:
                for c in CLEARANCES:
                    yield a, d, r, c, profile(a, d, r, c)


def index_csv(checks):
    s = io.StringIO(newline="")
    w = csv.writer(s)
    w.writerow(["name", "angle_deg", "depth_mm", "fillet_mm", "clearance_mm", "included", "neck_mm", "skin_mm", "lock_mm",
                "min_gap_mm", "why_left_out"])
    for a, d, r, c, p in rows():
        n = name_of(a, d, r, c)
        if p["limited"]:
            w.writerow([n, a, d, r, c, "no", "", "", "", "",
                        f"too wide for {f.FINGER_T * f.IN:.1f} mm: the deepest that fits at this angle and clearance is {p['d']:.2f} mm"])
        else:
            w.writerow([n, a, d, r, c, "yes", f"{p['neck']:.2f}", f"{p['skin']:.2f}", f"{p['lock']:.2f}", f"{checks[n][1]:.3f}", ""])
    return s.getvalue()


def left_out_table():
    """Deepest depth in the array that fits, per angle and clearance."""
    lines = ["  Angle   " + "".join(f"C{c:.2f}    " for c in CLEARANCES)]
    for a in ANGLES:
        cells = []
        for c in CLEARANCES:
            ok = [d for d in DEPTHS if not profile(a, d, FILLETS[0], c)["limited"]]
            cells.append(f"{max(ok):.1f} mm" if ok else "none")
        lines.append(f"  {a} deg  " + "".join(f"{x:<9}" for x in cells))
    return lines


def readme(n_ok, n_all):
    a, d, r = MIDDLE
    return "\r\n".join([
        "Arm's Reach: dovetail fit test array", "",
        "Design theory, not built yet. These pairs are for finding a fit; none has been printed or tested.", "",
        f"{n_ok} pairs, each as an STL and a STEP, in millimetres. Each STL and STEP holds both pieces of a pair.",
        f"Pieces are {LENGTH:.0f} in long, {f.FINGER_W} in finger pitch and {f.FINGER_T * f.IN:.1f} mm thick. Print them flat, as oriented, label up.", "",
        "The groove lips are square, like the fingers since version 1.24.0. Pairs from the first array (fit-test-array-1)",
        "have rounded lips but the same engraving, so don't mix old and new pieces.", "",
        "READING A PIECE", "",
        "  The settings are engraved on top of both pieces, in the same order as the file name.",
        "  A40 d3.5 / F0.6 C0.15 is A40_D3.5_F0.6_C0.15:",
        "  A = dovetail angle (degrees), d = depth, F = fillet, C = clearance per side (all mm).", "",
        "WHERE TO START (15 pairs, not all of them)", "",
        f"  1. starter-set/step-1-clearance: four clearances on one middle shape ({a} deg, {d} mm deep, {r} mm fillet).",
        "     Slide each pair together and pick the clearance that feels best.",
        "  2. starter-set/step-2-shape: open the folder for that clearance, print its eight angle and depth pairs,",
        "     and compare them with your step 1 winner.",
        "  3. Take the best shape and print its other three fillets from the stl folder (same name, different F).", "",
        "  Then type the winner into Your chair > Tray > Advanced on the site.", "",
        "WHAT IS LEFT OUT", "",
        f"  The full grid is {n_all} combinations. {n_all - n_ok} are left out because the dovetail flares too wide for the finger:",
        f"  they would leave less than {f.DV_SKIN_MIN} mm of plastic above and below the groove. The fillet makes no difference.",
        "  Deepest depth included:", "", *left_out_table(), "",
        "  index.csv lists every combination, with the reason for each one left out.",
        "  lock_mm is how far the tongue hooks behind the groove lip. Bigger is harder to pull apart.", "",
        "FOLDERS", "",
        "  stl/35deg ... stl/45deg      every pair, by angle",
        "  step/35deg ... step/45deg    the same pairs for Fusion",
        "  starter-set                  copies of the STLs to print first", "",
        "Made by cad/fit_array.py, https://github.com/edjohnson100/arms-reach",
        "Designs: CC BY-NC-SA 4.0. Code: MIT."]) + "\r\n"


def starter_readme():
    a, d, r = MIDDLE
    return "\r\n".join([
        "Arm's Reach: dovetail fit test starter set", "",
        "Design theory, not built yet. These pairs are for finding a fit; none has been printed or tested.", "",
        "Each STL and STEP holds both pieces of a pair, in millimetres. Print them flat, as oriented, label up.",
        f"Pieces are {LENGTH:.0f} in long, {f.FINGER_W} in finger pitch and {f.FINGER_T * f.IN:.1f} mm thick.",
        "The engraving matches the file name: A angle (degrees), d depth, F fillet, C clearance per side (mm).", "",
        "The groove lips are square, like the fingers since version 1.24.0. Pairs from the first array (fit-test-array-1)",
        "have rounded lips but the same engraving, so don't mix old and new pieces.", "",
        f"  1. step-1-clearance: four clearances on one middle shape ({a} deg, {d} mm deep, {r} mm fillet).",
        "     Slide each pair together and pick the clearance that feels best.",
        "  2. step-2-shape: open the folder for that clearance, print its eight angle and depth pairs,",
        "     and compare them with your step 1 winner.",
        "  3. For other fillets on the best shape, get them from the full array",
        f"     ({NAME}.zip, second version), or run cad/fit_array.py from the repo.", "",
        "Then type the winner into Your chair > Tray > Advanced on the site.", "",
        "Made by cad/fit_array.py, https://github.com/edjohnson100/arms-reach",
        "Designs: CC BY-NC-SA 4.0. Code: MIT."]) + "\r\n"


def main():
    ap = argparse.ArgumentParser(description="Arm's Reach dovetail fit test array")
    ap.add_argument("out")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    ap.add_argument("--limit", type=int, help="make only the first N pairs, and no zip (to try it out)")
    a = ap.parse_args()
    every = list(rows())
    ok = [x[:4] for x in every if not x[4]["limited"]]
    for kind in ("stl", "step"):
        for ang in ANGLES:
            os.makedirs(os.path.join(a.out, kind, f"{ang}deg"), exist_ok=True)
    checks = {}
    with multiprocessing.Pool(a.jobs) as pool:
        for n, *res in pool.imap_unordered(make, [(a.out, *k) for k in ok[:a.limit]], chunksize=4):
            clr = float(n.rsplit("C", 1)[1])
            if res[0] > 1e-6 or abs(res[1] - clr) > 1e-3 or res[2] <= 0 or res[3] <= 0:
                raise SystemExit(f"{n}: fit check failed: interference {res[0]}, gap {res[1]}, pulled {res[2]}, lifted {res[3]}")
            checks[n] = res
            if len(checks) % 100 == 0:
                print(len(checks), "of", len(ok), flush=True)
    print(f"{len(checks)} pairs: no interference, gap equal to clearance, captive when pulled or lifted 1 mm")
    if a.limit:
        return
    starter = [("step-1-clearance", (*MIDDLE, c)) for c in CLEARANCES]
    starter += [(f"step-2-shape/C{c:.2f}", (ang, d, MIDDLE[2], c)) for c in CLEARANCES for ang, d in SPREAD]
    zp = os.path.join(a.out, NAME + ".zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(f"{NAME}/README.txt", readme(len(ok), len(every)))
        z.writestr(f"{NAME}/index.csv", index_csv(checks))
        for folder, k in starter:
            z.write(os.path.join(a.out, "stl", f"{k[0]}deg", name_of(*k) + ".stl"), f"{NAME}/starter-set/{folder}/{name_of(*k)}.stl")
        for kind in ("stl", "step"):
            for k in ok:
                rel = f"{kind}/{k[0]}deg/{name_of(*k)}.{kind}"
                z.write(os.path.join(a.out, rel), f"{NAME}/{rel}")
    sp = os.path.join(a.out, STARTER + ".zip")
    with zipfile.ZipFile(sp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr(f"{STARTER}/README.txt", starter_readme())
        for folder, k in starter:
            for kind in ("stl", "step"):
                z.write(os.path.join(a.out, kind, f"{k[0]}deg", f"{name_of(*k)}.{kind}"), f"{STARTER}/{folder}/{kind}/{name_of(*k)}.{kind}")
    for p in (zp, sp):
        print(f"{p}: {os.path.getsize(p) / 1048576:.1f} MB")


if __name__ == "__main__":
    main()
