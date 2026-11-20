# P06 anchor-face correction

Owner authorized correcting the P06 anchoring after the earlier60 mm support-line move left anchors outside the retained column. The model now places the plate on P06's north concrete face, centred at localX7.710 with230 mm visual width matching the column'sX7.595–7.825 bounds. Visual plate height240 mm/thickness12 mm retained. Four illustrative M16 anchors retain145x160 mm pitch; both rows are fully inside the column width, with42.5 mm side distance to their centres. This geometric margin is not a verified or specified anchor edge distance.

The main landing beam/CP axis remainsX7.650. A short local return changes the beam end approximately7.55 mm west over190 mm plan length so its complete end cross-section fits the plate and retained column face. The return and straight beam share a matched mitre plane; beam begins at the exposed plate faceZ3.822. P07's existing plate and hardware already fit within its wider column; the beam's P07 end now stops at the exposed plate faceZ5.870. Existing125x125x6 SHS visual envelope retained; this new joint/offset has not been structurally designed.

Every riser, going, tread frame, landing variant, tread support, sloping stringer, C1/CP position and cast column remains unchanged. The owner instruction to retain risers and stair length refers to the walking geometry: it is verified unchanged. Only P06 connection graphics and landing-beam end geometry change. Model6925 objects, isolated stair676 objects; four extra mesh walls represent the short return, not four new beams.

Anchor embedment/type, concrete strength/rebar, actual dimensions, edge distances, group reactions, eccentric plate bending, return/weld capacity and bearing require engineer design. The230x240x12 plate and displayed bolt pattern are coordination envelopes, not fabrication approval. No support capacity is inferred from visual fit. Source registration/25 mm plinth closure remains unresolved.

Main and isolated JSON/GLB/viewers, plans/diagrams, schedules and ZIP packages refreshed. Normal rebuild retains correction via scripts/stair_p06_anchor_face.py. Model checks: plate fits face, full anchor shank widths within concrete, complete beam end within plate, shared mitre closes, all walking geometry/support posts/RCC/lift unchanged. Validation:output/plinth-wall-alignment/P06-anchor-validation.json. Backup:revisions/before-P06-anchor-face-correction.

Traditional Vastu: retained stair footprint, westward ascent and clockwise turn; existing approvals preserved, no new directional exception identified. This is not engineering certification.


# Stair posts aligned to Villa 01 plinth reference

Owner authorized moving C1 and CP, explicitly retaining riser and stair length. C1 moves494.608 mm east from local X5.581608 to5.087 m, with Z4.245 retained. CP moves60 mm east fromX7.710 to7.650 m, withZ4.846 retained. These axes use the previously documented SD-4 corner registration and PB1 width200 mm.

C1 head is lowered282.421 mm to follow the underside of the unchanged lower stringer at its new position. Longest modeled C1 post edge is now183.868 mm; base elevation and sloped head angle retained. This is a short bearing-post graphic, not a released fabrication dimension. CP height remains unchanged. Base plates/anchor graphics follow both posts.

The P06–P07 landing iron beam and raised upper-branch link move60 mm east with CP; P06/P07 beam-end plate/anchor graphics follow them. Only the horizontal landing-branch ends are shortened60 mm to meet the relocated support beam. The beam's north/south length, stringers and walking geometry are unchanged. Existing concrete columns remain fixed. Revised plate locations require concrete edge-distance and connection design.

**All walking geometry retained:**18 risers of181.666667 mm, total rise3270 mm, six lower goings318.156 mm, ten upper goings302 mm,1000 mm tread width, and landing914.4 x2072 mm. Every tread frame, tread-support pipe, landing variant and their standoffs retains its original geometry. Stair start/end, overall footprint and stringer endpoints are unchanged. C2/C3/CU remain removed.

