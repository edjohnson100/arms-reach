# Changelog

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
