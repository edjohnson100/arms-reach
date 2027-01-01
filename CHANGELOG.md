# Changelog

## 1.32.0 — 2027-01-01

- **Buy inch or metric hardware (Ed's ask):** a new choice, Hardware to shop for, on Your chair and at the top of the hardware list. Pick *As designed* (M4 + 5/16", unchanged and still the default), *All inch* (#8-32 + 5/16") or *All metric* (M4 + M8). The hardware list, steps, pictures, PDFs, build package and STEP assemblies follow. Worked out from standard fastener sizes and checked for overlaps in CAD, not tried on a real build
- **Inch and metric swaps:** a table under the hardware list (and in its PDF) that lines up every fastener, metric next to inch, with what to drill or file, so you can swap one line at a time
- **One set of printed parts:** the holes already suit both, so nothing else changes. The exception is the **swivel disc**: a #8-32 nut is 11/32" across and an M4 is 7 mm, and drilling can't fix a hex pocket, so *All inch* prints bigger nut pockets. The default disc is the same as before
- Inch details: the bearing needs small-pattern #8-32 nuts (3/32" thick) because standard ones are too tall, the two upright screws are 3/4" cut to 18 mm, and the travel stop is a #4-40
- Metric details: M8 bolts are 35 and 130 mm, each with one extra washer under the head. The 13 mm nut is a tight fit in the clevis slot and may need a little filing

## 1.31.0 — 2026-12-31

Six design problems fixed (Ed's go-ahead). Worked out and checked in CAD, not built or tested. The pivot clevis, pivot upright, swivel disc, hinge leaves and regular fingers are unchanged.

- **Travel stop worked out:** one M3 screw replaces the four printed stops, their four M4 × 10 screws and four inserts. It goes in through the front face of the front lock finger, and its tip rides in a slot along the next finger's tongue, so the tray stops at full extension with the lock pin's hole lined up. The two **lock fingers change** (reprint them if you have older ones), and the rod in the front one is 12 mm shorter (229 mm on the default chair)
- **Cord clip redesigned and moved:** it now sits on top of the tray, near the corner, because under the tray it hit the saddle about 45° into the swing. It's 11 mm tall, and its screws go down through the tab the right way
- **Far-arm foot:** the screw heads now sit in deep recesses with 6 mm of plastic under them, so the same short #8 screws as the hinge leaves reach the plywood, and nothing metal touches the arm. Shims now tape on underneath, with holes over the recesses. Print the new foot if you made the old one
- **One size of #8 pan-head screw** for hinge leaves, foot and cord clip: ten of them, 5/8" (1/2" for thin trays)
- **Right-arm chairs get right-handed plywood:** cut list, PDF, DXF, STLs and STEP files, saddle joints included. Until now they were laid out for a left arm, so a right-arm tray cut from them would have had its screw countersinks and rabbets on the wrong faces
- **Bearing screws fit any saddle sheet:** 3/4" plywood still takes M4 × 10. 18 mm takes M4 × 8 with the heads sunk 0.5 mm, because a 10 mm screw touched the plate above. The page says how deep to sink them
- **Twist key (accessories):** its hex was 30° off from the pocket once the key was locked. Only the key changes, so reprint that and keep any accessories
- The guide's steps and pictures, hardware and print lists, Fusion parameters, PDFs, 3D model and full STEP assembly all match. The room the stowed tray needs beside the chair now allows for thicker trays

## 1.30.0 — 2026-12-31

- **Stronger saddle legs (Ed's ask):** both legs now go under the top plate, with the screws driven down from the top. The swivel pocket is why: a leg beside the plate would lose most of its glue area where the pocket runs out through the outer edge, while a leg underneath keeps its whole top edge. Worked out by hand calculation, not tested
- **Longer leg screws:** #8 × 2" instead of #8 × 1-1/4", which only reached 1/2" into the leg. Now it's 1-1/4". Inner legs shorter than 1-3/4" get 1-1/2" screws
- **Outer leg is 6" tall, not 6-3/4":** it hangs 6" down the arm, as the parameters always said. If you already cut one at 6-3/4", trim it or leave it long
- **New option, Saddle leg joint** (Your chair › Tray): Glue + screws (default), Finger joint or Dovetail. The tabs stay clear of the swivel pocket. Dovetails are cut with the tails on the plate, so the arm can't push a leg outward. Cut list, PDF, DXF, STL, STEP, 3D model, guide and full assembly all follow. In the DXF, a new BEVEL layer shows a dovetail tab's width on the back face. An inner leg on a leaning arm keeps glue and screws, because the joint would need compound angles
- **Assembly order fixed:** the two outer bearing screws sit right above the outer leg, so they can't go in once it's glued on. The guide now routs the pocket and fits those two screws first, and their nuts go on from the top later
- **Cantilever check corrected:** with no far-arm support, it's the inner leg that takes the push, not the outer one, and the shorter leg makes that force bigger than the page used to say
- Assembly script: screws in a leaning inner leg now follow its lean

## 1.29.0 — 2026-12-31

- **Assembly guide redrawn from scratch (Ed's ask):** all thirteen pictures now match the pivot joint drawings. Each one is built from the same shapes as your STL and cut list downloads, plus proper bolts, nuts, washers, springs and screws, with numbered name tags, dashed lines showing where parts go, dimensions, and close-ups of the fiddly bits
- New parts are in full colour, and parts from earlier steps fade back. Pictures still follow your design: arm side, sizes, plywood, finger count and far-arm support
- On a phone, name tags become numbers with a list under each picture
- The assembly guide PDF and the build package use the new pictures
- **Step wording:** tidied to match the pictures, and it now says what isn't settled: how the saddle legs join the top plate, where the travel stops go, the foot's screw length (5/8" screws are shorter than the foot is tall) and the cord clip (leave it off for now). The pictures don't show stops or a cord clip
- No part, STL, cut list or STEP geometry changed

## 1.28.0 — 2026-12-31

- **Positioned assemblies for Fusion (Ed's ask):** when the page runs on your own computer with CadQuery, the Fusion tab has two new downloads, each one STEP file sized to your design with every part named and in place:
  - **Full assembly:** the whole build, stowed beside the chair, grouped by what moves together (saddle, swivel, clevis, tray pivot end, tray free end)
  - **Pivot joint assembly:** the lazy Susan and two-axis pivot, tray lowered flat
- **Include hardware** tick box: leave it off for just the 3D printed and plywood parts. **Include a simple chair body** adds a low-poly chair from your measurements to the full assembly, as one body that's easy to hide or delete
- The build package gets both in `step/assembly/`, and its `make_step.py` makes them too. New script: `cad/assembly.py`
- In the full assembly, travel stops, foot shim and accessories are laid out on the floor in front of the chair: the stops have no worked-out position yet, and accessories come off before the tray stows. Hardware has no threads
- **Lock fingers fixed (reprint them if you printed the old ones):** `finger_lock_front` and `finger_lock_neighbour` were swapped left for right, so a left-arm tray got the right-arm pair and the pin holes couldn't line up. Now each side gets the right pair, in the STLs and the CadQuery files. Regular fingers are unchanged

## 1.27.1 — 2026-12-31

- **Visible `venv` folder (Ed's ask):** `cad/setup.sh` and `cad/setup.bat` now install CadQuery into `venv` instead of the hidden `.venv`, so it shows in Finder as a reminder to activate it. Setup also prints the activate command
- If you already ran setup, run it again to make the new folder. Setup leaves the old `.venv` alone and tells you how to delete it

## 1.27.0 — 2026-12-31

- **Stronger pivot upright joint (Ed's ask):** the upright now bolts to the swivel disc with two M4 × 18 mm flat-head screws into hex nuts, instead of two #8 wood screws biting into plastic. The nuts sit in pockets under the disc, and the bearing's top plate covers them so they can't drop out. The upright's screw holes already fit M4 and gain countersinks, so the heads sit just below the surface. An upright that's already printed can be countersunk by hand
- The swivel disc STL now prints top face down, so the nut pockets need no supports
- Hardware list, assembly steps, pictures, 3D model and STEP files updated to match. Checked in CAD only: the screw heads sit below the surface, and the tips stop about 0.75 mm short of the bearing

## 1.26.1 — 2026-12-31

- **Clevis chamfer (Ed's ask):** the flat underside now has a 1.2 mm, 45° chamfer all the way round, instead of 1 mm on the flange only. In CAD the clevis clears the swivel disc by 1.0 mm through the flip, up from 0.9 mm. The 2 mm of plastic under the nut, and every other part, are unchanged

## 1.26.0 — 2026-12-31

- **Clevis to tray connection fixed (Ed's ask):** Ed asked for clearer pictures while assembling the pivot in Fusion, and a CAD check showed the exported parts couldn't go together. The knuckle leaves and the 5" hinge bolt ran through the tray plywood, the flip bolt's head hit the end of the notch, and the clevis nut slot was about 0.9 mm too shallow for a 5/16" nylock
- **Hinge leaves:** they now sit on top of the pivot-end solid, three #8 screws each, and follow your tray thickness. Both are the same part. Reprint them if you have the old ones
- **Pivot-end solid:** the notch is 2-1/8" deep (was 1.8"), with a new 1/2" × 5-3/4" relief for the hinge. An already cut tray can be recut to match
- **Clevis, with Ed's changes:** a flat underside with 2 mm of plastic below the nut, so it prints without supports, and a 30° V in the bottom of the nut slot that seats the nylock so it can't turn. The flange's bottom edges have a 1 mm chamfer to clear the swivel disc during the flip. The STL now comes flat side down
- **Assembly guide:** the bearing, pivot and hinge steps have new pictures drawn from the real printed parts, with leader lines on the callouts. Fitting the leaves is its own step, so there are 13
- The 3D model shows the real clevis, upright, leaves, bolts and swivel pocket
- Hardware: flat washers 7/8" across or less instead of fender washers, which would hit the disc and tray, and one disc spring on the flip pivot instead of two, because the gap is 1.5 mm
- New Fusion parameters `HingeReliefWidth` and `HingeReliefDepth`. Cut list, PDF, DXF, STL, STEP and MCP prompt all follow
- New warnings when the pivot is too close to the back edge for the hinge, and when saddle plywood over about 7/8" would block the flip
- Checked in CAD by sampling angles through lower, flip and swing. Arm's Reach still isn't built, so the disclaimer stays

## 1.25.1 — 2026-12-30

- **Full fit test array is the square-lip version now:** Materials › Print and the build package's README link the [rebuilt array](https://github.com/edjohnson100/arms-reach/releases/tag/fit-test-array-2) (1,308 pairs, 84 MB), so it matches the starter set and the fingers. Pairs from the first array have rounded lips but the same engraving, so don't mix old and new pieces

## 1.25.0 — 2026-12-30

- **Swivel pocket and disc fixed (Ed's ask):** Ed measured a real "4 inch" lazy Susan at 3-3/4" square, 5/16" thick, with its holes on a 3-1/4" square. Checking it against the design showed two mistakes, now fixed. The old 4-1/8" square pocket would have stopped any square bearing from turning, and the bearing's screw holes missed the 4-1/2" disc
- **Pocket:** one round pocket, 5-1/2" across and 1/2" deep, replaces the stepped one. It opens through the saddle's outer edge on purpose, so the bearing's corners can turn. If you already cut a top plate, check it before routing
- **Swivel disc:** still 4-1/2" round, now with four corner ears for M4 inserts and four edge notches for reaching the bearing's bottom screws. The tray height, pivot, clevis and upright are unchanged
- **Swivel stop, detent and lock removed for now:** the bearing's steel plates cover the spots planned for them. The hardware list marks them as not worked out yet
- Hardware: M4 screws and thin nuts mount the bearing (the listed 5/8" wood screws would have poked into the arm), and #8 × 3/4" screws hold the upright (5/8" ones only bite about 1/8" into the disc)
- Assembly steps 5 and 6 rewritten to join the disc to the bearing first. Cut list, PDF, DXF, STL, STEP, Fusion parameters and MCP prompt all follow
- New warnings when the pocket would break out through the front edge or reach over the inner leg
- Checked by geometry only. Arm's Reach still isn't built, so the disclaimer stays

## 1.24.0 — 2026-12-28

- **Square groove lips (Ed's ask):** the edges of the groove's mouth, and the corners where the tongue meets the finger, are now square instead of rounded. That matches the fingers in Ed's lap tray, a separate design he printed and built. The tongue tips and groove floor keep the fillet. The gap between fingers still equals your clearance all the way round
- **More lock for the same settings:** the default joint goes from 1.22 to 1.62 mm, and 35°, 3 mm deep, 0.6 mm fillet, 0.21 mm clearance goes from 0.79 to 1.14 mm
- **Dovetail lock check back to 1 mm:** the 0.75 mm limit in 1.23.2 leaned on a prototype that turned out to have square lips and about 1.24 mm of lock. The angle limit stays at 35°
- **Reprint note:** don't mix new fingers or fit tests with ones printed from earlier versions. The settings and defaults are unchanged, so old links and design files still open
- Rebuilt the default finger STEP and STL files and the fit test starter set. The full 1,308-pair download is still the first version, with rounded lips, and is labelled that way
- Arm's Reach itself still isn't built, so the disclaimer stays

## 1.23.2 — 2026-12-28

- **Relaxed Dovetail lock check (Ed's ask):** it now passes at 0.75 mm of lock (was 1 mm) and at 35° or steeper (was 40°). Below 0.75 mm or below 35° still warns, and below 0.4 mm is still flagged as a problem. The reason: Ed built a lap tray, a separate design that borrows this dovetail, with 10 fingers, 35°, 3 mm depth, 0.6 mm fillet and 0.21 mm clearance, and it went together strong. Those settings give 0.79 mm of lock here
- Angles from 35 to 39° still get a note to print a fit test first, just not a warning
- No geometry or defaults changed. Arm's Reach itself still isn't built, so the disclaimer stays

## 1.23.1 — 2026-12-23

- **Full fit test array download:** Materials › Print now links the [full array](https://github.com/edjohnson100/arms-reach/releases/tag/fit-test-array-1) (1,308 pairs, 103 MB, a GitHub release download). The build package's README gives the address too when you add the starter set

## 1.23.0 — 2026-12-23

- **Dovetail fit test array (Ed's ask):** `cad/fit_array.py` makes one fit test pair, STL and STEP, for every buildable mix of angle (35 to 45°, 1° steps), depth (3 to 4 mm, 0.1 mm steps), fillet (0.5 to 0.8 mm, 0.1 mm steps) and clearance (0.15 to 0.30 mm, 0.05 mm steps). 1,308 of the 1,936 combinations are included. The other 628 would leave less than 1.2 mm of plastic above and below the groove in a 1/2" finger; `index.csv` lists each one. Both pieces of every pair are engraved with their settings
- **Starter set:** 36 of those pairs (2.8 MB, `cad/fit-tests/`) to find a clearance first, then a shape. Download it under Materials › Print, or tick "Add the fit test starter set" next to Download build package
- The full array is 103 MB, over GitHub's 100 MB limit for a file in a repo, so it's a separate release download (linked in 1.23.1)

## 1.22.1 — 2026-12-22

- **Version string (Ed's ask):** the footer on every tab, and Help & About, now show the version, with a link to this changelog
- **Plywood in mm no longer counts as invalid:** switching to mm showed the default 3/4" saddle as 19.05 mm, but the box only accepted steps of 0.1 mm, so browsers marked a correct value invalid. The mm boxes now accept steps of 0.01 mm, like calipers read. No dimension was ever wrong
- The in/mm menu still sets the unit for both plywood sheets, and now says so in its tooltip and its screen reader label. The greyed-out Target deployed length no longer counts as invalid while auto-reach fills it in

## 1.22.0 — 2026-12-21

- **Real plywood thicknesses (Ed's ask):** Your chair › Tray has two new inputs, **Tray plywood thickness** and **Saddle plywood thickness**. Type what your calipers say, in inches or millimetres. Typing 12 in inch mode is read as 12 mm. The unit you pick is remembered and carried by share links and design files
- **The rabbet joint follows your sheet:** the fingers print as thick as the tray plywood, the finger root and the rabbet are each half of it, so the tray ends and fingers sit flush top and bottom. The fit tests, rod channel and print pause layer, lock fingers, twist key grip, M4 screw length, sag estimate, foot and deck height all follow too. The dovetail keeps its flank shape and clearance; only the neck gets thicker or thinner
- **The saddle follows its own sheet:** top plate width, outer leg height, swivel pocket position and the plywood left under the bearing
- The cut list, its PDF and DXF, the assembly guide, build sheet, plywood STLs, STEP files, Fusion parameters and MCP prompt all use the measured thicknesses. New Fusion parameters `TrayRabbetDepth` and `PivotAboveSwivelDisc`; `PivotRise` and `DeckTopHeight` are now expressions of the plywood thicknesses
- New check, Tray plywood and rabbet, with the rabbet depth to cut. Warnings for tray plywood too thin for a 5.7 mm heat-set insert, and saddle plywood too thin under the swivel pocket
- `cad/fingers.py` has `--thickness` (mm), and `cad/parts.py` cuts the rabbet at half the sheet
- The defaults are still a true 1/2" and 3/4", so every STL for the default chair is byte-for-byte the same, and older links, design files and saved settings open as before
## 1.21.2 — 2026-12-21

- **Steadier scrolling (Ed's ask):** the yellow Design theory disclaimer is now a slim strip pinned to the very top of the page, above the header, on every tab. It stays the same size and in the same place whether the header is full or collapsed. The header still collapses as you scroll, but the page keeps room for its full height, so the content no longer jumps when it shrinks or grows. New wording: "Design theory — not built yet. Nothing here is built or tested. All numbers are estimates."
- The pink "Prototype · not yet built" chip in the header is gone, since the strip says it on every screen
- The "print the fit test, then prototype with something cheaper than your laptop" advice now lives in the Build tab's Assembly note, next to the fit test step
## 1.21.1 — 2026-12-21

- **Upholstery moved to Your chair (Ed's ask):** Chair upholstery now sits on the Your chair tab, right after Arm shape, so you set up the chair's look where you set up the chair. It's no longer on the Model tab. It still only changes the 3D chair, and it hides when the 3D model can't show
## 1.21.0 — 2026-12-21

- **Chair upholstery (Ed's ask):** Model tab › Chair upholstery picks the chair's finish (Fabric, Leather or Microsuede) and colour (nine swatches plus a colour picker). Fabric is the woven look from before, leather is smooth with a soft sheen and a fine pebble grain, microsuede is matte and fine. Looks only: nothing about the tray changes. It's remembered in your browser (`recliner-tray-chair`), and share links (`k`) and design files (`upholstery`) carry it; older links and files open in the default stone fabric
- **Overstuffed looks overstuffed (Ed's ask):** with the Overstuffed arm shape, the 3D chair gets a crowned seat cushion that rises to your measured seat height in the middle, a puffy front rail, a rounder back with deep pillow cushions, and padded panels bulging from the arm fronts below the crown, clear of the saddle. The other arm shapes are unchanged
## 1.20.1 — 2026-12-21

- **One plain bed warning (Ed's ask):** the Trim overlap to fit my bed checkbox is gone. Fingers are always sized as you set them, and when they're too long for your bed there's one warning that says how long they are and what a bigger printer needs: a bed with that much on one side, or a square bed that takes them laid diagonally. It also says how far to lower the overlap to print them on your own bed. The extra notes under Finger overlap and in the Advanced summary are gone, and the Finger overlap check no longer repeats it
- Older links, design files and saved settings now get the warning too instead of a quietly trimmed overlap
## 1.20.0 — 2026-12-21

- **Finger clearance spinner (Ed's ask):** Finger clearance is now a number box from 0 to 0.50 mm in 0.01 mm steps instead of five presets, for fine-tuning between fit test pairs. The five fit test pairs stay, and a value between them adds a sixth pair at your clearance (`fit_test_0.17mm`, say). `cad/fingers.py` also runs its interference checks at your `--clearance`
- **Overlap warns instead of trimming (Ed's ask):** Finger overlap is no longer cut down to fit your print bed. The fingers are sized as you set them, and if they outgrow the bed you get a warning with the bed size they need (straight, or corner to corner), so you can knowingly send them to a friend's bigger printer or a print service. New checkbox **Trim overlap to fit my bed** (Advanced) brings back the old trimming. Fingers too long for the bed are now a warning in the checks, not a failure
- The default overlap is now 3", what Ed's chair actually printed at on a 256 mm bed, so the default chair's parts don't change. Share links are now `f:3`; older links and design files, and settings saved in your browser before this, keep the old 4" default and keep trimming, so they open exactly as before
## 1.19.1 — 2026-12-20

- **Setup offers to install Python (Ed's ask):** if Python 3.9 or newer is missing, `cad\setup.bat` asks to install Python 3.12 with winget (just for you, no admin) and carries on; without winget it opens python.org's download page. `cad/setup.sh` offers Homebrew on macOS and apt, dnf or pacman on Linux. Both ignore Windows' Microsoft Store "python" stub, and nothing installs without a yes

## 1.19.0 — 2026-12-20

- **Every part in STEP (Ed's ask):** new `cad/parts.py` builds the swivel disc, far-arm foot and shim, knuckle leaf, travel stop, cord clip, the ticked accessories (twist key, laptop stand risers and stops, cupholder) and all five plywood parts as CadQuery solids, with true arcs for tweaking in Fusion. The plywood solids have their rabbets, stepped swivel and bearing pocket and countersunk M4 holes. With fingers.py and clevis.py, that's every part
- The page writes the sizes for your design to a spec (`cad/arms-reach-step-spec.json` in the build package). The Download STEP files button, `make_step.py` and the package's `step/` folder now include all of them. Volumes match the STLs to within 1% (the countersinks account for the plywood difference)
- **Plywood parts as STL (Ed's ask):** the print list has STLs of the five plywood parts for anyone who'd rather print the whole tray, and the package puts them in `stl/plywood/`. Most are bigger than a bed, so split them in your slicer

## 1.18.0 — 2026-12-20

- **STEP files from the app (Ed's ask):** `cad/setup.sh` (macOS, Linux) and `cad/setup.bat` (Windows) install CadQuery into a private `.venv` and start `cad/serve.py`, which runs the page at `http://127.0.0.1:8017`. Running that way, Fusion › STEP files with CadQuery has **Download STEP files (ZIP)**: fingers, lock fingers, fit test, rod test, pivot clevis and upright, built from the design open in the page, with the interference checks in `step-log.txt`. The build package adds them as `step/`
- The helper only listens on your own computer, refuses requests from other sites, and only accepts the fingers.py options the page can set, within their ranges
- Every build package has a `cad/` folder: `fingers.py`, `clevis.py` and a `make_step.py` set to that design (`pip install cadquery`, then `python cad/make_step.py`). The Fusion tab shows the same commands to copy
- **Fusion guide PDF:** Fusion has **Download Fusion guide (PDF)**: the design guide, the 13 core parameters, the Fusion MCP Server setup, the STEP commands and the prompt. In the package as `5-fusion-guide.pdf`
- **MCP prompt as Markdown:** **Download MCP prompt (Markdown)** on the Fusion tab, and `fusion/fusion-mcp-prompt.md` in the package (it was a .txt), with the setup steps above the prompt

## 1.17.0 — 2026-12-20

- **Download build package (Ed's ask):** one button on Your chair, Materials and Build zips up the whole build in `arms-reach-build-package.zip`:
  - `1-assembly-guide.pdf`, `2-build-sheet.pdf`, `3-hardware-list.pdf`, `4-plywood-cut-list.pdf`
  - `plywood/arms-reach-plywood.dxf`
  - `stl/` (tray parts), `stl/fit-tests/` and, when ticked on the Model tab, `stl/accessories/`
  - `arms-reach-chair.json` (design file), `SHARE.txt` (the full share link), `fusion/arms-reach-parameters.csv`, `fusion/fusion-mcp-prompt.txt`, `build-sheet.md` and a `README.txt` that lists it all
- **Assembly guide PDF:** the illustrated guide on the Build tab was web-only until now. **Download assembly guide (PDF)** prints it one step per page: the picture drawn from your design with its callouts, the You need box, the numbered steps and the tip. It draws the pictures even if the Assembly fold is closed, and falls back to words only where the 3D model can't run
- **Hardware list PDF:** Materials › Hardware has **Download hardware list (PDF)**, a printable checklist with tick boxes
- **Build sheet PDF:** Build › Build sheet has **Download build sheet (PDF)**: hardware, cut list, print list, checks, warnings, the steps in brief and the Fusion parameters
- The print list's ZIP button is now **Download all STLs (ZIP)**, so it isn't confused with the package

## 1.16.1 — 2026-12-20

- **Part preview turns long parts to fit the bed (Ed's ask):** when a part is too long to lie straight on your print bed but fits corner to corner, the 3D previewer now shows it turned 45° (or whatever angle fits a non-square bed best), the way you'd place it in the slicer. A part that only fits straight with a quarter turn is shown turned too
- The previewer's bed line now uses the part's real outline, tongues included, and says how much room is left at the corners. The default chair's fingers fit a 256 × 256 mm bed diagonally with about 2.6 mm to spare, so it flags that as tight. Before, it called them too big
- The Orientation line says when the part is turned. Section cuts and the Front and Side views still line up with the part. The STL files are unchanged: turn the part in your slicer

## 1.16.0 — 2026-12-20

- **Finger lock (Ed's design):** a 1/8" quick-release pin goes in at the front edge of the tray, through the front finger and into its neighbour, so the tray stays put closed or fully out. Pull the pin to slide it
  - The front finger gets a 3.5 mm hole right through it, half way along the overlap that's left at full extension (1.5" from its tip on the default chair). Its neighbour gets two blind holes, one for stowed and one for fully out, each stopping 2.5 mm short of its rod
  - The 3/16" rod runs down the middle of every finger, so the front finger's rod stops short of its hole: cut one rod shorter (241 mm on the default chair). Lock fingers always seal their rod in at the print pause, even with Open bore
  - Two new STLs, **finger lock front** and **finger lock neighbour**, in the downloads, the ZIP and the 3D previewer. The print list now has 2 lock fingers plus the regular ones, the hardware list adds the pin, and the Fusion parameters add LockHoleDiameter, LockHoleFromFingerTip and LockHoleDepth
  - The 3D model shows the pin, and the assembly guide places the lock fingers in step 8 and fits the pin in step 9
  - `cad/fingers.py` makes the same two fingers (new `--overlap` and `--side` options) and checks that the pin clears both fingers stowed and fully out, and is blocked half way. The default chair's STEP and STL files are in `cad/fingers/dovetail/`
- The lock fingers' holes need one more small library, clipper-lib 6.4.2 from jsDelivr. Nothing else depends on it

## 1.15.1 — 2026-12-20

- **Assembly guide, bench order (Ed's call):** the tray now goes together with every finger laid out on the bench in the stowed position, clamped square, and both tray solids screwed on while they're held that way. That keeps every finger square and aligned with its neighbours. Steps 8 and 9 are now **Lay out the fingers, stowed** and **Screw on both tray solids**, with new pictures

## 1.15.0 — 2026-12-19

- **Illustrated assembly guide:** the Build tab's Assembly is now a step-by-step picture guide, IKEA style but with plenty of words. Twelve steps run from the fit test to the first sit-down, and each one has:
  - a picture drawn from your own design, so it changes when you change your chair. The parts added in that step are yellow, everything already built is white, and labels name the new parts. Parts that go on in that step hover just above where they go, with a pink arrow home
  - a **You need** box with the parts, hardware and tools for that step, numbered instructions with your numbers in them, and a tip
  - a **Show this step on the 3D model** button, as before
- Step 1 uses the true dovetail cross-section from the checks, at your angle and clearance
- The steps now cover a few things the old list skipped: test-fitting the bare saddle before any hardware goes on, routing the bearing pocket next to the bearing step, and drilling the countersunk holes for the finger screws
- The Markdown build sheet carries the same steps, parts lists and tips
- The pictures need the 3D model. Without it you get the words, and step 1's cross-section
- Still design theory: the guide says so at the top

## 1.14.0 — 2026-12-19

- **Plywood cut list downloads:** two new buttons on the Materials tab's Plywood cut list, both built in your browser from your current design
  - **Download cut list (PDF):** the cut list with your chair's numbers, how much plywood of each thickness to buy, and one page per part with a dimensioned drawing (decimal inches plus the nearest 1/16") at a true scale with a scale bar, so it measures right when printed at 100%. Each page shows the pivot notch, rabbet, swivel pocket and finger screw holes that part needs
  - **Download DXF (CNC or Fusion):** every part as one closed outline in inches, laid out in two rows, with the swivel pocket, rabbet line, screw holes and part labels on their own layers (OUTLINE, POCKET, RABBET, DRILL, LABEL) so you can switch them off for cutting
- The saddle top plate note now says where the swivel pocket sits in both terms: 2.25" in from the outer edge of the plate, which is 1.5" in from the outside of the arm
- The PDF library (jsPDF 2.5.1, jsDelivr) loads only when you ask for a PDF; the DXF needs no library

## 1.13.0 — 2026-12-19

- **Ed's chair is the starting point:** a fresh page and **Reset everything** now load Ed's recliner with Ed's measured chair, tray and finger settings (10 fingers, 4" overlap, 40° dovetail, 3 mm deep, 0.5 mm fillets, 0.15 mm clearance, 3/16" rods with a print pause). Your laptop and printer values are unchanged
- **Share links still open correctly:** links now carry a new version number, and links made before this change fill in the old starting values for anything they left out, so they open exactly as they were shared. Design files hold every value, so they are unaffected
- The repo's finger, fit test and new rod test STEP/STL files in `cad/fingers/dovetail/` are regenerated for the new default chair, and `cad/fingers.py` uses the same defaults

## 1.12.1 — 2026-12-19

- **Ed's recliner template updated** to Ed's measured chair: arm top 23.75", arms 5" each, 23" between them, 11" flat. It now also sets the tray (12" deep, 23" max stowed, pivot 4" back, auto reach) and the Advanced finger settings (10 fingers, 4" overlap, 40° dovetail, 3 mm deep, 0.5 mm fillets, 0.15 mm clearance, 3/16" rods sealed in with a print pause). Your laptop and printer stay as you set them. The page's starting values and existing share links are unchanged

## 1.12.0 — 2026-12-19

- **Share my chair:** a new **Copy share link** button under the Your chair form. The link carries your measurements, tray settings, accessories and finger colour (only what differs from the defaults, so it stays short) and nothing is uploaded anywhere. Whoever opens it gets that chair in the form, with a note saying so and a **Back to my chair** button that restores what they had. A damaged link says so and leaves their chair alone, and every value read from a link is checked against the field's range and options
- **Save and open design files:** **Save design file** downloads `arms-reach-chair.json` with the full design; **Open design file** loads one back, on any device. The Download all ZIP now includes the same file, so a set of STLs always travels with the settings that made it
- Links made from the Claude artifact point at the live site

## 1.11.3 — 2026-12-19

- **Bed size for the overlap you set:** when Finger overlap is trimmed to fit your bed, the warning, the line under Finger overlap and the overlap check now say how long the fingers would be at the overlap you typed, and what bed prints them: the length needed along one side, or the smallest square bed that takes them corner to corner. Handy for asking a friend with a bigger printer, or a print service

## 1.11.2 — 2026-12-19

- **Accessories are made for your tray:** the Accessories section now says plainly that accessories are sized to the fingers you print (count, width, clearance and dovetail). If you change those after printing, the accessories you have may not fit, so reprint the keys and stand parts. The print list's twist key row names the finger settings it was sized for

## 1.11.1 — 2026-12-19

- **Clearer overlap trimming:** when your bed is too small for the Finger overlap you set, the page still trims it, but now says so where you look. The warning names Finger overlap and gives both numbers ("trimmed from 4" to 3""), the Finger overlap box gets the amber flag and a line under it ("Using 3", not 4": trimmed so each finger fits your bed"), the Advanced fold shows "⚠ check below" and "overlap trimmed to 3"" in its summary, and the overlap check turns amber with what you can change to keep more

## 1.11.0 — 2026-12-19

- **Accessories:** a new section under the Model tab's 3D view, for add-ons that lock onto the tray without drilling. Slide the tray out and the fingers leave open slots between them. Each accessory sits on a printed **twist key**: drop the key into a slot, give the accessory a quarter turn, and the key's toggle bar tucks under the fingers on both sides. The key is sized from your finger width, dovetail and clearance, and a cross-section shows how it locks. Take accessories off before you slide the tray in; they block the slide (and so stop it creeping shut)
- **Laptop stand:** brings back the tilt we took out. Pick 8° to 15°. Two risers lift the hinge side and two stops behind the near edge stop the laptop sliding toward you. The page works out which slots to use, the riser heights, and whether your laptop and tray suit it, and the 3D laptop tilts to match
- **Cupholder:** sits by the pivot end, where the fingers meet the plywood. Set the widest cup you use; the ring has a slot for a mug handle. The page warns if it lands where the laptop sits
- Tick **Add to my tray** and the accessory shows in the 3D model (slid out and deployed), and its parts join the print list, hardware list and ZIP. Each card also has its own STL and 3D-preview buttons. Choices are saved in this browser
- **Fix:** the part previewer now opens from any tab, not just Materials

## 1.10.0 — 2026-12-19

- **Views on Your chair:** the live preview beside the form now has the tray position buttons (Stowed, Flip up, Deployed, Swing away) and the camera views (Iso, Front, Side, Top, Joint, Seated), so you can check your chair from any angle while you type. Drag to rotate as before. The other model toggles stay on the Model tab

## 1.9.0 — 2026-12-19

- **Rod install help:** the help under Rod install now explains the two choices: Pause print seals the rod inside for good, and Open bore leaves the tip open so you slide the rod in after printing

- **Flagged inputs:** when a fit and load check turns amber or red, the settings behind it get the same colour: a stripe, a coloured box, and a small button naming the check (for example "⚠ Dovetail lock"). Tap it to jump to that check. A folded group, including Advanced, says "⚠ check below" when something inside it is flagged
- **Plain-words checks:** every check note has been rewritten in everyday language, with what a good value looks like
- **Show me pictures:** Far-arm support, Thigh clearance, Saddle inner leg, Dovetail neck and Dovetail lock have a Show me button. It opens a diagram drawn from your numbers. The dovetail one is a true cross-section of two neighbouring fingers, using the same profile as the STLs, with the lock and neck marked

## 1.8.0 — 2026-12-19

- **Seat below arm top:** a new Chair setting for how far the seat cushion sits below the arm top, where the tray spans. The 3D chair uses it (it was fixed at 6.5"), and each template has a typical value. Ed's recliner is 6". If your thigh clearance is as big as the seat drop, you get a warning to measure again
- **Room down the inside of the arm:** the old "Cushion gap depth", renamed, because it was never the cushion's thickness. It's how far a board can slide down between the mount arm and the cushion, and it sets the saddle's inner leg (½" less, to spare). Range is now 1–12"
- **Longer inner leg:** the leg can now run up to 10" (was capped at 2.5"), for chairs where it can drop all the way down beside the cushion. A new Saddle inner leg check turns amber past 4", and a warning asks you to check that the cushion clears it when you recline and to expect more leverage on the arm

## 1.7.0 — 2026-12-19

- **Finger filament colour:** pick the colour you'll print the fingers in, from a colour picker or ten common filament swatches, under the Model tab's controls. The fingers and their roots in the 3D model follow it, and your pick is remembered in this browser
- **Tray display modes:** Shaded, Edges and Wireframe, for the tray parts only (the chair, figure and laptop stay shaded). Edges draws Fusion-style lines wherever faces meet at more than 25°. Wireframe hides the surfaces and shows just those edges. Highlighted build steps show their edges in pink. Your choice is remembered

## 1.6.0 — 2026-12-19

Usability pass, prompted by an outside UX review.

- **Works without 3D:** if WebGL is off or the 3D library can't load, the Your chair form, templates, checks and tables all still work. The model area says what happened, with a Try again button, instead of showing a blank box. STL downloads still work without WebGL; the part preview tells you it needs WebGL
- **Slimmer top:** the "Design theory — not built yet" notice is now one slim line on every tab (it stays, and can't be dismissed). The header shrinks to one row once you scroll, with the tabs and Prototype chip still showing
- **Advanced fold:** finger count, overlap, the dovetail settings, clearance and stiffener rods now sit in an "Advanced: fingers and joint" fold under Tray, closed by default. Its title shows your current finger count, clearance and dovetail angle
- **Model toggles:** the buttons now keep fixed names (Laptop, Part labels, Dimensions, Seated figure) and turn yellow with a check mark when on. The laptop button used to report the wrong state to screen readers
- **Greyed-out settings explain themselves:** Arm top slope, Rod install and Target deployed length now say what unlocks them, with higher contrast
- **Headings:** section titles are smaller than the Arm's Reach title, as they should be
- **Skip link:** keyboard users can jump straight past the header to the current tab

## 1.5.0 — 2026-12-18

- **Printer bed X and Y:** the bed is no longer assumed square. Finger length limits, the print checks and the part previewer's bed all use your real X and Y, and diagonal fits are worked out at the best angle for the finger's width
- **Finger count:** pick Auto (about 3/4" wide, as before) or 6 to 24 fingers. A new Finger width check shows the width and joint count, warns when fingers get too narrow to hold the groove, and notes that wide fingers fit a shorter length on the bed and load each joint more
- **Collapsible form:** the Chair, Tray, and Laptop and printer groups on Your chair now fold open and closed, with the same large titles and right-hand chevron as the Checks block

## 1.4.0 — 2026-12-18

- **Finger overlap setting:** choose 2.75" to 4" of overlap at full extension (default 2.75", which keeps the plywood ends longest). More overlap spreads the handoff between the two combs, so the dovetails carry less load and joint slop causes less wobble. Elastic sag barely changes
- **Bed-aware finger length:** the longest finger now depends on your bed and the finger width (straight, or corner to corner less the finger width and a 10 mm margin). If your overlap would make the fingers too long to print, it's trimmed to fit and the page says so

## 1.3.0 — 2026-12-18

The fingers now lock together with a dovetail only. The hook and simple tongue-and-groove joints are gone.

- **Adjustable dovetail:** three new inputs under Tray: dovetail angle (15–60°, default 45°, which prints flat without support), depth (1–4 mm, default 2.5 mm) and fillet radius (0–1.5 mm, default 0.4 mm). A fillet of 0 gives sharp corners
- **Beefy tongue:** the neck sizes itself to use all the height left after 1.6 mm skins above and below the groove, and never drops under 3.0 mm. At the defaults it's 3.8 mm (the hook neck was 2.6 mm). If a steep, deep setting would thin the skins past 1.2 mm, the depth is cut back and the checks say so
- **Even clearance everywhere:** the groove is the neighbor's tongue grown by your clearance, so its floor corners get the fillet plus the clearance and its mouth gets the fillet minus the clearance. CadQuery confirms zero interference and a gap equal to the clearance at all five fit tests
- **New checks:** Dovetail neck and Dovetail lock. Lock is how far the tongue tip hooks behind the neighbor's groove lip after both are rounded (1.2 mm at the defaults), and it flags settings that would let fingers slide apart sideways or that overhang too far to print cleanly
- **Fusion parameters:** `DovetailAngle`, `DovetailDepth`, `DovetailFilletRadius`, `DovetailSkinThickness` and `DovetailNeckHeight` (an expression) replace the Hook parameters
- **Model tab:** the fingers in the 3D model now carry the real dovetail profile, the same one in the STLs, so you can see the tongues and grooves at the finger ends and on the edge fingers
- **Seated view:** the camera sits farther back and a little higher, so it takes in the whole tray with the top of the backrest in the foreground
- **fingers.py:** new `--angle`, `--depth` and `--fillet` options (the `--joint` option is gone), true arcs in the STEP files, flat-bottomed fit test dimples, and a lifted-apart check. STEP and STL files moved to `cad/fingers/dovetail/`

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
