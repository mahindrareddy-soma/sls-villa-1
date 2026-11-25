# Villa structural survey validation — 25 November 2026

PROVISIONAL — constraints inconsistent; not a resolved as-built plan

The data do not admit a single exact solution under the stated straight face-aligned beam constraints. No raw measurement was averaged or altered. The drawing is one explicitly prioritized provisional schematic, now including the owner-authorized angled B6. Existing villa files are not inputs and remain unchanged.

## Independent perimeter closure

South chain: 7785.1 mm. North chain including the 340 mm NE offset: 7858.4 mm. Difference: 73.300 mm (2.8858268 in).
East chain: 10515.6 mm. West chain: 10922 mm. Difference: 406.400 mm (16 in).

These are independent axis projections, not proof that any side is square. The site needs bearings/diagonals or explicit correction of conflicting face measurements. The P10–P11–P12 north chain is not silently stretched to meet the south-derived west face.

## Nonzero residuals

Signed difference = provisional actual minus required, in the coordinate/reference stated.

| Constraint | Actual mm | Required mm | Difference mm | Difference in |
|---|---:|---:|---:|---:|
| P11–P12 clear west | 3558.9 | 3632.2 | -73.3 | -2.8858268 |
| P5–P6 clear west | 4102.1 | 3962.4 | +139.7 | +5.5000000 |
| North-derived width minus south-derived width | 7858.4 | 7785.1 | +73.3 | +2.8858268 |
| West-derived height minus east-derived height | 10922 | 10515.6 | +406.4 | +16.0000000 |
| B5 north face aligned to P6 north face | 3670.3 | 3810 | -139.7 | -5.5000000 |
| P9 maximum east projection outside B6 | 52.6278 | 0 | +52.6278 | +2.0719617 |
| P9 center on B6 center (nominal width difference allowance) | 3403.6 | 3454.28 | -50.6758 | -1.9951086 |
| P9 center on B7 center | 7531.1 | 7283.45 | +247.65 | +9.7500000 |
| B4 north face aligned to P12 north face | 10515.6 | 10922 | -406.4 | -16.0000000 |

## Owner-authorized B6 angle revision

B6 is straight, angled 2.100197° west of north. Acute/obtuse junction angles with horizontal B4/B5: 87.899803° / 92.100197°. Width remains 241.3 mm perpendicular to the beam axis.

The west beam face is anchored to the P5 west face at P5 mid-depth; the east beam face is anchored to the P11 east face at P11 mid-depth. A sloping face cannot coincide along the entire vertical face of an unchanged rectangular column. This explicit point-anchor convention replaces the previous parallel-face assumption.

P9 remains partially outside this straight beam: maximum east projection 52.628 mm (2.071962 in). Angling alone cannot satisfy all three given column constraints. Fully covering P9 requires a separately authorized bend, width change, or coordinate correction; none is applied.

B8 retains its 241.3 mm width and unchanged west end; only its B6 end is cut to the new angled receiving face. All columns, other beams, raw measurements and sunken clear sizes remain unchanged.

## Plan connectivity

21/22 required column/beam pairs have positive plan overlap; 19/19 prescribed beam junctions overlap. Plan contact alone does not satisfy face alignment or establish support.

- **Missing:** P12 / B4.
- Angled B6 now overlaps P11. B4 lies 177.8 mm south of P12 south face: no plan overlap. B3/B4 still overlap at a column-free location below P12; this is a conflict, not the intended supported corner.
- B9 touches P5 at its east face with zero area overlap; B9 is separate from B6. All beams retain 241.3 mm width. No additional structural member is introduced.
- Unexpected column/beam positive overlaps: 0 (see geometry JSON).

## Provisional sunken clear sizes

| Boundary | E–W | N–S |
|---|---|---|
| ST1 | 2489.200 mm / 8′ 2″ | 1485.900 mm / 4′ 10.5″ |
| ST2 | 2552.700 mm / 8′ 4.5″ | 1035.050 mm / 3′ 4.75″ |

ST1 uses B10 south face as its north clear face. ST2 uses B11 west face as its east clear face. These sizes depend on the provisional conflicting global geometry; only ST1 N–S and ST2 E–W are directly fixed by the supplied offsets.

## Diagonal relationships

| Pair | Center ΔX mm | Center ΔY mm | Center distance mm | Nearest rectangle distance mm |
|---|---:|---:|---:|---:|
| P2–P5 | -1460.500 | 3429.000 | 3727.077 | 3353.497 |
| P7–P9 | -4191.000 | 1524.000 | 4459.491 | 4061.717 |

No diagonal was supplied by the survey. These are calculated only after provisional coordinate placement; no common grid was forced.

