# R52 east chajja - construction design for the mason

Created 2 December 2026 at the owner's request: a separate model of the R52 P04-P08-P10 chajja (on the ground-floor roof slab over the 3 in DPC) showing rebars, sizes, anchorage into the columns and the edge beam, and everything else needed to build it, with toggles including one for the concrete.

Open `output/chajja-construction-design/Chajja-Construction-Design.html` (self-contained). Regenerate with `python3 scripts/chajja_construction_design.py` (template `scripts/chajja-design-template.html`). Outputs: `chajja-construction-data.json` (all bars, schedule, basis) and `chajja-construction-validation.json` (147 bars, no bar-to-bar clash, covers kept).

Geometry is the R52 geometry unchanged (7217 mm, 651.6 mm from block face, 75 mm, 1:50, underside +3.9462 m). New in this design: an RCC wall band 203.2 x 150 mm on the DPC; a 12 mm movement joint at P08; epoxy rebar dowels (not plates) into P04/P08/P10 and the edge beam.

Reinforcement (Fe500D, M25, cover 30 mm; only 8, 10 and 16 mm bars): M1 8 mm @150 top main (43), MC 8 mm into columns (4), D1 8 mm @150 distribution (5 rows per slab), E1 8 mm trimmers (4), BS 8 mm stirrups @150 (41), BL 4 x 16 mm band bars per bay (8), BD 10 mm column dowels (16) and V1 10 mm straight dowels into the beam @300 (21). About 89 kg steel, 0.55 m3 concrete, 41 drilled holes (bottom cover to the 8 mm distribution bars is 29 mm: 1 mm short of 30 at 75 mm thickness; flagged for the engineer).

Viewer: only the new chajja concrete hides with its own toggle (existing columns, beam, slab and wall stay solid; a separate see-through option shows dowels inside them); a "Show only steel" toggle hides everything but the bars.

Open points, all shown in the viewer: structural engineer sign-off and scanning before drilling; the 75 mm thickness is marginal on the span/depth rule (direct deflection is small), a 100-125 mm tapered root would need owner approval; the chajja ends at the centre of P04 and P10; the main villa model still shows the older indicative anchor plates; wind uplift not calculated; existing beam/column sizes are assumed.

No Vastu change: the chajja location, direction and size are unchanged.

## Printable 2D sheets (steel, pillars and slab only)

`output/chajja-construction-design/Chajja-Print-Sheets.html`: six A3 landscape sheets (generate with `python3 -m scripts.chajja_print_sheets`): 1 plan 1:20 + enlarged plan at P04 1:10; 2 sections A-A (wall bay) and B-B (pillar zone) 1:5; 3 longitudinal section C-C, both bays, 1:12; 4 east elevation 1:20 + end view from north 1:10; 5 anchorage detail at P08 and movement-joint plan 1:8; 6 bar shapes, bar bending schedule and notes. Print landscape A3, no margins, 100 %.

## Images for the engineer

`output/chajja-construction-design/images/`: each of the six sheets as PNG (A3 at 200 dpi, 3308 x 2339 px) and SVG (vector), written by the same `python3 -m scripts.chajja_print_sheets` run (PNG needs `rsvg-convert`).

Correction made while preparing them: the four E1 end/joint trimmers all sit in front of P04/P08/P10, so they now stop 150 mm into the pillar and are epoxy-anchored in 12 mm holes like MC (45 holes in total, previously 41).

PDF: `output/chajja-construction-design/Chajja-Reinforcement-Drawings.pdf`, six vector A3 landscape pages, also written by `python3 -m scripts.chajja_print_sheets`.

## Thickness correction (2 Dec 2026)

Owner approved the recommended taper: 100 mm at the wall, 75 mm at the tip, soffit unchanged (top falls about 1:18). Span/depth check now passes (L/d 9.9), bottom cover is 30 mm at every distribution row (first row moved to 35 mm from the tip), steel unchanged, concrete about 0.60 m3. Main villa model updated to match.
