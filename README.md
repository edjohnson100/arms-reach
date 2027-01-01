<p align="center">
  <img src="assets/social-preview.png" alt="Arm's Reach: a flip-up laptop tray, because sit happens" width="720">
</p>

# Arm's Reach

> [!WARNING]
> **Design theory — not built yet.** Arm's Reach is a design on paper. I haven't built or tested any of it, and the load and fit numbers are estimates. If you build one, print the fit test first, make a prototype, and test it with something cheaper than your laptop. Build reports, photos and fixes are very welcome in [Issues](https://github.com/edjohnson100/arms-reach/issues).

**A flip-up laptop tray that friction-fits on the arm of your recliner or sofa — because sit happens.**

Arm's Reach is a free, single-page configurator and build guide. Enter your chair's measurements and everything resizes to match: a live 3D model you can animate, the hardware list, the plywood cut list, printable STL files, assembly steps, fit and load checks, and a full set of parameters for Autodesk Fusion.

**Watch the full motion sequence** (a 3D render of the design, not a real build yet):

https://github.com/user-attachments/assets/b15b6d9f-fc57-46de-97de-9d1a05894bac

**▶ Live site:** https://armsreach.makingwithanedj.com

![The Your chair tab: templates, measurements and a live 3D model](docs/images/tab-1-your-chair.jpg)

## How it works

The tray stows beside the chair, flips up in the chair's side plane (so it needs no wall clearance), lowers across your lap, and slides out on 3D-printed fingers to rest on the far arm.

| Part | What it is |
|---|---|
| **Saddle** | A plywood U with rubber faces that friction-fits over the arm, glued and screwed, or with finger or dovetail joints if you have the tools. No clamps, no screws in the furniture. |
| **Swivel** | A lazy-susan bearing (3-3/4" square, often sold as 4") under a printed disc, so the tray swings away when you stand up. |
| **Two-axis pivot** | A printed clevis and upright: J1 flips the tray up, J3 lowers it across your lap. |
| **Sliding fingers** | Interleaved PETG fingers locked by a captive dovetail on their side faces (angle, depth and fillet are adjustable), half-lapped into ½" Baltic birch ends (or whatever your sheet really measures). Optional stainless rods for cantilevered setups. |

![Exploded view](docs/images/exploded.jpg)

## Using the configurator

1. **Your chair** — pick the template closest to your chair (box arm, track arm, overstuffed, rolled, sloped top, open wood arm), then enter your measurements, including the real thickness of your plywood in inches or mm: the fingers and their rabbet joint are sized to it. The checks below the form tell you whether the tray reaches the far arm or needs a support leg.
2. **Model** — play the full motion, explode it, switch camera views, show dimensions. Below the model, **Accessories** adds twist-lock add-ons (a laptop stand and a cupholder so far) that lock into the open slots between the fingers, with STLs sized to your tray.
3. **Materials** — hardware, in inch or metric with a swap table (download it as a printable PDF checklist), STLs of the plywood parts for anyone who would rather print the whole tray, plywood cut list (download it as a PDF with a dimensioned drawing of every part, or as a DXF for a CNC or a Fusion sketch), and print list with STL downloads generated for your chair. A built-in 3D previewer lets you orbit each part on your printer's bed, check its size and weight, and slice through it to see the dovetail joint and rod channel.
4. **Build** — an illustrated, IKEA-style assembly guide: thirteen steps, each with exploded pictures and close-ups drawn from your design (new parts in full colour), a parts list and numbered instructions. Download the guide as a PDF with one step per page, and the build sheet as a PDF or Markdown.
5. **Fusion** — a parameter CSV with full-word names, a design guide, and a ready-made prompt for building the model with an AI agent through the Autodesk Fusion MCP Server.

Your measurements are saved in your own browser. To move a chair to another device or send it to someone, use **Copy share link** (the whole design rides in the link, nothing is uploaded) or **Save design file** under the form, and **Open design file** to load one back. **Download build package (ZIP)** (on Your chair, Materials and Build) puts the whole build in one zip: every STL (accessories too, when you tick them), the assembly guide, build sheet, hardware list and cut list as PDFs, the plywood DXF, the Fusion parameter CSV and MCP prompt, your design file, and a `SHARE.txt` with the full share link. The Download all STLs ZIP on the print list has just the printed parts and the design file.

## What's in this repo

```
index.html            The whole site: configurator, 3D model and build guide in one file
cad/
  fingers.py          CadQuery source for the sliding fingers and fit test
  fit_array.py        CadQuery source for the dovetail fit test array
  fit-tests/          Fit test starter set (36 engraved pairs, STL + STEP); the full array is under Releases
  clevis.py           CadQuery source for the pivot clevis and upright
  parts.py            CadQuery source for every other printed part, the accessories and the plywood parts (from a spec the page writes)
  assembly.py         Full build and pivot joint as positioned STEP assemblies, with or without hardware
  serve.py            Runs the page on your computer, with a Download STEP files button
  setup.sh, setup.bat Install CadQuery in venv, then start serve.py
  fingers/dovetail/   STEP + STL, captive dovetail joint, lock fingers (default settings)
  pivot/              STEP + STL, clevis and upright
assets/               Social preview image
docs/images/          Screenshots
```

### STEP files for your own chair

The easy way: clone the repo, then run `sh cad/setup.sh` (macOS, Linux) or double-click `cad\setup.bat` (Windows). If Python 3.9 or newer is missing, it offers to install it (winget on Windows, Homebrew on macOS, apt, dnf or pacman on Linux), then installs [CadQuery](https://cadquery.readthedocs.io/) into a private `venv` folder, and opens the page at `http://127.0.0.1:8017`. Running that way, the Fusion tab's **STEP files with CadQuery** block gets a **Download STEP files** button built from the design open in the page (every part: fingers, pivot, the other printed parts, ticked accessories and the plywood parts), and the build package adds a `step` folder. Next time, start it with `venv/bin/python cad/serve.py` (Windows: `venv\Scripts\python cad\serve.py`). Or activate it first (`source venv/bin/activate`, Windows: `venv\Scripts\activate`) and run `python cad/serve.py`. Set up before 1.27.1? The old hidden `.venv` folder isn't used any more, so run setup again, then delete it. It only listens on your own computer.

The same place has two positioned assemblies for Fusion, one STEP file each: the **full build**, stowed beside a simple chair body and grouped by what moves together, and the **pivot joint** on its own. Untick *Include hardware* for just the printed and plywood parts.

Every build package also has a `cad` folder with the scripts, a `make_step.py` and an `arms-reach-step-spec.json` set to that design: `pip install cadquery`, then `python cad/make_step.py`. The Fusion tab shows the same commands to copy.

The STEP files in the repo are sized for the default chair (Ed's recliner: 10 fingers, 40° dovetail 3 mm deep, 0.5 mm fillets, 3/16" rods). To run the scripts by hand:

```bash
python cad/fingers.py out --angle 40 --depth 3 --fillet 0.5 --clearance 0.15 --length 11.4 --pitch 1.2 --thickness 12.7 --rod 4.7625 --rod-method pause --overlap 3 --side L
```

`--angle`, `--depth` and `--fillet` set the dovetail (degrees, mm, mm; a fillet of 0 gives sharp corners). `--thickness` is the measured thickness of your tray plywood in mm (9 to 19.05), which the fingers match. `--clearance` is the side clearance from your fit test, in mm (the site takes any value from 0 to 0.5 in 0.01 mm steps). `--rod` is the stiffener rod diameter in mm (0 = none; 3/16" = 4.7625). The STL downloads on the site's Materials tab are always sized to your measurements.

## Build it carefully

This is a hobby design that hasn't been built yet, not a tested product. The 3D model is a block-level layout for checking proportions, clearances and motion, and the load figures are estimates. **Print the fit test first, build a prototype, and test it with something cheaper than your laptop.** You build and use it at your own risk.

## License

This project uses two licenses:

- **Code** — `index.html`'s scripts and the CadQuery scripts in `cad/` — is under the [MIT License](LICENSE).
- **Designs and documentation** — the STEP and STL files, drawings, images, build guide and written content — are under [Creative Commons Attribution-NonCommercial-ShareAlike 4.0](LICENSE-DESIGN.md). Build it, remix it and share it with credit; please don't sell it.

The **Making With An EdJ** name, the NERD! badge and my likeness are not covered by either license. Please don't use them in your own projects.

Third-party libraries load from CDNs under their own licenses: [three.js](https://github.com/mrdoob/three.js) (MIT) [JSZip](https://github.com/Stuk/jszip) (MIT or GPLv3), [jsPDF](https://github.com/parallax/jsPDF) (MIT) and [clipper-lib](https://www.npmjs.com/package/clipper-lib) (Boost).

## About

Designed by **Ed Johnson** — retired IT pro, Autodesk Fusion enthusiast, and maker. The configurator was built with Claude.

- More tools: [github.com/edjohnson100](https://github.com/edjohnson100)
- Learn Fusion: [Desktop Makes](https://courses.desktopmakes.com/p/live-class) weekly Live Class
- If this saved you some head-scratching: [buy me a coffee on Ko-fi](https://ko-fi.com/makingwithanedj)
