# Villa opening plans

Open `Villa-Opening-Plans.html` directly in a browser. Self-contained: no server, internet, fonts or supporting files required.

Ground floor opens by default; tabs select ground, first, second and terrace. All 45 brick-wall opening entries (continuous bays combined) and 12 RCC column footprints per floor are included. Terrace footprints are projections, as in the source. Pure-black wall envelopes retain source thicknesses (typical exterior 203.2 mm, internal 100 mm); non-brick pooja inner partitions and outside bathroom/powder walls and standalone assemblies are omitted. Furniture and the separate lift package are excluded.

Each aperture has a width dimension line and W × H / sill / lintel-head label. Select its plan label or ledger row to see the elevation and site levels. Feet/inches, label/column visibility, zoom and current-floor printing are available. Stacked stair glazing is grouped on plan and listed separately in the ledger. The dining fixed lights, door and transom form one 3367 × 2970 mm continuous opening. Label 02 is positioned inside the kitchen, clear of south window 03.

Lintel/head means top of the modeled opening, not a designed RCC member. Dimensions are finished apertures unless the source explicitly identifies a timber assembly or nominal clear width. Granite-lined masonry recesses add 40 mm in each dimension. No structural or fabrication approval is implied.

Presentation uses north up, east right, west left. Model geometry and approved Vastu exceptions remain unchanged; no new traditional directional exception is introduced. The masonry PDF is refreshed alongside the model, retaining non-brick exclusions and direct-dimension presentation.

Refresh source extraction with `python3 scripts/build_masonry_opening_plans.py --data-only`, then rebuild with `python3 scripts/build_opening_plan_html.py` from the project root. The data-only command does not rewrite the PDF. It verifies that the existing masonry extraction matches the current model hash before using it. Generator combines contiguous aperture parts and excludes non-brick context; it does not update the source model or PDF.

Bedroom 1 open passage beside the bathroom is included as first-floor 04: 1185 mm clear × 2950 mm to modeled slab soffit, sill 0. It has no door object or separate modeled lintel. The vestibule hinged door and bathroom door remain separate entries.

Chrome checks passed: all four floors rendered, matching ledgers, opening elevations, units, visibility and zoom; zero page script errors. See `browser-validation.json` and `ground-floor-preview.png`.

20 October 2026: refreshed from the owner-finalised Bedroom 1 model. The 2 ft cupboard depth, 2 ft inter-bed gap and south-shifted study are retained in the villa model; this furniture-free opening plan retains unchanged wall/opening/column geometry. Source SHA is current.

17 November 2026. Ground, first and second floor plans incorporate the opening pin changes. Both north sit-outs have a 921.4 × 2750 mm glazed door bay and a 1312.6 × 1850 mm fixed window with a shared mullion. The door module head is 2400 mm. Current ledgers contain 13 ground, 17 first, 12 second and 2 terrace openings.
