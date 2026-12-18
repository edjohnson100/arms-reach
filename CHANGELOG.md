# Changelog

## 1.2.0 — 2026-12-17

From the first real print: the 0.2 mm fit test was a bit loose on a Bambu X1C, and the hook flexed.

- **Tighter fit tests:** new 0.10 and 0.15 mm pairs, for five in all (0.10, 0.15, 0.20, 0.30, 0.40 mm). The CadQuery fit test plate marks them with 1 to 5 dimples
- **Finger clearance setting:** pick the clearance that won your fit test, and the finger STLs, Fusion parameters and print notes follow it. Defaults to 0.15 mm (was a fixed 0.3 mm)
- **Beefier hook joint:** the neck is about 2.6 mm thick at the lip (was 1.75 mm), so it's roughly 3× stiffer in bending. The lip is 1.8 mm wide (was 1.2 mm), the tongue reaches 4.0 mm (was 3.2 mm), and the keeper it catches behind is about 2 mm (was 1.4 mm). Still prints flat with no supports
- **fingers.py:** new `--clearance` option, and `--length` now actually changes the finger length
- **Rod test:** when stiffener rods are on, a short 3" finger section with the same rod channel appears in the print list (and `fingers.py --rod` writes `rod_test.step/.stl`), so you can check the rod fit and your print pause before printing every finger
- **Fix:** the STL download buttons now update when your design changes, so parts like the rod test and the far-arm foot come and go as they should

## 1.1.0 — 2026-12-17

- **3D part previewer:** inspect any printed part before downloading. Orbit, zoom and pan; Iso, Top, Front and Side views; wireframe, edges and auto-rotate; the part shown on your printer's bed with a fit check; size, volume, PETG weight and triangle count; X, Y and Z section cuts with solid caps; save a PNG or download the STL from the viewer
- **Design status:** a "Design theory, not built yet" banner on every tab and a Prototype chip in the header
- **Wording:** "fit coupon" is now "fit test" everywhere, including file names
- **Site:** live at armsreach.makingwithanedj.com, with a favicon, social share card and robots.txt; outside links open in a new tab

## 1.0.0 — 2026-12-17

First public-ready release, under the name **Arm's Reach**.

### Configurator
- Parametric chair and tray inputs with six arm templates: box arm, track arm, overstuffed, rolled, sloped top and open wood arm
- Live 3D model with the full motion sequence (stow, flip up, deploy, slide, swing away), exploded view, six camera views, dimensions, part labels, a seated figure and laptop toggles
- Fit and load checks, including far-arm support or cantilever, thigh clearance, sag, swing-away tipping and finger joint type
- Materials: hardware list, plywood cut list, print list, and in-browser STL downloads sized to the chair
- Build: assembly steps that highlight parts on the model, and a Markdown build sheet
- Fusion: parameter CSV with full-word names and 13 starred core parameters, a step-by-step design guide, and a prompt for the Autodesk Fusion MCP Server
- Captive hook finger joint (default) with the original tongue and groove kept as an option
- Optional stainless stiffener rods (imperial or metric) with print-pause or open-bore install
- Field Notes-style design: indigo, lavender and yellow, with the Making With An EdJ badge

### CAD
- CadQuery scripts for the fingers, fit test, pivot clevis and pivot upright, with STEP and STL output