B1/B2/B4 reference beam axes updated to3.644/5.216/6.510 m; B3 short support reference atX5.087 spansZ3.744–5.116; B5 reference atX7.650. Width200 mm and300 mm depth are SD-4 labels; vertical top+447.6 mm remains the prior provisional display datum, not an elevation extracted from the source. Source dimension closure/registration issues remain recorded. The C1 provisional250 mm plate overhangs the200 mm beam by25 mm on either side; anchorage, bearing, foundations, capacities and welds require engineer design. No cast RCC is moved or redesigned.

Main villa and isolated stair JSON/GLB/viewers/plans/member schedules refreshed. Model-only verification checks unchanged walking geometry, stringers, RC columns, lift and object count, plus C1 head contact and CP/landing-beam alignment. Build_model.py retains this revision through scripts/stair_posts_villa01_plinth.py. Backup:revisions/before-stair-posts-Villa01-plinth.

Traditional Vastu: same stair zone, westward first ascent and clockwise turn retained; no new directional exception identified. Existing approvals retained. Traditional guidance is not engineering evidence.


# CU post and living partition removal — revision 86

Removed the Q01 CU upper-flight steel post, its base plate and four sets of anchors/nuts/washers. Removed the ground-floor Living south stair partition. C1 and CP, remaining stair geometry and all other villa objects retain their previous geometry.

The model now has two stair steel posts and five illustrative anchor groups (20 bolts). Main villa and isolated stair exports reflect the removal.

Traditional Vastu review: west stair location, westward/clockwise ascent and room uses remain unchanged. No new directional exception identified under the existing reviewed guidance; this is traditional guidance, not scientifically established effects or universal certification.

Removing CU changes the upper-stringer support arrangement. Revised span/load path, bearing, connections and guarding require structural design before construction.


# Alternate landing lower stubs — revision84

Both orange lower support stubs now use100 ×150 ×4 mm RHS instead of125 ×125 ×6 mm SHS.100mm is east–west;150mm north–south. Original height199.471mm, axes,endlevels,landingtop andallothermembers retained. Upper30mm standoffs andCP remain125SHS. Original landing option unchanged.

The150mm stub face extends12.5mm beyond the125mm lower branch each side alongZ; bearing,local walls andwelds remain conceptual pending structural detailing. No new traditional Vastu direction/locationexception; change is local steel section only.

All dimension/material/weight andquote schedules refreshed; quote still excludesCU/originallanding. Orangehighlight andalternatevisibility retained.


# Standard metric hollow sections — revision 82

Main beam, stringers, landing branches, C1/CP/CU and support stubs now use **125 ×125 ×6 mm SHS**. All sixteen tread-support pipes now use **100 ×150 ×4 mm RHS**, 150 mm side along the flight. Step and alternate landing frames retain **20 ×40 ×3 mm RHS**. Retained original landing option is **50 ×100 ×3 mm RHS**.

All steel walls are regenerated at actual dimensions, including shared mitre planes, angled support bottoms, post heads and branch support contacts. Landing top, 18 risers, all step footprints, door/start gap, upper arrival, P06/P07 pillar positions and landing fit unchanged. Upper pipe centre height now110.397mm; alternate upper standoffs30mm.

All material/cut/dimension/weight schedules and quote image refreshed. Quote and high-level totals still exclude CU and original landing option; their model toggles remain. Common 250 ×250 ×16 mm plates with four22mmholes are retained in quote only; diagram plates remain provisional12mm with18mmholes, pending connection design. No new traditional Vastu direction/location exception identified. Standard sections require revised capacity/connection verification.


# Switchable landing frames — revision 76

Original 2 × 4 inch × 3 mm RHS landing frame remains unchanged and selected by default. Added alternative uses **20 mm vertical × 40 mm horizontal × 3 mm wall RHS**, matching step-frame section, with six internal level rails. Both frames use the same **914.4 × 2072 mm** outer footprint and top +1271.6667 mm above GF. Metric rails have 834.4 mm clear length and 250.286 mm evenly spaced clear gaps.

Use the Landing frame selector to display either Original or 20 × 40 × 3 mm; the existing show/hide checkbox hides the selected frame. The variants are mutually exclusive in the diagram. Step frames and CU retain independent toggles. Pillars, posts, stringers, anchors, goings and risers unchanged.

