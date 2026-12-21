# CLAUDE.md — Arm's Reach

Guidance for AI coding agents (Claude Code, Codex, Claude chat sessions) working in this repo.

## What this is

Arm's Reach is a flip-up laptop tray that friction-fits on a recliner or sofa arm, plus a free single-page configurator and build guide.

- **Live site:** https://armsreach.makingwithanedj.com (GitHub Pages from `main` / root, custom domain via `CNAME`, HTTPS enforced)
- **Owner:** Ed Johnson (edjohnson100). Ed is an expert Fusion user; explain code, not CAD basics.
- **Status:** design theory, NOT built yet. Ed is printing fit tests now.

## Repo layout

| Path | What it is |
|---|---|
| `index.html` | The entire site: configurator, three.js model, tables, STL export, part previewer. One file, no build step. |
| `cad/fingers.py` | CadQuery: fingers, fit tests, rod test. CLI: `--angle 40 --depth 3 --fillet 0.5 --clearance 0.15 --length 11.4 --pitch 1.2 --rod 4.7625 --rod-method pause|bore` (defaults = the default chair) |
| `cad/clevis.py` | CadQuery: pivot clevis and upright |
| `cad/parts.py` | CadQuery: every other printed part, the accessories and the plywood parts, from the JSON spec the page writes (`stepSpec(D)`). Ports `stlParts`/`keyGeo`/`socket`/`riserGeo`/`stopGeo`/`cupGeo`/`plyParts`: change both together. Plywood adds countersinks the STLs don't have. |
| `cad/serve.py` | Serves the repo at 127.0.0.1:8017 (stdlib only) and answers `GET/POST /api/step`: POST `{args}` (fingers.py options, validated against `FLOATS`/`CHOICES`) runs fingers.py + clevis.py (+ parts.py with `{spec}`) and returns a ZIP of STEP files plus `step-log.txt`. Refuses other Hosts/Origins. |
| `cad/setup.sh`, `cad/setup.bat` | Find Python 3.9+ (offer winget / Homebrew / apt-dnf-pacman if missing; setup.bat also checks the per-user install folder and ignores the Store stub), make `.venv`, pip install cadquery, start serve.py (`--no-start` to skip) |
| `cad/fingers/dovetail/`, `cad/pivot/` | Generated STEP + STL for the default chair |
| `assets/social-preview.png` | 1200×630 share image (og:image) |
| `docs/images/` | README screenshots |
| `CNAME`, `robots.txt` | GitHub Pages config — don't delete |

## Ground rules

1. **Never claim the design is tested or proven.** The "Design theory — not built yet" banner, header chip and README warning stay until Ed says his prototype works.
2. **Fusion parameter names are full words in UpperCamelCase** (`ArmTopHeight`, never `ArmTopHt`). Ed searches Fusion's parameter list by partial word.
3. **"Fit test", never "coupon."**
4. **Keep it one self-contained `index.html`.** Libraries load from CDNs only: three.js r128 + OrbitControls + STLExporter (jsDelivr), JSZip 3.10.1 (cdnjs), jsPDF 2.5.1 (jsDelivr, loaded on demand by `loadPDF()` only when someone downloads a PDF), and clipper-lib 6.4.2 (jsDelivr, `async`; only the lock finger STLs need it, via `shapeMinus()`). No bundler, no frameworks.
5. **Don't break saved data or links.** localStorage keys: `recliner-tray-v4` (inputs), `recliner-tray-labels`, `recliner-tray-laptop`, `recliner-tray-filament` (finger colour hex), `recliner-tray-display` (`shaded`/`edges`/`wire`), `recliner-tray-acc` (accessories: `stand`, `tilt`, `cup`, `cupD`), `recliner-tray-chair` (chair upholstery `{c:'#hex', f:'fabric'|'leather'|'suede'}`, looks only; share links carry it as `k`, design files as `upholstery`). `recliner-tray-mine` holds the visitor's own design while they look at a shared one. **Share links** are `?chair=<base64url JSON>` with `{f:3, v:{changed inputs}, a:{changed accessories}, c:'#hex'}`. `v` holds only values that differ from `DEF`, so **changing a field default changes what old links mean**: bump `f` and keep the old defaults (like `DEF1` for `f:1`, `DEF2` for `f:2`) so `readDesign()` fills them back in; design files are JSON with `app`, `format:1`, `chair`, `accessories`, `filament`. Keep both readable: `readDesign()` accepts either, and `cleanV`/`cleanAcc`/`cleanCol` clamp everything to the field definitions. Add new fields with sensible defaults and old links keep working. Old tab hashes (`#hardware`, `#cut`, `#print`, `#steps`, `#sheet`, `#checks`, `#params`) must keep redirecting via `ALIAS`.
6. **Outside links** get `target="_blank" rel="noopener"`.
7. **Licensing:** code is MIT (`LICENSE`), designs and docs are CC BY-NC-SA 4.0 (`LICENSE-DESIGN.md`). The Making With An EdJ name, badge and Ed's likeness are not licensed. New `.py` files get the SPDX MIT header.
8. **Don't promote Ed's YouTube channel.** The Desktop Makes affiliate link lives only in the Help & About tab, with its disclosure.

