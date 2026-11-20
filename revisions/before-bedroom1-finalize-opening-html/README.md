# Villa opening plans

Open `Villa-Opening-Plans.html` directly in a browser. Self-contained: no server, internet, fonts or supporting files required.

Ground floor opens by default; tabs select ground, first, second and terrace. All 43 brick-wall opening entries (continuous bays combined) and 12 RCC column footprints per floor are included. Terrace footprints are projections, as in the source. Pure-black wall envelopes retain source thicknesses (typical exterior 203.2 mm, internal 100 mm); non-brick pooja inner partitions and outside bathroom/powder walls and standalone assemblies are omitted. Furniture and the separate lift package are excluded.

Each aperture has a width dimension line and W × H / sill / lintel-head label. Select its plan label or ledger row to see the elevation and site levels. Feet/inches, label/column visibility, zoom and current-floor printing are available. Stacked stair glazing is grouped on plan and listed separately in the ledger. The dining fixed lights, door and transom form one 3367 × 2970 mm continuous opening. Label 02 is positioned inside the kitchen, clear of south window 03.

Lintel/head means top of the modeled opening, not a designed RCC member. Dimensions are finished apertures unless the source explicitly identifies a timber assembly or nominal clear width. Granite-lined masonry recesses add 40 mm in each dimension. No structural or fabrication approval is implied.

Presentation uses north up, east right, west left. Model geometry and approved Vastu exceptions remain unchanged; no new traditional directional exception is introduced. The existing masonry PDF remains unchanged, including its non-brick exclusions and direct-dimension presentation.

Rebuild with `python3 scripts/build_opening_plan_html.py` from the project root. It verifies that the existing masonry extraction matches the current model hash before using it. Generator combines contiguous aperture parts and excludes non-brick context; it does not update the source model or PDF.

Bedroom 1 open passage beside the bathroom is included as first-floor 04: 1185 mm clear × 2950 mm to modeled slab soffit, sill 0. It has no door object or separate modeled lintel. The vestibule hinged door and bathroom door remain separate entries.

Chrome checks passed: all four floors rendered, matching ledgers, opening elevations, units, visibility and zoom; zero page script errors. See `browser-validation.json` and `ground-floor-preview.png`.
