# Bathroom size check — 25 November 2026

Current private 2D proposal, after 1-inch column-size correction; no geometry changed by this audit.

Dimensions below are **east–west × north–south**, in mm. Feet/inches rounded to nearest 1/8 inch. These are model/proposal measurements, not a site size certification.

| Floor | Bathroom | Width × depth mm | Approx. feet/inches | Rectangle area m² |
|---|---|---|---|---:|
| First | Rear bathroom | 2721.4 × 1646.4 | 8′ 11 1/8″ × 5′ 4 7/8″ | 4.481 |
| Second | Rear bathroom | 2721.4 × 1646.4 | 8′ 11 1/8″ × 5′ 4 7/8″ | 4.481 |
| First | Bedroom 1 bathroom | 2721.4 × 1415.0 | 8′ 11 1/8″ × 4′ 7 3/4″ | 3.851 |
| Ground | Guest bathroom | 1617.1 × 2617.0 | 5′ 3 5/8″ × 8′ 7″ | 4.232 |
| Ground | Powder room | 1617.1 × 1060.4 | 5′ 3 5/8″ × 3′ 5 3/4″ | 1.715 |

## Actual geometry versus nominal labels

Upper rear bathrooms: inner faces X228.6–2950 and Z228.6–1875. The old nominal room/floor label is 2800 ×1725 mm; actual current wall-face size is 2721.4 ×1646.4 mm.

Bedroom 1 bathroom: inner faces X4875–7596.4 and Z6047–7462. Old label is 2800 ×1415 mm; actual width is 2721.4 mm.

Ground sizes in the table describe the existing waterproof floor/panel-defined rectangles. The house wall west face is X7825, while floor and cross-panel east ends are X7878.2. That leaves a **53.2 mm unclosed/unfinished strip**. The full house-wall-to-west-panel span is **1670.35 mm**, rather than the **1617.15 mm** floored span. Do not claim the larger span is a fully enclosed finished room until the strip is coordinated. The strip predates the column correction; separate ground wet-room panels were intentionally held unchanged.

No bathroom walls moved during the latest column correction. The only wall length edit was the ground stair-back wall outside these wet rooms.

## Local column projections

- Rear bathroom, floor 1: P01 occupies 1.4 × 186.9 mm at the room corner. Wall-face rectangle above excludes neither this column nor fixtures; free plan area after the column is approximately 4.480 m².
- Rear bathroom, floor 2: P01 occupies 1.4 × 186.9 mm at the room corner. Wall-face rectangle above excludes neither this column nor fixtures; free plan area after the column is approximately 4.480 m².
- Bedroom 1 bathroom, floor 1: P07 occupies 186.9 × 65.0 mm at the room corner. Wall-face rectangle above excludes neither this column nor fixtures; free plan area after the column is approximately 3.839 m².

The P7 projection reduces Bedroom 1 bathroom clear E–W span locally to 2534.5 mm over the southernmost 65 mm. Beyond the column, clear width is 2721.4 mm. Rear bathroom P1 projection is only 1.4 mm wide along the first 186.9 mm from the south inner wall. Fixture footprints are not deducted from the listed room areas.

## Survey sunken boundaries

| Survey boundary / corresponding first-floor room | Beam clear mm | Current room clear mm | Room minus beam clear mm |
|---|---|---|---|
| ST1 / Rear bathroom | 2489.20 × 1485.90 | 2721.40 × 1646.40 | +232.20 × +160.50 |
| ST2 / Bedroom 1 bathroom | 2552.70 × 1035.05 | 2721.40 × 1415.00 | +168.70 × +379.95 |

These are different measurement references: beam-face internal spans versus wall-face room dimensions. Masonry may occupy beam widths, so a room larger than the beam-clear bay is not alone evidence of a clash. Wall/beam placement needs joint coordinate review using the still-provisional survey. ST1/ST2 do not describe the external ground bathrooms. Presence of the same sunken beam layout at other slab levels remains unconfirmed.

## Remaining coordination

- No bathroom wall-to-wall rectangle changed in the column-size correction. P1/P7 local column intrusion reduced.
- Ground wet-room floors/panel end planes start at local X7878.2; current house outer west face is X7825, leaving a 53.2 mm closure/floor strip to coordinate.
- Upper rear room labels still state 2800 × 1725 mm and Bedroom 1 label 2800 × 1415 mm. These floor/nominal values exceed current face-to-face geometry; audit uses actual wall faces.
- Survey has no corresponding measurements for the external ground guest bathroom/powder room. ST1/ST2 identify beam boundaries at ground roof / first floor, not ground wet-room sizes.
- ST1 applicability at second-floor slab is unconfirmed; the second rear bathroom has matching architectural geometry but is not independently survey-verified.

Source model SHA-256: `e9315bbc0279580f362c7ce8ae8cb067821bf4e7598368dc60397136872ac79f`. Read-only audit; source hash verified unchanged. Re-run `python3 -m scripts.check_bathroom_sizes`.
