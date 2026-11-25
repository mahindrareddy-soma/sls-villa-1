# Survey versus villa model — 2D comparison

25 November 2026. Delta = **model − survey**, in mm unless stated. No model or survey inputs changed.

## References and registration

- Canonical model: `output/villa-002-model.json`, SHA-256 `e9315bbc0279580f362c7ce8ae8cb067821bf4e7598368dc60397136872ac79f`.
- Current furnished-plan 2D proposal is applied to a private copy using the same existing exporter functions. Its column dimensions include the owner-authorized per-dimension 25.4 mm tolerance correction; canonical 3D remains held. Ground, first and second floor corrected column footprints match one another.
- Origin is the same SE external corner. North is up/east right; +X west/+Y north. Only world-origin subtraction and meters-to-mm conversion are used; no rescaling, alignment shift, rotation or best-fit registration.
- House-beam comparison is at the ground-floor roof / first-floor floor structure. Architectural context can show GF or first-floor wall sections at FFL +1200 mm. No upper or stair half-landing beam is substituted for the surveyed slab level.
- Canonical column sizes are tagged **indicative**. The current 2D proposal uses survey sizes where each plan dimension differed by more than 25.4 mm, preserving all centers and dimensions within tolerance. The survey is provisional with known perimeter/beam conflicts. This comparison locates differences; neither input is treated as a corrected final record.

## Overall footprint

| Reference | Model mm | Survey/provisional mm | Model − survey mm |
|---|---:|---:|---:|
| Width, south chain | 7825.0 | 7785.1 | +39.9 |
| Width, north implied chain | 7825.0 | 7858.4 | -33.4 |
| N–S, east chain | 11137.0 | 10515.6 | +621.4 |
| N–S, west chain | 11137.0 | 10922.0 | +215.0 |

The model has a rectangular 7,825 × 11,137 mm reference footprint. The survey does not close to a single footprint: west/east heights differ 406.4 mm; north/south widths differ 73.3 mm. In particular, do not interpret the 621.4 mm east-chain delta as an established building-length correction.

## Column center positions

Positive ΔX = model farther west; positive ΔY = model farther north. Center offsets include both position and column-size effects. Face deltas are separately available in the CSV/JSON.

| Column | Survey center X,Y mm | Model center X,Y mm | ΔX mm | ΔY mm | Offset mm |
|---|---|---|---:|---:|---:|
| P1 | 114.30, 190.50 | 115.00, 225.00 | +0.70 | +34.50 | 34.51 |
| P2 | 4660.90, 120.65 | 4690.00, 115.00 | +29.10 | -5.65 | 29.64 |
| P3 | 7664.45, 190.50 | 7710.00, 225.00 | +45.55 | +34.50 | 57.14 |
| P4 | 114.30, 3619.50 | 115.00, 3805.00 | +0.70 | +185.50 | 185.50 |
| P5 | 3200.40, 3549.65 | 3425.00, 3695.00 | +224.60 | +145.35 | 267.53 |
| P6 | 7658.10, 3619.50 | 7710.00, 3585.00 | +51.90 | -34.50 | 62.32 |
| P7 | 7594.60, 6007.10 | 7600.00, 5997.00 | +5.40 | -10.10 | 11.45 |
| P8 | 120.65, 7353.30 | 115.00, 7622.00 | -5.65 | +268.70 | 268.76 |
| P9 | 3403.60, 7531.10 | 3475.00, 7512.00 | +71.40 | -19.10 | 73.91 |
| P10 | 530.50, 10401.30 | 520.00, 11022.00 | -10.50 | +620.70 | 620.79 |
| P11 | 3635.65, 10401.30 | 3585.00, 11022.00 | -50.65 | +620.70 | 622.76 |
| P12 | 7588.25, 10807.70 | 7600.00, 11022.00 | +11.75 | +214.30 | 214.62 |

## Column sizes

| Column | Survey E–W × N–S mm | Model E–W × N–S mm | Δ E–W mm | Δ N–S mm |
|---|---|---|---:|---:|
| P1 | 228.6 × 381 | 230 × 381 | +1.4 | +0 |
| P2 | 381 × 241.3 | 381 × 230 | +0 | -11.3 |
| P3 | 241.3 × 381 | 230 × 381 | -11.3 | +0 |
| P4 | 228.6 × 381 | 230 × 381 | +1.4 | +0 |
| P5 | 457.2 × 241.3 | 450 × 230 | -7.2 | -11.3 |
| P6 | 254 × 381 | 230 × 381 | -24 | +0 |
| P7 | 381 × 228.6 | 381 × 230 | +0 | +1.4 |
| P8 | 241.3 × 381 | 230 × 381 | -11.3 | +0 |
| P9 | 228.6 × 457.2 | 230 × 450 | +1.4 | -7.2 |
| P10 | 381 × 228.6 | 381 × 230 | +0 | +1.4 |
| P11 | 393.7 × 228.6 | 393.7 × 230 | +0 | +1.4 |
| P12 | 393.7 × 228.6 | 393.7 × 230 | +0 | +1.4 |

## Each measured clear gap

