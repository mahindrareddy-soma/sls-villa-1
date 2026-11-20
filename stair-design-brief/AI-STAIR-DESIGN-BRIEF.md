# AI design brief — U-shaped floating stair, ground to first floor

Design a U-shaped staircase with a floating-tread appearance for my villa, replacing only the ground-to-first-floor staircase. Produce a dimensioned, buildable concept for structural-engineer review, not an unsupported aesthetic render. Explore concealed steel stringers, a spine or other viable support arrangement; do not assume masonry walls can carry cantilevered treads. Prefer two straight flights with an intermediate landing if they fit. If winders are necessary, explain why and show the walking-line geometry.

## Coordinate system and reliability

All dimensions below are in millimetres, taken from my current illustrative 3D model. They must be checked against a measured survey and structural drawings before construction. Pillar sizes/positions were traced from architectural symbols and are approximate, not a structural schedule.

Use building-local coordinates: origin at the southeast external footprint corner, X increases west, Z increases north (main entrance), Y increases upward. This unusual X direction is intentional: +X west, -X east, +Z north, -Z south. Building footprint: X=0–7825, Z=0–11137. Ground FFL Y=600; first-floor FFL Y=3870, relative to model site datum.

## Dimensions and constraints

| Item | Current modeled value |
|---|---|
| Ground-to-first-floor finished level rise | 3270, owner-corrected (3150 + 120) |
| First-floor slab thickness | 200, illustrative; verify actual structure and finish build-up |
| First-floor slab underside | Y=3670, or 3070 above ground FFL, assuming the modeled 200 mm slab thickness |
| First-floor stair opening | X=3425–6675, Z=3745–6095: 3250 east–west × 2350 north–south |
| Wider ground stair zone before pillar deductions | Approximately X=3425–7675, Z=3745–5997: 4250 × 2252; east edge opens to circulation, not a bounding wall |
| Ground guest-bedroom north wall | Centre Z=3695, thickness 100, north face Z=3745 |
| Guest-bedroom doorway beside stair approach | X=3650–4550 in wall Z=3695, nominal width 900; preserve usable access and check door swing |
| New living-room south partition | Centre Z=6047, thickness 100, X=3525–7675; stair-side face Z=5997; height 2950 above ground FFL |
| West external wall | Centre X=7750, thickness 150; inside face X=7675 |
| First-floor wall beside north edge of stairs | Toilet rear wall centre Z=5997, thickness 100, X=4825–7675; south face Z=5947 |

Do not treat the 4250 × 2252 ground zone as a clear unobstructed rectangle: pillar projections, the guest doorway, approach circulation, and the first-floor wall/opening constrain it. Do not extend the stair opening, cut the slab, relocate a pillar, or move a partition without identifying that change for approval.

## Existing stair geometry — obsolete 3150 mm rise, reference only

The following describes the unmodified old model. It does not reach the owner-confirmed 3270 mm first-floor height and must not be reused as the new riser schedule.

- 18 modeled rises × 175 = 3150 total rise.
- Ground sequence: 6 straight lower rises, 3 turning winders, 9 return rises. This is not an existing two-flight/flat-landing solution that has already been validated.
- Lower straight flight: X=4265–5945, Z=3745–4745; modeled width 1000, tread module 280. Ascends westward (+X).
- Winder turning area: roughly X=5945–7625, Z=3745–5995; three fan-shaped steps. Turning pivot X=5945, Z=4870.
- Upper return flight: X=3285–5805, Z=4995–5995; modeled width 1000, tread module 280. Ascends eastward (-X).
- Ninth rise reaches +1575 above ground FFL; final rise reaches +3150. A redesigned landing elevation must follow the chosen riser schedule.
- Important unresolved geometry: the winders extend west of the slab opening's X=6675 edge, under the modeled first-floor slab. Verify vertical headroom along the entire walking line, including the turn. Do not reproduce this overlap unquestioningly.
- The return ends at X=3285, just east of the opening edge X=3425. Resolve the first-floor arrival/landing and slab connection explicitly.
- Confirm number of actual treads, risers, final floor arrival, nosing positions and landing depth independently; do not equate 18 risers with 18 free-standing treads.
- Preserve the first-to-second-floor stair and check its clearance/support relationship to the proposed new stair.

## Pillars to consider

Sizes are X-width × Z-depth. Coordinates are centres in the building-local system above.

