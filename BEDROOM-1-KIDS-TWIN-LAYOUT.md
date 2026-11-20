# Bedroom 1 — two-child furniture redesign

Historical layout: superseded by BEDROOM-1-NW-CORNER-BEDS-EAST-STUDY.md after the owner moved/reoriented beds and relocated the study.

20 October 2026. Owner requested a child-friendly redesign within current constraints, allowing bed splitting, and confirmed two children. Ages were not supplied: this is a school-age furniture arrangement, not an infant sleeping specification.

Two separate 900 × 1900 mm mattresses are arranged in an L. Each platform is 900 × 2000 mm, with a further 50 mm head panel. Mattress tops are 400 mm above first-floor FFL; headboards are 650 mm high. Bed A retains the approved west head, south of the retained west window. Bed B sits against the east wall with its head south. No bunk, ladder, overhead bed storage or projecting under-bed drawers are introduced.

The south cupboard front remains Z 8.0192, depth 457.2 mm and height 2400 mm. Bed A has a 750 mm cupboard aisle. Central space between Bed A's foot and Bed B's side is 1053.4 mm. Bed B's head is 736.2 mm north of the cupboard-front line, with a staggered approach around the cupboard's east corner. The original 1185 mm bedroom entry remains. A 750 mm diameter circulation-disc test reaches both beds and the desk approach from the vestibule on a 20 mm plan grid. This is a static geometry test, not an accessibility certification or occupied-child simulation.

The former NE L desk is replaced with a two-seat 1911 × 450 mm desk, nominally 750 mm high, along the solid portion of the north wall. It is 20 mm west of the north-window granite rebate and 50 mm east of P12. A compact 706.2 mm gap separates desk front and Bed A; 700 mm is reserved for compact chair use. Access is from the central aisle; this gap is not a through-route behind occupied chairs. Select adjustable chairs, footrests and desk settings for the children's heights.

## Actual wall fit correction

The prior furniture metadata used nominal west X 7.675 / north Z 10.987. Current aligned exterior walls have inner faces west X 7.5484 and north Z 10.8354. The redesign uses these physical model faces. No wall or opening moves. Bed A's head panel stops 20 mm before the west wall. The main south cupboard is fitted from X 4.775 to 7.5284: **2753.4 mm wide**, shortened 146.6 mm from its former 2900 mm envelope, which overlapped the aligned west wall. Depth, height, front plane, sliding fronts and recessed pulls remain. This is a furniture-fit correction, not a masonry change. Plan furniture setting-out should be checked against site finish thicknesses before manufacture.

## Existing fan

Owner reports 5 ft from both finished west and south wall faces. Assuming that datum applies to the aligned walls, fan point is local X 6.0244 / Z 9.086. It lies within Bed A's plan, 454 mm east and 133.2 mm south of its platform centre. No fan geometry, diameter, drop or blade-sweep envelope has been invented. The point remains fixed. Bed B cooling is not established; check actual airflow and consider supplementary air movement only if required. Earlier offsets based on the nominal west face are superseded by this actual-wall interpretation.

## Child details that must be resolved

Bed B's foot is only 30 mm from the north wall below the retained north window. This is a significant constraint, not a claim of safe separation. Suitable window guards/stops, escape arrangements and cordless coverings must be resolved before child use. Existing 900 mm sills and flyscreens alone do not establish protection. CPSC guidance recommends keeping furniture away from windows; this constrained layout cannot achieve that at Bed B. If effective window protection cannot be provided, Bed B must be relocated and the storage/desk brief revisited.

Specify anti-tip fixing to suitable substrate for tall storage, rounded furniture edges, soft-close/anti-jump sliding tracks, recessed pulls and age-appropriate bed construction. These are design notes, not modeled hardware or tested products. Ages, actual child heights, window opening/guard details, fan size/drop and furniture fixing details remain unknown.

Sources: [CPSC window-fall guidance](https://www.cpsc.gov/s3fs-public/windows.pdf), [CPSC childproofing guidance](https://www.cpsc.gov/safety-education/safety-guides/kids-and-babies/Childproofing-Your-Home?language=en).

## Retained / verification

All construction, windows/frames/granite/shades, entrance and bathroom doors, vestibule cupboards, RCC, stairs, lift, other rooms and floors are exactly retained: 7051 out-of-scope objects match the backup byte-for-byte as parsed object records. The south cupboard's nine graphics are fitted in width; 28 former bed/study graphics are replaced by 27. Total is 7087 model objects. Local Chrome rendering passed with one canvas and zero page errors; viewer embeds the current model and the ZIP integrity/artifact checks passed. Existing head-west approval is retained; head-south second bed and north-facing study introduce no new traditional directional exception identified. Traditional beliefs are not scientific certification.

Rebuild hook: `scripts/bedroom1_kids_twin_layout.py`, called after earlier Bedroom 1 hooks in `build_model.py`. Validation: `scripts/check_bedroom1_kids_twin_layout.py`; report `output/bedroom1-kids-twin-layout-validation.json`. Plan: `output/bedroom1-kids-twin-layout-plan.png`. Backup: `revisions/before-bedroom1-kids-twin-layout`. Canonical JSON/GLB/viewer/ZIP refreshed; Bedroom 1 viewer caption updated; masonry and opening drawings require no geometry change.