## Page structure (index.html)

- Tabs: **Your chair** (`#fit`, landing) · **Model** · **Materials** (Hardware / Plywood / Print blocks) · **Build** (Assembly / Build sheet) · **Fusion** (Parameters / Design guide / MCP prompt) · **Help & About** (`#about`). Collapsible `details.blk` blocks start closed.
- Flow: `FIELDS` → form → `calc(v)` returns `D` → `tables(D)` (hardware, cut, prints, params, steps, checks, build sheet, MCP prompt) and `build(D)` (3D scene). `refresh()` runs it all and rebuilds the STL buttons when the parts list changes.
- STL parts: `stlParts()` → `stlOf(name)` (binary STL, mm, oriented for printing); `fingerGeo(clr, lengthIn, rootIn, holes)` builds fingers and fit tests. The pivot clevis/upright are embedded base64 STLs from `cad/clevis.py`.
- Part previewer: `pvOpen(name)` in a `<dialog id="pv">`, with stencil-capped section cuts.
- 3D is optional: `scene` and `dlRefresh` stay null when WebGL or three.js is missing (`body.no3d`). The form wiring (`refresh`, templates, listeners) sits after the 3D and STL blocks and must not depend on them. STL code runs under `if(window.THREE)`, the scene under `if(R)`.
- Header: gains `.mini` past 90px of scroll (back under 12px); its height is in the CSS var `--hh`, which drives `.dock` top and `scroll-margin-top`. The disclaimer `.proto` is one slim line and must not be dismissible.
- Model toggles (`#bx #bg #bl #bd #bk #bf`) have fixed labels; `.on` + `aria-pressed=true` mean shown/active.
- Tray display: `disp` mode applies to `parts` (tagged tray meshes) only. `edgesOn()` adds an `EdgesGeometry` (25°) LineSegments child per part on demand; wire hides the mesh material. Fingers and finger roots use `mat.fing`, coloured by `#fcol`.
- Chair upholstery (1.21.0; on Your chair since 1.21.1): row `#r_uph`, inserted after `#r_style` in the form; it stops its own input/change events so they don't run `refresh()`, and hides under `.no3d`. `LOOK`/`LOOK0`, `UPH` textures (neutral grey, tinted by `mat.chair.color`), `setLook()` swaps a fresh clone into every `cm` mesh and keeps ghost opacity. Overstuffed (`style==='pillow'`) builds the seat, front rail, back and cushions with `PB()` (finely divided rounded box, puffed per face) and adds a front pad to each arm; the crowned seat tops out at `seatTop`, never above it.
- Chair: `seatDrop` (arm top to seat cushion, default 6) sets the render's `seatTop`. `gap` ("Room down the inside of the arm") sets the saddle inner leg: `inner = clamp(gap − 0.5, 1, 10)`, warned past 4".
- Checks: each `cks` row is `[name, value, status, note, inputs[], figure]`. Non-ok rows flag their inputs (`.f.fl-warn/.fl-bad` plus a `.flag` button, parent `details` too). `FIGS[figure](D)` returns inline SVG plus caption; open pictures are remembered by check name in `FIGOPEN`. Keep notes in plain words.
- Your chair preview: `#dock` holds the moved `#stage` (prepended) plus `#dbar`, whose `#dposes`/`#dviews` copy the Model tab's buttons and share their click handlers.
- Assembly guide (Build tab, `#steps`/`#stp`): `STEPS` in `tables()` is the one list. Each step has `t`, `need[]`, `how[]`, `tip`, model-button fields (`parts`, `pose`, `ext`, `ex`) and picture fields: `show` (tags drawn), `neu` (tags added, yellow), `gx` (explode factor) or `mv`+`off` (straight lift), `view` (`iso`/`front`/`top`), `fit`, `pad`, `chair`, `lab`, `noRc`/`rcNeu` (free-end comb), or `fig` (a `FIGS` key, SVG instead of a render). Pictures render offscreen in a second WebGL renderer only while `#steps` is open (`guideHook`, 250 ms debounce) and are cached in `GIMG`. The render borrows the live scene and restores every visibility, material and position afterwards. Keep saddle joint and swivel pocket wording generic until Ed settles them.
- Advanced fold: Tray fields in `ADV` (`fN ovIn dvA dvD dvR fclr rod rodM`) render inside `details.adv#adv`, closed by default, with a live summary in `#advSum`.
- Bed and fingers: inputs `bed` (X, key kept for saved data), `bedY`, `fN` (finger count, `auto` or even 6–24, default 10). `bedMax(X,Y,w)` gives the longest bar a bed holds. Form groups are `details.fg`, open by default.
- Default chair = Ed's recliner (since 1.13.0): the field defaults in `FIELDS` are Ed's measured chair, tray and finger settings, and Reset everything returns to them.
- Finger overlap: input `ovIn` (2.75–4 in, default 3). Never trimmed to the bed (since 1.20.1; 1.20.0 had an `ovFit` trim checkbox, now gone and ignored in old links). Fingers that outgrow the bed (`fLim`: straight, or diagonal less finger width and 10 mm) set `D.ovBig`: one warning plus a `warn` Finger print length check, giving the bed they need (`bedNowS` on one side, or `bedNowQ` square laid diagonally) and the overlap that fits (`ovBed`).
- Finger clearance: input `fclr`, a number 0–0.5 mm in 0.01 steps (a pick list of strings before 1.20.0; `clrOf()` normalises both). Fit test STLs are `FIT0` (0.10/0.15/0.20/0.30/0.40) plus the user's clearance when it isn't one of those (`FITC`).
- Dovetail joint (the only finger joint; hook and simple were removed in 1.3.0): inputs `dvA` angle (15–60°, default 40), `dvD` depth (1–4 mm, 3), `dvR` fillet (0–1.5 mm, 0.5). The neck auto-sizes to leave 1.6 mm skins (min neck 3.0, min skin 1.2, then depth is cut). Groove = neighbour's tongue offset by the clearance: fillets r+c at the groove floor, max(r−c, 0) at the mouth. `dvLock` reports how far the tongue hooks behind the lip. **Keep `dvProfile`/`dvSection`/`filletPts`/`dvLock` in `index.html` identical to `dv_profile`/`dv_section`/`fillet`/`dv_lock` in `cad/fingers.py`.**
- Finger lock (1.16.0): a 1/8" pin goes through the front finger (lane 0, pivot comb) into its neighbour (lane 1, free comb). `D.lock` = `{r, x, d, pin, pinMin, rod0}`: hole radius 1.75 mm, front hole at `F - ov/2` from the body start (half way along the fully-out overlap), neighbour holes at `ov/2` and `F - ov/2` from its root end, blind `d` mm from its +a face (the side facing the front finger; STL Y = section a), leaving 2.5 mm to the rod. `fingerGeo(...,lock)` cuts the holes as stepped round holes (6 slices each side) with `shapeMinus()`; the front finger's rod stops 3 mm short of its hole, and lock fingers always use the sealed pause channel. STLs `finger_lock_front` / `finger_lock_neighbour` swap mirroring with the side, like `cad/fingers.py --side`, whose `check_lock()` confirms the pin clears both fingers stowed and fully out and is blocked half way. The 3D model shows the pin (tag `pin`).
- Accessories (Model tab, `#acc` under `.viewer`): state `ACC`, kept out of `V` and the form. `calc` attaches `accCalc(D,ACC)` as `D.acc`. Every accessory mounts with a twist key in an open finger slot: lane i is finger i's strip counted from the front; pivot-end fingers are even lanes, so at full extension their open slots are odd lanes 1..n-3 (x from `aLo` to `aHi`), and the free end's are even lanes 2..n-2 (`bLo`..`bHi`). `aLo` keeps the key's toggle clear of the saddle's inner leg. Key sizes come from the slot (`fw+clr`) less the dovetail depth. 3D parts live in `G.acc` (tag `acc`), shown only deployed and fully slid out; the laptop uses `G.ltTilt` then. STLs: `keyGeo`, `riserGeo`, `stopGeo`, `cupGeo`, built from layers that overlap 0.02 mm (`lay`), and every accessory has the same hex pocket and pilot (`socket`). They join `stlParts()` only when ticked. `#pv` is moved to `<body>` so it opens from any tab.
- Plywood downloads: `plyParts(D)` is the one source of plywood geometry (inches, per-part frame, outlines as `[x, y, bulge]` vertices, plus pockets, rabbet lines, screw holes and dimensions). `plyDXF(D)` writes it as an R12 ASCII DXF; `plyPDF(D)` draws it with jsPDF next to the `PLY` cut list rows. If you change a plywood part in `tables()` or `build()`, change `plyParts` to match.
- PDFs and the build package (1.17.0): `pdfKit(title, what)` gives every new PDF the same look (title band, `k.h`, `k.p`, `k.warn`, `k.table`, footer) and `pdfT` strips characters the standard PDF fonts can't draw. `hwPDF`, `sheetPDF` (reads the `#hw #ply #prt #par` tables plus `CKS`, `D.W`, `STEPS`) and `guidePDF` (calls `guideNow()`, which renders every step picture even with `#steps` closed, then turns them into JPEGs and redraws the callouts). `plyPDF` keeps its own code. `buildPackage()` zips everything into `arms-reach-build-package/` for the `.pkg` buttons (Your chair, Materials, Build); STLs come from `stlAll()` (null without three.js). Anything new you can download belongs in the package too. `fusionPDF` (design guide, starred parameters, MCP setup, STEP commands, prompt) and `mcpMD` read the Fusion tab's DOM. STEP: `stepArgs(D)` is the one source of fingers.py options for `stepCmd` (Fusion tab `#step`), `makeStepPy` (package `cad/make_step.py`) and `stepZip` (POST to serve.py). The page only probes `/api/step` on localhost/127.0.0.1; `STEPSRV` turns on `#stepdl` and the package's `step/` folder. `cadSrc()` copies fingers.py/clevis.py into the package from `cad/` on the same site, else raw GitHub. If you add a fingers.py option, add it to `stepArgs` and serve.py's `FLOATS`/`CHOICES`. Plywood STLs: `plyGeo(p)` layers each `plyParts` outline where the rabbet and pockets start (`shapeMinus`), named by `plyName(p)` (`plywood_...`), and they go in `stl/plywood/` in the package.
- Style: Field Notes look. Indigo `#111335`, card `#212052`, lavender `#F3EFFF`, yellow `#FFD84B` (actions), purple `#7046B4` (card top borders), pink `#FF4FA8` (warnings, section caps). Arial body, Georgia titles, monospace labels. Square corners.

## Before you push

1. Syntax-check the main script: extract the `<script>` block and run `node --check`.
2. Load the page headlessly and check for page errors on every tab you touched.
3. Any STL change: download it and confirm every body is watertight (trimesh).
4. Any finger or dovetail change: run `cad/fingers.py` and confirm zero interference and a min gap equal to the clearance at every fit-test clearance, and that the dovetail collides when pulled apart sideways and when lifted.
5. Update `CHANGELOG.md` and, if user-facing, the README.
6. Commit with a clear message and push to `main`. Pages redeploys in about a minute.

If you're working from a Claude chat that also has the Arm's Reach artifact, update the artifact with the same `index.html` after pushing, so the two stay identical.