| Pillar | X | Z | Modeled section | Relationship |
|---|---:|---:|---|---|
| P05 | 3425 | 3695 | 450 × 230 | East end of guest-bedroom north wall; beside lower stair approach |
| P06 | 7710 | 3585 | 230 × 450 | West end of guest-bedroom north wall, south of stair turning area |
| P07 | 7600 | 5997 | 450 × 230 | West/north corner of stair zone, at new living partition |
| P09 | 3475 | 7512 | 230 × 450 | North of stair arrival/circulation on living/drawing side |
| P04 | 115 | 3805 | 230 × 450 | Farther east, kitchen/dining exterior corner; context if proposing a transverse support |

Critical face limits: P05 X=3200–3650, Z=3580–3810; P06 X=7595–7825, Z=3360–3810; P07 X=7375–7825, Z=5882–6112. Keep their entire cross-sections intact. The current winder corner overlaps P07's modeled footprint: resolve that clash in the redesign. Do not treat the rendered staircase as evidence that this collision is acceptable.

All 12 main building pillars, for reference (ID: X, Z, section):
P01: 115, 225, 230×450; P02: 4690, 115, 450×230; P03: 7710, 225, 230×450;
P04: 115, 3805, 230×450; P05: 3425, 3695, 450×230; P06: 7710, 3585, 230×450;
P07: 7600, 5997, 450×230; P08: 115, 7622, 230×450; P09: 3475, 7512, 230×450;
P10: 520, 11022, 450×230; P11: 3585, 11022, 450×230; P12: 7600, 11022, 450×230.

## Existing buried beam — owner-provided information

The owner confirms existing reinforced-concrete plinth beams following the wall outlines around the toilets in beam-reference.png. The two west-side pillars are P06 and P07. Beam width is 225 mm and depth is 2 ft = 609.6 mm. These are owner-reported dimensions; reinforcement/as-built drawings are unavailable. The upper concrete stairs have their own support and do not depend on the ground staircase, as confirmed by the owner.

The full beam network follows the old toilet outline, not necessarily one straight beam only. P06/P07 are identified, but the cross-beam lengths, intersections and precise beam centreline must be surveyed. P06 and P07 have different model X centres; do not invent a straight beam alignment from those approximate pillar coordinates.

Project location confirmed by owner: Mokila, Hyderabad, Telangana, India. Owner confirms the beam top is 0.5 ft (152.4 mm) below the indoor ground-floor finished floor. With the 609.6 mm beam depth, the beam bottom is 762.0 mm below that finished floor. Use ground-floor FFL = 0 for structural stair coordination: beam top = -152.4 mm, beam bottom = -762.0 mm, first-floor FFL = +3270 mm. In the existing model site datum (ground FFL Y=600 mm), these correspond to beam top Y=447.6 mm, bottom Y=-162.0 mm and corrected first-floor FFL Y=3870 mm. Beam levels and section are owner-confirmed; reinforcement and capacity remain unverified. Still establish reinforcement, concrete properties, condition and foundation connections. Show the beam as a potential support whose capacity has not been established. Never infer anchor capacity from its 225 × 609.6 mm section alone.

A structural engineer must verify whether this beam can receive the proposed stair reactions, including bending, shear, torsion, anchorage, deflection and foundation effects. If feasible, illustrate a conceptual load path from stair supports to the beam; do not specify final member sizes, anchors or connections from the image alone. Also provide a concept that does not depend on this beam until verified.

The screenshot shows toilets from an earlier plan. The current ground-floor model removed the guest toilet/powder room; do not reinstate those walls or use their old room dimensions as the current stair opening dimensions.

## Vastu and design preferences

Review traditional Vastu guidance before changing stair position or ascent/turn direction, and explain which interpretation you apply. Show ascent arrows and identify clockwise/anticlockwise turning explicitly. Flag any new conflict or uncertain compliance for owner approval before applying it. Traditional Vastu preferences are not scientifically established structural or health effects; do not claim universal certification.

Preserve previously approved room-layout exceptions. Retain the living south wall, north-wall TV, no north window, west garden door/window, and L sofa with a 1150 clear south passage behind north-facing seats and its east-facing return against the west wall. Do not consume this passage or block the guest-bedroom door. Moving the new staircase into another room is not pre-approved.

## Deliverables

