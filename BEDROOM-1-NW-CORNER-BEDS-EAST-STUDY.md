# Bedroom 1 — northwest / north corner beds and east study

Historical placement: cupboard depth, north-bed east/west position and study positions superseded by BEDROOM-1-TWO-FOOT-CUPBOARDS-BED-GAP.md. Directions/windows retained.

20 October 2026. Latest owner correction governs: **first bed in northwest, head SOUTH; second bed head WEST, moved to NORTH wall**. The earlier suggested two-west-head stepped arrangement was not selected. The preceding layout is backed up at `revisions/before-bedroom1-nw-stepped-beds-east-study`.

Bed A (NW) platform: 900 × 2000 mm, local X 6.6284–7.5284 / Z 8.8154–10.8154. Separate 40 mm south head panel occupies Z 8.7754–8.8154. Bed B (north) platform: 1900 × 900 mm, local X 4.6884–6.5884 / Z 9.9154–10.8154, with separate 40 mm west head panel X 6.5884–6.6284. Its head panel meets Bed A's east side at the north corner. Neither platform overlaps. Both mattresses remain 900 × 1900 mm; Bed B uses a compact flush-length platform. Mattress tops 400 mm above FFL; headboards 650 mm high. Product/frame/mattress fit and joined-bed connection/gap detail must be resolved before manufacture.

Both bed north edges stop 20 mm before the modeled north wall inner face; Bed A stops 20 mm before the modeled west wall inner face. Those margins are geometric coordination allowances, not child entrapment certification or a furniture cutting tolerance.

South cupboards, as previously fitted, stay 2753.4 × 457.2 × 2400 mm. Clear cupboard-front distances: **756.2 mm to Bed A's head** and **1896.2 mm to Bed B's south side**. Bedroom entry remains 1185 mm. All storage, construction, windows/frames/granite/shades, doors, RCC/stairs/lift and other rooms/floors are exactly retained.

## East study

A straight two-seat **1800 × 400 mm desk**, nominally 750 mm high, is aligned to the east wall: local X 3.525–3.925 / Z 8.8054–10.6054. Both seats face east. The north L return was omitted because it would crowd/intersect the moved north bed. Chair bay beside Bed B's foot is **763.4 mm**, with 700 mm allocated for compact child chair use. This is not a through-route behind an occupied child. Tuck chairs when accessing the upper desk position; select adjustable furniture for the children's ages/heights, which remain unknown. A 400 mm top is compact: check actual schoolwork/device requirements before purchase.

## Fan

Existing owner-reported point remains local X 6.0244 / Z 9.086, assuming 5 ft from the modeled actual west/south inner faces. It is over the central open floor, south of Bed B and east of Bed A. Distances to platform centres are approximately 1.28 m (A) and 1.34 m (B). These are location comparisons, not proof of equal airflow. Fan diameter/drop/sweep, site datum and actual cooling remain unverified. No fan geometry was invented.

## Child details

Bed A is beside the west window; Bed B is below the north window. Window guards/stops, escape arrangements and cordless coverings remain necessary coordination items before child use; existing sills/screens do not establish fall protection. The bed junction needs a fitted connection/detail to avoid unintended gaps. Specify rounded furniture edges, anchored tall storage, recessed pulls and soft-close anti-jump cupboard tracks. These details are not modeled/tested hardware. Low platforms are retained; no bunk, ladder or overhead bed storage is introduced. Ages and age-appropriate product selection are pending.

Reference safety guidance retained from the preceding design: [CPSC window-fall guidance](https://www.cpsc.gov/s3fs-public/windows.pdf), [CPSC childproofing guidance](https://www.cpsc.gov/safety-education/safety-guides/kids-and-babies/Childproofing-Your-Home?language=en).

## Verification / files

7060 out-of-scope object records exactly match the backup; total stays 7087 (27 bed/study graphics replaced by 27). Beds, headboards, desk and cupboard volumes do not overlap; actual wall bounds are retained. A 750 mm diameter circulation-disc test on a 20 mm grid reaches both bed approaches and the study approach from the vestibule, including displayed chair footprints as obstacles. It does not certify occupied access, accessibility compliance or product safety. GLB nodes/transforms match JSON; hook is idempotent. Local Chrome viewer render passed with one canvas and zero page errors; viewer embedding and ZIP integrity/artifact checks passed. Existing south-head direction and prior west-head approval are retained; east-facing study introduces no new traditional directional exception identified. Traditional preferences are not scientific certification.

Source: `scripts/bedroom1_nw_corner_beds_east_study.py`, late hook after earlier kids layout. Validation: `scripts/check_bedroom1_nw_corner_beds_east_study.py` and `output/bedroom1-nw-corner-beds-east-study-validation.json`. Plan: `output/bedroom1-nw-corner-beds-east-study-plan.png`. Canonical JSON/GLB/viewer/ZIP refreshed. Opening/masonry drawings need no geometry change.
