# Wall and door revision — 2D proposal only

Owner requested this revision on 25 November 2026, with an explicit hold on changing the 3D model and drawing set until the 2D proposal is confirmed. The current `output/Villa-Furnished-Plans.html` and the main viewer's **2D furnished plans** button show the proposal with a visible status banner. `output/Villa-Furnished-Plans-Approved.html` preserves the prior approved plan for comparison.

- Main-house exterior masonry: 228.6 mm (9 inches), outside faces flush with the actual outside column planes: local east X0, west X7825, south Z0 and north Z11137 mm. The ground stair-back wall is included. Terrace stair-bay masonry follows the west plane. Terrace parapets remain as modeled.
- Ground bedroom north wall: north face Z3810 mm, flush with P05/P06 hall-side column faces; 100 mm body thickness, leaving offsets inside the bedroom.
- Kitchen/bedroom divider: 100 mm retained thickness, bedroom-side face X3650 mm, flush with the P05 bedroom-side column face. Kitchen-side column projection remains.
- Owner clarified the opposite door jamb, rather than the P05 stub: the west jamb has a 228.6 × 228.6 mm square in plan. This thickens only the door-end portion of the existing north wall. The remaining wall body stays 100 mm. The P05 stub remains 225 × 100 mm. The west end closes against the new exterior-wall inner face; neither column nor doorway moves along X.
- Kitchen south utility door: 914.4 mm clear aperture, now X1807–2721.4, shifted 101.2 mm west from the first proposal. There is 228.6 mm to the west cupboard **body/front face**, with 176.6 mm to the nearest projecting handle.
- Kitchen south window: enlarged from the first proposal's 750 mm to 851.2 mm, X727.2–1578.4. The 228.6 mm finished wall between window and door follows the shifted door.
- West kitchen cupboards: moved 125 mm toward the divider, backs flush to kitchen wall face X3550, body fronts X2950. South ends start at wall face Z228.6. Fronts/handles follow.
- South kitchen counter/worktop: X828.6–1757, 928.4 mm long, rear face Z228.6, 50 mm short of the door aperture. High cabinet follows the shorter run. East base cupboards/worktop and associated fixtures follow the revised east wall; the south end is trimmed to clear the wall.
- Guest TV console: reduced by 57.864 mm from 1600 to 1542.136 mm, X4847.864–6390, meeting the thickened jamb. Its rear face and neighboring north cupboard meet the north wall at Z3710. Drawer fronts, TV frame and screen follow.
- Ground stair 2D surfaces: lower flight Z3810–4810, upper flight/arrival Z4860–5860. The lower flight meets the north-wall face without area overlap; flight separation reduces from 139 to 50 mm. Tread widths, X goings and levels are retained. Landing west edge snaps from X7595 to X7596.4 to meet the wall; resulting plan width 915.8 mm. The 3D steel meshes and guard details have not changed; these are proposed plan adjustments for later coordination.
- Owner clarified that the guest south window should shorten by 125 mm: 537.6 mm width, X3650–4187.6, retaining its other jamb. This resolves the junction with the shifted divider.
- Owner confirmed main-house walls only: the separate ground wet-room enclosure's 4 inch panels remain unchanged.

`scripts/furnished_wall_proposal.py` applies the proposal to a deep copy of the canonical model solely for SVG extraction. No proposed 3D JSON/GLB is produced. `build_furnished_plans.build(proposal=False)` can render the approved model. `refresh_viewer.py` currently calls the default proposal mode so the 2D view retains this review state across viewer refreshes. Approval must precede any change to `build_model.py`, its hooks, the canonical JSON/GLB, opening data or drawing PDFs.

Only the requested ground-floor furniture groups and necessary kitchen corner fittings change in this proposal; other furniture remains in its original position. scripts/furnished_layout_refinements.py applies these later refinements to the private 2D copy. Associated finished fittings and stair steel/guards must be coordinated when the approved layout is implemented in 3D. Existing granite reveal envelopes are projected with the revised openings; the proposal is a layout review, not a frame fabrication drawing.

Validation: `output/furnished-wall-proposal-validation.json` records numeric geometry checks and the source model hash. `output/furnished-plans-browser-validation.json` records interactive checks, mobile layout and four-page printing. Prior exporter and refresh sources are in `revisions/before-nine-inch-2d-proposal`.

## Survey column-size correction, 25 November 2026

Owner authorized per-dimension survey corrections only where deviation exceeds 25.4 mm, with adjoining wall coordination. Ten columns / ten dimensions corrected; P5/P9 and every dimension within tolerance retained. Column centers fixed. West stair-back wall south endpoint extends 34.5 mm to revised P6 north face; 24 other wall strips already covered behind reduced columns. Private 2D proposal only; canonical JSON/GLB, 3D and issued drawings remain held. See [COLUMN-SIZES-2D-SURVEY.md](COLUMN-SIZES-2D-SURVEY.md) and `output/column-sizes-2d-survey-validation.json`. New hook `scripts/furnished_survey_columns.py` runs after existing furniture/stair refinements; column footprints paint over walls.

## Grey bathroom survey-beam overlay, 25 November 2026

Grey 241.3 mm survey-position beam footprints added as an SVG-only layer at internal 4-inch bathroom partitions. First floor: B9/B10 around rear ST1 and B7/B8/B11 around western ST2; B1/B2/B3 omitted at 9-inch exterior walls. Second-floor rear repeats only ST1 B9/B10 as dashed unconfirmed slab references. Bathroom beams checkbox and identifying tooltips added; exact survey offsets remain visible. Architectural and survey geometry, 3D and issued drawings unchanged. See BATHROOM-SURVEY-BEAM-OVERLAY.md and output/bathroom-survey-beam-overlay-validation.json.