1. Dimensioned ground and first-floor plans with opening limits, pillars, wall faces, door swings, circulation and ascent arrows.
2. At least one longitudinal section through each flight plus the turn, showing FFLs, slab soffit, riser/tread schedule, landing and headroom at the controlling points.
3. Floating-stair support concept with load-path diagram: with the existing buried beam if verified, and an alternative independent of it.
4. Perspective render consistent with those drawings, including guards and handrails; do not hide supports merely to make treads look floating.
5. Clearance/collision report for P05–P07, guest door, upper slab/first-floor wall, upper stair, arrival landing and living partition.
6. List any proposed alterations to opening/slab/walls separately for approval, plus all measurements and structural information still needed.
7. Identify project location and applicable local stair/guard/headroom requirements before claiming compliance. Have the responsible architect/structural engineer validate the final geometry and structure.

## Preliminary geometry to investigate with the confirmed rise

A two-flight concept can use 20 equal risers of 163.5 mm, split 10 + 10, with the intermediate landing at +1635 mm above ground FFL. Each flight would have nine separate tread goings plus its arrival surface. At 250 mm going, each run is 2250 mm; a 1000 mm landing gives exactly 3250 mm in plan. This is a tight nominal fit to the model opening, with no allowance for end connections, tolerances or finish projections. It is not a verified fabrication layout.

Investigate 1000 mm clear flight widths and a 100 mm central separation (2100 mm total), with side-mounted guards only if their structure fits outside the required clear walking width. Verify clear width after rails and supports are added. The actual opening, first-floor toilet wall, landing/arrival and headroom may require a different schedule. Do not silently enlarge the opening.

Preserve lower-flight ascent westward, turning through north and returning eastward (clockwise in plan with north up). No new turn-direction exception is proposed. A supported steel frame/stringer system can create the floating appearance; the return landing support cannot be assumed to sit directly above the west plinth beam because the proposed turning landing lies farther east. Any transfer member or post arrangement needs an explicit load path and verified foundations/supports.

Owner confirmation does not authorize a fabrication release without member and connection calculations. Deliver a concept for fabricator pricing/coordination and structural-engineer review first. Final sections, welds, plates, anchors, tread design, vibration, loading and existing-concrete checks remain to be engineered.