Because the alternative is 30.8 mm shallower, indicative upper-branch bearing standoffs and longer lower-branch support stubs keep its frame top at the same level. These belong only to the alternative layer. This is a comparison of proposed geometry, not a statement of equal load capacity. Frame spans, connections, standoffs, walking finish and guards require structural detailing. The raw GLB contains both variants with distinct names; selection visibility is provided in the HTML viewer.

Existing stair location/direction retained; no new traditional Vastu exception identified.


# Three-foot landing and redistributed steps — revision 75

Landing outer frame is **914.4 × 2072 mm**, exactly 3 ft wide. Its west/south corner still meets P06's northeast corner, and its north edge stops at P07's south face. East edge moves from x=6.4606 to 6.6806 m.

The released 220 mm is distributed evenly along each flight: six lower step goings become **318.156 mm** (36.667 mm extra each); ten upper step goings become **302 mm** (22 mm extra each). Both flights retain 1000 mm step width, two internal width rails per frame and 20 × 40 × 3 mm RHS. Landing retains 2 × 4 inch × 3 mm RHS and six level rails, now 711.2 mm clear length.

First step start, door gap, upper arrival, pillars and plinth plan locations remain fixed. Eighteen 181.6667 mm risers and landing top +1271.6667 mm above GF retained. Steel stringers, tread cut supports and post heads are regenerated for the shallower slopes; sections and anchor patterns retained. Independent diagram toggles remain.

Existing stair location and ascent direction retained; no new traditional Vastu exception identified. Nominal corner contact is not a construction tolerance. Frame connections, altered cuts, anchors, bearing, guarding and capacity require engineering detail.


# Landing fit to P06 and P07 — revision 74

Owner clarified landing stops at P07's stair-facing south face. It does not pass into/alongside that concrete column.

Landing southwest corner now exactly matches P06's northeast corner: local x=7.595 m (P06 east face), z=3.810 m (P06 north face). Landing north edge is z=5.882 m, exactly P07's south face. East edge x=6.4606 m retained. Overall footprint **1134.4 × 2072 mm**: wider by220mm, south edge65mmnorth, north edge2mmsouth.

Same 2 ×4 inch RHS with3mmwalls, 50.8mmvertical, six internal level cross rails. Internal clear length931.2mm, evenly spaced clear gaps179.886mm. West lower-branch short support follows the widened edge. Frame top stays+1271.666667mm aboveGF.

Lower and upper steps, riser levels, stringers, steel posts, RC pillars and anchors unchanged. Lower step width stays1000mm; overlap with the north-shifted landing at the entrance is935mm. Guard/transition and corner contact need detailing; the model's zero nominal face clearance is not a construction tolerance. No concrete cut or penetration.

Independent landing/tread/CU toggles retained. No new traditional Vastu direction/location exception identified. Frame connections, bearing, guarding, fit and capacity remain provisional pending engineering.


# Two middle step rails and one large framed landing — revision 73

Each of the sixteen 20 × 40 × 3 mm RHS step frames now has two matching middle rails across the 1000 mm width. Rails are evenly positioned so the three clear gaps along the going are equal.

One large landing frame added at the existing 914.4 × 2139 mm footprint. Owner section: 2 × 4 inch RHS, 3 mm walls; represented 50.8 mm vertically and 101.6 mm horizontally. Six internal cross rails of the same section are evenly spaced, with 711.2 mm clear lengths between side rails and approximately 189.46 mm clear gaps north–south. All rails are level, forming one landing, not extra steps. Frame corners and rail walls are explicitly hollow.

Landing frame top remains +1271.666667 mm above GF. The upper landing branch/stringer is lowered 19.467 mm to fit below its 50.8 mm frame depth. Upper pipe supports consequently become 109.467 mm high at their centres. Two short SHS127 ×127 ×6 mm supports transfer the southern landing perimeter to the lower branch. Upper branch bears directly at the landing-frame underside; CU head follows revised upper stringer. Existing plate and anchor geometry retained.

