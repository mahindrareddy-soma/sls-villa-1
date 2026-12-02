# R52 east chajja - construction design for the mason

Created 2 December 2026 at the owner's request: a separate model of the R52 P04-P08-P10 chajja (on the ground-floor roof slab over the 3 in DPC) showing rebars, sizes, anchorage into the columns and the edge beam, and everything else needed to build it, with toggles including one for the concrete.

Open `output/chajja-construction-design/Chajja-Construction-Design.html` (self-contained). Regenerate with `python3 scripts/chajja_construction_design.py` (template `scripts/chajja-design-template.html`). Outputs: `chajja-construction-data.json` (all bars, schedule, basis) and `chajja-construction-validation.json` (147 bars, no bar-to-bar clash, covers kept).

Geometry is the R52 geometry unchanged (7217 mm, 651.6 mm from block face, 75 mm, 1:50, underside +3.9462 m). New in this design: an RCC wall band 203.2 x 150 mm on the DPC; a 12 mm movement joint at P08; epoxy rebar dowels (not plates) into P04/P08/P10 and the edge beam.

Reinforcement (all Fe500D, M25, cover 30 mm): M1 8 mm @150 top main (43), MC 8 mm into columns (4), D1 6 mm @150 distribution (5 rows per slab), E1 8 mm trimmers (4), BL 4 x 10 mm per bay band bars, BS 6 mm @150 stirrups (41), V1 8 mm @300 L-dowels into the beam (21), BD 10 mm column dowels (16). About 54 kg steel, 0.55 m3 concrete, 41 drilled holes.

Open points, all shown in the viewer: structural engineer sign-off and scanning before drilling; the 75 mm thickness is marginal on the span/depth rule (direct deflection is small), a 100-125 mm tapered root would need owner approval; the chajja ends at the centre of P04 and P10; the main villa model still shows the older indicative anchor plates; wind uplift not calculated; existing beam/column sizes are assumed.

No Vastu change: the chajja location, direction and size are unchanged.
