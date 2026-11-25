# Furnished 2D plans

Current review state: the owner requested a 2D-only wall and door proposal on 25 November 2026. The default exporter now projects the private-copy proposal; see `FURNISHED-WALL-2D-PROPOSAL.md`. The canonical 3D model and drawings remain unchanged pending confirmation.

Added 25 November 2026 at the owner's request. Open `output/Villa-Furnished-Plans.html`, or use **2D furnished plans** in the main viewer header. The main viewer also accepts `#furnished`.

All floors appear together, with individual floor controls, furniture and room-label toggles, zoom, item identification, and print. North is up and east is right. Plans project the current model's furniture and fittings, wall sections at 1200 mm above FFL, columns, openings, balconies, stairs and lift envelope. Roofs are omitted to expose the layout. High-level furniture outlines are dashed. Small furniture hardware and supports are omitted for clarity. No dimensions or model geometry changed.

Regenerate with `python3 refresh_viewer.py`. This first runs the read-only `scripts/build_furnished_plans.py`, then embeds the standalone HTML in the main and local Vercel viewer copies and includes it in the complete ZIP. No external requests or libraries are needed by the standalone plans. Print uses A3 portrait, one visible floor per page; choose All floors to print four pages. Zoom does not affect print scale; plans fit the sheet and do not claim a construction scale.

Source SHA and projected counts are recorded in `output/furnished-plans-validation.json`. Browser interaction verification is in `output/furnished-plans-browser-validation.json`. Prior viewer template and refresh script are saved in `revisions/before-furnished-2d-plans`.