All eighteen reference risers, total3270mm floor rise, step top positions and footprints, RC pillars, anchor groups and C1/CP preserved. Tread-frame, landing-frame and CU show/hide controls are independent. No wood or walking infill added; open steel frame does not establish a finished walking surface.

Landing frame, cross-rail, short-support and branch joints, fastenings/capacity, guarding and eventual finish need engineered details. Existing P06 face registration discrepancy and provisional anchor/RC assumptions retained. No new traditional Vastu location/direction exception identified.


# Metric tread frames and shorter upper supports — revision 72

User clarified the middle pipe spans the 1000 mm step width. Changed all sixteen tread frames to RHS 20 × 40 mm, 3 mm walls; 20 mm vertical and 40 mm horizontal rail width. Each frame includes one centre member of the same section across the width (920 mm clear between the side rails). Open frames only; no walking deck or wood.

The earlier upper stringer was placed too low near the landing, producing approximately 240 mm centre-height cut supports there, decreasing to 105 mm toward the top. Corrected upper stringer to the step rise/going slope, raised its landing branch and connected it to the existing landing beam with a short SHS 127 × 127 × 6 vertical link. Upper support pipes now have a uniform 90 mm centre height, with sloping bottoms and level tops; their existing RHS 101.6 × 152.4 × 4 cross section is retained. End heights differ because of the angled cut.

Upper branch raised approximately 190.7 mm; upper stringer end moves approximately 33.9 mm up within the existing anchor plate. CU's sloped head follows the new stringer underside. Plate and bolt geometry retained. These are diagram geometry corrections, not approved fabrication cuts or connection capacities.

All step top levels, 18 × 181.666667 mm rise references, total 3270 mm rise, 1000 mm step widths and lower/upper goings 281.489333/280 mm retained. Existing lower stringer, main landing beam, C1/CP, concrete pillars and anchor groups preserved. Independent frame and CU visibility toggles retained.

Raised-branch connection, frame joints/fastenings, CU weld/head and load paths require structural detailing. Existing provisional plate/anchor/RC dimensions and P06 registration discrepancy remain. Same traditional stair zone and ascent directions; no new Vastu exception identified.


# Open RHS tread frames — revision 71

Added sixteen rectangular iron frames over the existing tread supports. Owner size: 2 × 4 inch RHS, 3 mm walls. Modeled orientation: 2 inch / 50.8 mm vertically and 4 inch / 101.6 mm horizontally across each perimeter rail. True hollow top/bottom flanges and inner/outer webs represented with mitered corner geometry.

Frame footprint: full 1000 mm step width × existing going, 281.489333 mm lower or 280 mm upper. Open inside, with no boards, deck or infill. Tread support-pipe tops trimmed 50.8 mm so frame tops match the unchanged design step elevations. Lower sloping cuts, stringers, posts, anchors, columns and plinth references retained.

Separate viewer has independent RHS tread frames checkbox, default on. Unchecking hides all frame geometry while keeping the supporting pipes. Existing CU toggle remains independent. Visibility is a diagram option; no detachable fixing method is specified.

Frame-to-pipe connections, frame welds/fasteners, load capacity and eventual walking finish need detailing. Reference risers remain 18 × 181.666667 mm, total 3270 mm. No new traditional Vastu location/direction exception identified.


# Upper-stringer support post CU — revision 69

Added vertical SHS 127 × 127 × 6 mm post CU on the same B3 plinth reference beam as C1. C1/CU share local x=5.581608 m; CU is at z=5.384 m, directly under the upper-flight stringer. Their north–south spacing is 1139 mm.

CU's top is cut to match the upper stringer underside; base uses the same provisional plate/anchor scheme as C1, with four illustrative anchors. C1 and central post CP remain, giving three steel posts total and six anchor groups / 24 bolts. Former C2/C3 stay removed.

