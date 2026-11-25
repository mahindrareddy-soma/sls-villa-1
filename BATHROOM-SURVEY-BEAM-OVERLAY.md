# Grey survey bathroom beams — 25 November 2026

Owner requested visual survey beams at upper-floor bathroom 4-inch partitions, without separate beam graphics at the 9-inch walls.

The current furnished 2D proposal shows the following SVG-only overlays at their exact provisional survey coordinates and 241.3 mm width:

- First floor, rear bathroom ST1: B9 west boundary, cropped at B10 north face, and B10 north boundary.
- First floor, Bedroom 1 bathroom ST2: B7 north, B8 south, B11 east; B7/B8 cropped to the western sunken bay between B11 and B3.
- Second floor, rear bathroom: repeated B9/B10 ST1 reference only, with dashed grey outlines and an explicit unconfirmed-slab note. The survey establishes these sunken beams only at ground roof / first floor. No ST2 overlay is added on the second floor because no corresponding western bathroom exists there.
- B1/B2/B3 perimeter beam graphics are omitted at the 9-inch exterior-wall boundaries. The walls continue to display normally. Internal 4-inch partitions also retain their existing wall appearance, with grey beam footprints behind them.

`Bathroom beams` toggles the grey fills and beam labels. Hover/tap a grey footprint identifies its beam/bathroom/status. Floor notes distinguish first-floor survey references from unconfirmed second-floor repetition. The grey fills draw behind furniture and wall/opening/column symbols so the existing plan remains readable. Beam labels follow the Room labels toggle too.

These are survey-position overlays, not beams fitted to current architectural walls. Existing discrepancies remain visible. No wall, column, furniture, opening, stair or beam object is added to or edited in the canonical model or the private architectural model. Canonical JSON/GLB/3D and issued drawings remain held.

Implementation: `scripts/bathroom_survey_beam_overlay.py` reads `output/structural-survey-2026-11-25/structural-geometry.json`; `scripts/build_furnished_plans.py` places the cropped polygons into a separate SVG layer. Audit: `output/bathroom-survey-beam-overlay-validation.json`. The current standalone furnished plan, embedded 2D view, local Vercel copy and complete ZIP are refreshed; no live deployment.

Verification: exact source hash, unchanged model input, expected 0/5/2/0 beam counts per floor, grey fill, beam/label toggle, second-floor dashed outlines, four-floor selection, furniture/label controls, zoom/fit, mobile, print and embedded viewer. Backup: `revisions/before-bathroom-survey-beam-overlay`.