## Assumptions and unresolved constraints

1. All clear distances are interpreted as axis-projected facing-edge gaps, not slanted tape lengths between particular corners. Confirm exact surveyed corner pairs, especially inset P10.
2. Column rectangles remain axis-aligned with exact recorded sizes. Beams follow named face datums except B6, which the owner explicitly authorized angling on 25 November 2026. Its calculated angle is provisional rather than a measured survey bearing.
3. For this one provisional placement, the south chain sets west-face reference X; east and west northward chains are independently retained. P10/P11 set the B4 datum. The failed north chain is reported, not applied as an unrecorded size change.
4. P5 uses P4–P5 X and B5/P4 south Y. P9 uses P8–P9 X and P5–P9 Y. B6 is angled between its P5/P11 face anchors; P9 coverage and B7 alignment remain unresolved.
5. B8 is centered over P7; 241.3 versus 228.6 mm leaves 6.35 mm on each side. B6 preserves 241.3 mm width perpendicular to its axis. P5 west and P11 east anchor points are at column mid-depth, not full coincident faces; P9 still projects outside the straight beam.
6. B4 is drawn straight across to B3 at the P10/P11 north datum; it misses P12. This is an unresolved schematic run, not evidence of a rectangular house or a supported western corner.
7. Beam-to-beam ends extend through the receiving beam width to show full plan junctions. Overlap is a 2D connectivity check, not joint detailing.
8. Sunken beams are recorded only at ground-floor roof / first-floor floor structure. No repetition at other levels or sunken slab depth is assumed.
9. Actual NE reference is (0, east-chain north datum); P10 is inset 340 mm and is supported by B4 only. No corner column is inserted.

## Provisional column coordinate schedule

Coordinates are east/south faces in mm; polygon points use the stated +X west / +Y north system. Sizes are unchanged raw survey sizes.

| Column | East X mm | South Y mm | E–W size | N–S size |
|---|---:|---:|---|---|
| P1 | 0.000 | 0.000 | 0′ 9″ | 1′ 3″ |
| P2 | 4470.400 | 0.000 | 1′ 3″ | 0′ 9.5″ |
| P3 | 7543.800 | 0.000 | 0′ 9.5″ | 1′ 3″ |
| P4 | 0.000 | 3429.000 | 0′ 9″ | 1′ 3″ |
| P5 | 2971.800 | 3429.000 | 1′ 6″ | 0′ 9.5″ |
| P6 | 7531.100 | 3429.000 | 0′ 10″ | 1′ 3″ |
| P7 | 7404.100 | 5892.800 | 1′ 3″ | 0′ 9″ |
| P8 | 0.000 | 7162.800 | 0′ 9.5″ | 1′ 3″ |
| P9 | 3289.300 | 7302.500 | 0′ 9″ | 1′ 6″ |
| P10 | 340.000 | 10287.000 | 1′ 3″ | 0′ 9″ |
| P11 | 3438.800 | 10287.000 | 1′ 3.5″ | 0′ 9″ |
| P12 | 7391.400 | 10693.400 | 1′ 3.5″ | 0′ 9″ |

## Measurements needed to resolve the plan

- Recheck each clear face gap and column N–S size in both perimeter height chains (16 in total disagreement).
- Confirm the north chain, 340 mm inset reference and west external alignment (73.3 mm width disagreement).
- Recheck P5–P6 clear and B5 north/south face references (139.7 mm differences).
- Confirm B6 face-anchor convention and P9 coverage and P9 clearance from P8; the half-inch nominal width difference cannot resolve the measured offsets.
- Confirm B7 centering at P9 and P5–P9 north clear (247.65 mm center residual).
- Supply surveyed corner-to-corner diagonals or bearings and exact endpoint descriptions to distinguish a skewed footprint from transcription/measurement conflicts.

## Reproducibility and checks

- Raw survey JSON and original brief are separate from calculated geometry; generator verifies the brief hash and does not write raw survey data.
- Survey JSON SHA-256: `3273058b9569f7521f406e23a6d751072fff5d28d3306afccb9b1fb99847ca72`.
- 12 exact-size rectangular columns; 11 continuous constant-width beam polygons. All 30 numerical checks and full connectivity details are in structural-geometry.json.
- Run `python3 scripts/build_structural_survey.py` from the repository. PNG rendering requires rsvg-convert. Viewer is self-contained and opens offline; toggles do not change geometry.
- First-floor floor structure / ground-floor roof survey only; other levels unconfirmed. Total beam depth 457.2 mm includes slab thickness once.
- This mapping is for visualization and verification, not a certified structural engineering design.
