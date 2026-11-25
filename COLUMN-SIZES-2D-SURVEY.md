# Column sizes — current 2D proposal, 25 November 2026

Owner requested survey-size corrections where deviations exceed 1 inch and coordination of adjacent walls. This continues the current 2D review: canonical JSON/GLB, 3D scene and issued drawings remain held under the existing instruction until 2D confirmation.

Rule applied separately to E–W and N–S dimensions: retain deviations ≤25.4 mm; replace deviations >25.4 mm with the immutable survey value. Keep existing column centers and vertical dimensions. No column position or beam alignment change is included.

| Column | Previous E–W × N–S mm | Revised E–W × N–S mm | Change |
|---|---|---|---|
| P1 | 230 × 450 | 230 × 381 | N–S reduced 69 |
| P2 | 450 × 230 | 381 × 230 | E–W reduced 69 |
| P3 | 230 × 450 | 230 × 381 | N–S reduced 69 |
| P4 | 230 × 450 | 230 × 381 | N–S reduced 69 |
| P5 | 450 × 230 | 450 × 230 | Within tolerance; retained |
| P6 | 230 × 450 | 230 × 381 | N–S reduced 69; E–W 24 mm deviation retained |
| P7 | 450 × 230 | 381 × 230 | E–W reduced 69 |
| P8 | 230 × 450 | 230 × 381 | N–S reduced 69 |
| P9 | 230 × 450 | 230 × 450 | Within tolerance; retained |
| P10 | 450 × 230 | 381 × 230 | E–W reduced 69 |
| P11 | 450 × 230 | 393.7 × 230 | E–W reduced 56.3 |
| P12 | 450 × 230 | 393.7 × 230 | E–W reduced 56.3 |

Ten columns / ten plan dimensions change. Their ground, first and second-floor bodies/cutaway markers and applicable terrace projections/support footprints are coordinated: 76 drawing representations. Columns are now painted over masonry so their exact footprints stay legible and previously covered wall strips show at the reduced faces. Centers and the house wall envelope remain fixed; columns need not remain flush with that envelope after resizing.

The ground west stair-back wall start moves from local Z3810 to Z3775.5, extending its south end by 34.5 mm to meet the new P6 north face. Only that endpoint plane moves. Twenty-four other wall segments already extend through the old column footprint; reducing the column reveals existing masonry without requiring a fabricated infill or changing a door/window jamb. No wall needs shortening because all ten column corrections reduce a dimension.

Implementation: `scripts/furnished_survey_columns.py` runs at the end of `furnished_wall_proposal.apply`, on the private furnished-plan copy only. It can be disabled with `column_survey=False` for before/after validation. The previous wall/furniture/stair refinements run first. Read-only survey data remains at `output/structural-survey-2026-11-25/survey-data.json`.

Updated outputs: `output/Villa-Furnished-Plans.html`, embedded 2D panel in `output/villa-002-viewer.html`, local Vercel entry, complete ZIP and current 2D survey comparison. No live deployment. The comparison labels its corrected 2D column source separately from canonical 3D. Its survey remains provisional with the existing dimensional closure conflicts.

Validation: `python3 -m scripts.check_column_sizes_2d_survey`; exact centers/heights, threshold schedule, all other proposal objects, openings/furniture/stairs/beams retained, endpoint-only wall edits, and idempotent column hook. Audit: `output/column-sizes-2d-survey-validation.json`. Browser checks cover four floors, furniture/label toggles, zoom/fit, print, mobile and the embedded panel. Backup: `revisions/before-2d-survey-column-sizes`.
