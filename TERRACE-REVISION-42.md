# Terrace revision 42 — middle and southwest canopy

Implemented the owner's latest correction. The final instruction to retain coverage till P09 is interpreted as stopping the northwestern canopy at the P09 line, removing the extension beyond it to P11/P12.

- Covered supports: P02/P03/P04/P05/P06/P07/P08/P09.
- Open supports: southeast P01 and northern P10/P11/P12.
- Added southern west bay over P02/P03/P05/P06. Southeast bay remains open.
- Northern eave at local z=7.980 m includes a modest overhang beyond the P08/P09 support row; no roof extends to P11/P12.
- Southward roof pitch remains 16%. Roof datum raised 573.6 mm to maintain clearance over the screens at the new south edge. Lowest southern roof datum is 3.30 m above terrace FFL.
- Twelve solar modules, in three rows of four at 1500 mm row pitch, are entirely above the middle canopy around P05/P06/P07/P08/P09. Panels retain south-facing 17° tilt. No panels above the added southern bay.
- Covered southern/western perimeter receives 3 ft solid + 6 ft terracotta screens. Reopened northern/western perimeter receives 600 mm parapet + 3 ft stainless-steel grill.
- Lift, stair void, aligned west stair window, internal stair guards, Kota terrace finish and lower floors retained.

Traditional Vastu review: coverage returns toward the south/west, with the far north and northeast open. Prior approved southward slope and east-side treatment retained; no new directional exception identified. Traditional guidance is not scientifically established effects or universal certification.

Validation: check_revision42.py passed exact support coverage, open pillar exclusions, non-overlapping roof patches, southward fall, solar bounds/roof clearance, screen clearance, grill relocation, and unchanged lower floors/terrace slabs/lift/stairs. Model-derived roof-on/roof-off preview inspected.

Conceptual framing, the west roof extension beyond P07, screen supports, solar shading/maintenance access and drainage require detailed engineering.
