# Wall and door revision — 2D proposal only

Owner requested this revision on 25 November 2026, with an explicit hold on changing the 3D model and drawing set until the 2D proposal is confirmed. The current `output/Villa-Furnished-Plans.html` and the main viewer's **2D furnished plans** button show the proposal with a visible status banner. `output/Villa-Furnished-Plans-Approved.html` preserves the prior approved plan for comparison.

- Main-house exterior masonry: 228.6 mm (9 inches), outside faces flush with the actual outside column planes: local east X0, west X7825, south Z0 and north Z11137 mm. The ground stair-back wall is included. Terrace stair-bay masonry follows the west plane. Terrace parapets remain as modeled.
- Ground bedroom north wall: north face Z3810 mm, flush with P05/P06 hall-side column faces; 100 mm body thickness, leaving offsets inside the bedroom.
- Kitchen/bedroom divider: 100 mm retained thickness, bedroom-side face X3650 mm, flush with the P05 bedroom-side column face. Kitchen-side column projection remains.
- Owner clarified the opposite door jamb, rather than the P05 stub: the west jamb has a 228.6 × 228.6 mm square in plan. This thickens only the door-end portion of the existing north wall. The remaining wall body stays 100 mm. The P05 stub remains 225 × 100 mm. The west end closes against the new exterior-wall inner face; neither column nor doorway moves along X.
- Kitchen south utility door: 914.4 mm clear aperture, X1705.8–2620.2. Cupboard-side jamb retained; widening toward the window avoids moving the cupboards.
- Kitchen south window: 750 mm, X727.2–1477.2, retaining 228.6 mm finished wall between the window and door.
- Owner clarified that the guest south window should shorten by 125 mm: 537.6 mm width, X3650–4187.6, retaining its other jamb. This resolves the junction with the shifted divider.
- Owner confirmed main-house walls only: the separate ground wet-room enclosure's 4 inch panels remain unchanged.

`scripts/furnished_wall_proposal.py` applies the proposal to a deep copy of the canonical model solely for SVG extraction. No proposed 3D JSON/GLB is produced. `build_furnished_plans.build(proposal=False)` can render the approved model. `refresh_viewer.py` currently calls the default proposal mode so the 2D view retains this review state across viewer refreshes. Approval must precede any change to `build_model.py`, its hooks, the canonical JSON/GLB, opening data or drawing PDFs.

Furniture remains in its original position for this review; associated finished fittings and full-height cabinetry must be coordinated when the approved wall geometry is implemented in 3D. Existing granite reveal envelopes are projected with the revised openings; the proposal is a layout review, not a frame fabrication drawing.

Validation: `output/furnished-wall-proposal-validation.json` records numeric geometry checks and the source model hash. `output/furnished-plans-browser-validation.json` records interactive checks, mobile layout and four-page printing. Prior exporter and refresh sources are in `revisions/before-nine-inch-2d-proposal`.