Reference for preliminary dimensional comparison only (not evidence of the project's jurisdiction): BIS-hosted Punjab building regulations, https://www.bis.gov.in/wp-content/uploads/2024/02/20240115-Punjab-Final-Standardized-Development-and-Building-Regulations.pdf . Confirm locally applicable requirements. Anchor reinforcement/edge verification: https://www.hilti.com.au/engineering/articles/post-installed-anchor-connections-with-supplementary-reinforcement .

## Owner clarification — stacked upper stair (13 September 2026)

The owner confirms the upper staircase is positioned directly above the ground staircase, with its higher landing/slab overhead. Do not interpret the illustrative model's rectangular opening boundary as proof that a horizontal first-floor slab covers the proposed turning area. Earlier concept claims of a 270/700 mm slab overlap and derived low headroom are conditional on that now-disputed model assumption, not verified site conflicts. Check actual upper-stair and upper-landing undersides along the proposed walking route instead. This clarification does not mean the upper stair has been measured or remodeled.

The owner also confirms a beam between P06 and P07. Its actual width, depth, underside elevation and inward projection are not supplied; do not confuse it with the previously described buried plinth beam or assume it is harmless. Establish whether the proposed landing/walking route passes beneath it or remains beside its inner face. The model has no identifiable P06–P07 overhead beam geometry sufficient for this check. Preserve the 18-riser, one-tread-between-two-platforms concept as the latest selected arrangement; a later discussion of extra treads is not a finalized 22-riser selection.

### P06–P07 beam dimensions — subsequent owner information

Owner states the beam is at first-floor level, its width is the same as P07, and its downward depth is approximately 1 ft (304.8 mm). For preliminary coordination interpret width as P07's 450 mm east–west dimension; edge alignment and actual beam path remain to be measured, particularly because P06/P07 model centres differ. If the beam top aligns with first-floor FFL +3270, its underside is approximately +2965.2 above ground FFL. The phrase “at first-floor level” does not establish finish/slab offsets precisely. Keep landing and rails east of the actual beam inner face with construction allowance; do not infer that touching the modeled pillar face guarantees beam clearance. If the proposed L2 at +1635 extends beneath this beam, local clearance would be only about 1330.2 mm. Staying beside it avoids that particular overhead overlap, but actual upper-stair clearance remains unverified. Latest selected riser count remains 18.

### Owner-confirmed upper-stair clearance — latest clarification

Owner explicitly authorizes taking the upper staircase as clear and reports its landing approximately 10 ft (3048 mm) above the lower staircase landing. Accept this as owner-confirmed clearance for concept development; do not continue to block the layout on the illustrative flat-slab overlap or require the same upper-stair confirmation again. The 3048 mm is a reported landing-to-landing separation, not a measured clear soffit dimension unless subsequently specified. Retain the separate P06–P07 beam constraint: proposed stair/landing stays east of its actual inner face with construction clearance. This confirmation does not authorize cutting the beam, moving pillars/walls, or silently changing the selected 18 risers. Final construction dimensions remain subject to site verification.

### Latest requested option — 3 ft landing and one extra tread per flight

Owner asks for exactly 3 ft landing width and investigation of one additional step on each flight. Concept in `20-riser-3ft-landing-concept/` interprets this as 914.4 mm east–west landing dimension, retaining 1000 mm north–south landing depth / main-flight width. Seven lower and nine upper 280 mm treads, one connecting tread, two landings and floor arrival give 20 rises at 163.5 mm. The start remains X=4265. Turn spans X=6225–7139.4, leaving 235.6 mm to assumed P07/beam inner face X=7375. Length fits; north–south 28/78 mm envelope conflicts remain. Do not represent this as a completely fitted or fabricated stair, or silently reduce both main flight widths. Owner-confirmed overhead clearance continues to apply. Model unchanged.

### Beam outer-face correction / doorway-clear proposal

Owner clarifies the dashed orange line in the 20-riser drawing is the beam OUTER face and requests a first tread that does not obstruct the guest door. Supersede the earlier inner-face interpretation: current proposal treats X=7375 as west outer face, beam width450 extending east to inner faceX=6925. New drawing in `beam-face-door-correction/` moves first tread toX=4575,25 mm west of the modeled doorway endX=4550. Five lower280 goings and914.4 E–W landing give turnX=5975–6889.4,35.6 mm east of beam. Nine upper280 goings arriveX=3455. This is an explicitly revised18-riser proposal (181.6667 mm), not an approved fabrication change;20-riser previous geometry no longer fits this corrected boundary. Retain owner-confirmed upper-stair clearance. N–S28/78 mm conflicts and actual structural/post connections remain unresolved; no villa-model change applied.

### LATEST / supersedes intervening outer-face and 18-riser proposal

Owner stopped and rejected the `beam-face-door-correction` reinterpretation, confirmed the preceding20-riser image was right, and then explicitly requested: move the landings to touch its dashed orange line and move one lower tread to the upper run. Current concept is `20-riser-aligned-landing/`:20 rises at163.5 mm,6 lower280 mm treads, L1 rise7, one connector rise8, L2 rise9,10 upper280 mm treads, floor arrival rise20. Landings remain914.4 E–W x1000 N–S, spanX=6460.6–7375 and nominally meet the requested lineX=7375. First tread nowX=4780.6,230.6 mm west of guest-door endX=4550; this supersedes the original fixed-start requirement as explicitly requested by owner. Upper arrivalX=3660.6. Keep the beam-line interpretation as owner-selected alignment, not the rejectedX=6925 inner-face assumption. Exact structural connection, door fittings/swing, base alignment and north–south28/78 mm clashes remain to resolve. Upper-stair clearance remains accepted. Villa model unchanged.

### Q01 quotation issue

Owner requested finalization of the selected scheme for a high-level fabrication quote, including member sizes, with exact dimensions to be measured on site. Issued8-sheet A3 PDF `output/pdf/Villa-Stair-RFQ-Q01.pdf`. This finalizes the20-riser6-lower/10-upper scheme as the quotation basis, not as fabrication-approved geometry/structure. Q01 includes explicit provisional steel sections for common pricing, connection/anchor allowances, floating first-tread tapered support, and engineering/site exclusions. Steel sizes are not structurally validated. Existing28/78 mm north-south fit discrepancy remains disclosed; owner-confirmed upper clearance is retained. Site measurement alone does not establish structural capacity. No messages sent to fabricators; villa model unchanged.