All prior stair/frame/pipe/pillar geometry and reference riser/tread positions preserved. Extracted view retains only anchored supporting beams, as revision 68. No wood or walking deck added. Plate, bolt, weld and beam-bearing details remain provisional; engineering required. No new traditional Vastu direction/location exception identified.


# Isolated stair view cleanup — revision 68

Removed B1 guest-wall, B2 5 ft transverse and B4 far transverse reference beams from the separate staircase view, GLB and diagrams.

Retained B3 below C1's anchored base, B5 below CP's anchored base, the upper RC beam receiving the stringer anchor plate, P06/P07 concrete pillars, the anchored P06–P07 steel beam, all steel stringers, tread-support pipes, posts, plates and bolts.

This is an isolated-view cleanup. Main villa structural and reference objects are unchanged. No change to stair layout or traditional Vastu direction. Existing engineering assumptions remain.


# Steel-only staircase — revision 67

Owner specified a 5 × 5 inch square hollow iron beam between P06/P07, same-size stringers and posts, all with 6 mm walls. Tread-support pipes are 4 × 6 inches, with the owner’s final correction to **4 mm walls**. The 6 inch side lies along the stringer. C2/C3 are removed by owner confirmation; C1 and central CP remain.

## Represented arrangement

- P06–P07 beam: SHS 127 × 127 × 6 mm on straight x=7.710 m, between concrete inner faces z=3.810–5.882 m. Its line falls inside both retained pillar footprints, without joining their offset centre lines diagonally.
- CP: same section at x=7.710, z=4.846 m, centred in the clear gap between pillar faces; base on B5 west plinth reference. C1 uses its prior measured B3 plinth axis x=5.581608, z=4.245 m, same 127 × 127 × 6 section.
- Lower and upper landing branches: horizontal SHS, perpendicular to the north–south iron beam. Miter faces shared with their sloping stringers; visible seam markers identify joints, without specifying weld design.
- Six lower and ten upper tread supports: hollow upright RHS 101.6 × 152.4 × 4 mm. Bottom cut follows the stringer top plane; top is horizontal at each retained reference step level. Open hollow walls are modeled explicitly. No timber, tread plate, decking or landing floor is added.
- P06 and P07: retained concrete pillars shown in the extracted view. Each iron-beam end has a perforated anchor plate with four illustrative bolts into its pillar face.
- C1 and CP: perforated base plates with four illustrative anchors each into their plinth reference beams.
- Upper stringer: welded to an anchor plate at the side of an indicative RC floor beam. Four illustrative bolts enter that beam. Its envelope is 230 × 300 × 1250 mm, not an extracted verified structural member.

All 18 reference risers remain 181.666667 mm, total 3270 mm; lower going 281.489333 mm, upper going 280 mm, intended flight widths 1000 mm and landing reference footprint 914.4 × 2139 mm. Reference walking outlines in the plan are dashed, not actual decking. The bare steel does not create finished walking surfaces or confirm headroom.

## Illustrative connections and outstanding design

Five anchor groups / 20 bolts shown. Plate thickness 12 mm, M16/160 mm bolt shanks, hole patterns, base datum, weld seam dimensions and concrete/plinth beam sections are visual assumptions, not owner-selected specifications or engineering approval. Beam capacity, column/plinth capacity, anchors and edge distances, local reinforcement, mitre welds, loads/stability, tread-to-stringer welds, finish buildup and guarding require detailed structural design.

The source P06 face registration discrepancy of 108.84 mm remains disclosed; existing RC pillars are unchanged. Same stair zone, initial westward ascent and clockwise turn are preserved; no new traditional Vastu exception identified. Traditional guidance is not scientific certification.

Separate viewer supports 3D/plan/elevations, upper-anchor, post-base and tread-pipe close-ups, with independent steel/pipe/anchor/concrete/plinth layers. All GLB objects are steel or concrete reference geometry. Browser security prevents automated local HTML visual inspection; geometry and JS checked, SVG plan and tread-support detail rendered for visual QA.