The main delta compares the model to the **raw supplied measurement**, not to a conflicting provisional placement. Both survey values are shown to distinguish these cases.

| Pair / direction | Raw survey mm | Plotted survey mm | Model mm | Δ raw mm | Δ raw inches |
|---|---:|---:|---:|---:|---:|
| P1–P2 west | 4241.8 | 4241.8 | 4269.5 | +27.7 | +1.0906 |
| P2–P3 west | 2692.4 | 2692.4 | 2714.5 | +22.1 | +0.8701 |
| P1–P4 north | 3048 | 3048 | 3199 | +151 | +5.9449 |
| P4–P8 north | 3352.8 | 3352.8 | 3436 | +83.2 | +3.2756 |
| P8–P10 north | 2743.2 | 2743.2 | 3094.5 | +351.3 | +13.8307 |
| P10–P11 west | 2717.8 | 2717.8 | 2677.65 | -40.15 | -1.5807 |
| P11–P12 west | 3632.2 | 3558.9 | 3621.3 | -10.9 | -0.4291 |
| P12–P7 south | 4572 | 4572 | 4795 | +223 | +8.7795 |
| P7–P6 south | 2082.8 | 2082.8 | 2106.5 | +23.7 | +0.9331 |
| P6–P3 south | 3048 | 3048 | 2979 | -69 | -2.7165 |
| P4–P5 west | 2743.2 | 2743.2 | 2970 | +226.8 | +8.9291 |
| P5–P6 west | 3962.4 | 4102.1 | 3945 | -17.4 | -0.6850 |
| P8–P9 west | 3048 | 3048 | 3130 | +82 | +3.2283 |
| P5–P9 north | 3632.2 | 3632.2 | 3477 | -155.2 | -6.1102 |

P10 east-face inset: survey 340 mm versus model 295 mm, a model-minus-survey difference of **−45 mm (−1.7717 in)**. Neither has a column at the actual NE external corner.

## Beam comparison

The survey records 11 beams, each 241.3 mm wide and 457.2 mm overall depth including slab. The current model contains four relevant explicit beam objects at this level, each only a segment of a surveyed run. Other apparent plan bands may be walls, slab edges, steel stairs or lift/support proposals and are not identified as corresponding surveyed RCC beams.

- **B1:** No explicit corresponding south-perimeter house beam object.
- **B2:** Only P4–P8 segment: R49 glazing boundary beam, conceptual 230 mm width / 300 mm depth. P1–P4 and P8–NE runs not explicitly modeled.
- **B3:** Only P6–P7 segment: R43 ground-roof beam, conceptual 300 mm width / 300 mm depth. Other west-perimeter runs not explicitly modeled.
- **B4:** Only P11–P12 segment: owner-confirmed existing RCC, 230 mm provisional width; owner-confirmed 452 mm overall depth including 150 mm slab. P10–P11–NE runs not explicitly modeled.
- **B5:** No explicit corresponding P4–P5–P6 house beam object.
- **B6:** No explicit corresponding P5–P9–P11 beam object. The model columns must not be treated as a modeled B6. Survey B6 now angled 2.100197°.
- **B7:** Only P8–P9 segment: indicative lounge support envelope, 230 mm width / 300 mm depth. Skewed approximately 1.875° south of west, versus horizontal survey B7; no explicit extension west to B3.
- **B8:** No explicit corresponding P7–B6 beam object. Stair-plinth B1–B4 are unrelated objects/IDs.
- **B9:** No explicit corresponding sunken-boundary beam object.
- **B10:** No explicit corresponding sunken cross-beam object.
- **B11:** No explicit corresponding western sunken-boundary beam object.

For the P11–P12 RCC segment, overall depth differs by −5.2 mm from the survey; modeled width differs by −11.3 mm but remains provisional. R43 west segment is 58.7 mm wider and 157.2 mm shallower than the survey section. R49 east and lounge segments are 11.3 mm narrower and 157.2 mm shallower; those depths are conceptual/indicative, not confirmed measurements.

B6 survey angle cannot be compared to an explicit villa B6 because none is modeled. A line joining model P5/P9/P11 centers would be an invented beam and is deliberately not drawn.

ST1/ST2 beam-bounded structural regions have no explicit corresponding four-beam loops in the model. Their absence from this model is an information gap, not a statement about whether the built beams exist.

## Architectural context and scope

The overlay uses actual wall cross sections from the current 2D proposal for context. Walls/openings/furniture are excluded from numerical structural comparison because the new survey deliberately contains no matching architectural objects. Furniture and roof/canopy/lift additions do not establish survey discrepancies. GF external wet rooms and lift structures are cropped from the primary house comparison extent.

## Outputs and verification

- `index.html`: offline overlay, layer toggles, column displacement arrows, GF/first-floor context selector, and all comparison tables.
- `comparison-overlay.svg` / `.png`: common-scale structural comparison (survey orange; model blue; current GF walls pale gray).
- JSON and three CSV files contain all numeric differences.
- Read-only source hashes are checked before and after generation. Column coordinates are extracted from actual object geometry, checked against current proposal and across floors.
