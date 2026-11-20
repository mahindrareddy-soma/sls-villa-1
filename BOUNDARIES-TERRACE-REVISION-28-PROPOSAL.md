# Revision 29 update

P04–P05 terrace wall, lintel and transom removed; roof beam and pillars retained. P01–P04 screen is now 3 ft solid parapet + 6 ft open breeze blocks, with explicit user approval of the 9 ft east screen as a traditional Vastu exception. This supersedes the lower east screen recorded below.

# Revision 28 — implemented design record

The initial proposal below is superseded by the user's response: BOTH roofs slope NORTH; the east P01–P04 screen is LOWER, modeled as 3 ft solid plus 3 ft open breeze blocks. Terracotta tiles cover roofs; wall perforations remain open. No new Vastu exceptions were approved. Existing east lift approval remains valid.

Final geometry, dimensions and limits are recorded in output/MODEL-NOTES.md and the model's terraceRevision28 metadata. The common south-bay/stairwell wall uses the stairwell specification (6 ft solid + 3 ft blocks), avoiding duplicate overlapping walls. Unaffected outer parapets retain 600 mm height. Boundaries, lift, canopy, screens and headroom are now implemented.

## Superseded initial proposal (history)

# Revision 28 — boundaries and terrace

## Implemented boundaries

- South and west outer plot walls: 10 ft (3048 mm) above existing site-ground datum Y=0.
- Separate R25 west divider: 1 ft (304.8 mm) above deck. Deck Y=624 mm; wall top Y=928.8 mm. Existing south-to-north direction parallel to east boundary preserved.
- R25 south deck wall is separate from the south plot boundary and remains unchanged.

## Terrace proposal — not yet applied

Terrace finished floor is Y=10.170 m after the approved R19 level correction. Dimensions below are above terrace finished floor.

1. Extend the existing east external lift shaft to serve the terrace, keeping its approved 1524 × 1524 mm footprint and existing P04 clearance. Provide a terrace landing door facing into the terrace, aligned with the lower landing doors. Shaft overhead is conceptual until a lift is selected.
2. Extend support columns at P01, P02, P03, P04, P05, P06, P08 and P09 for a terracotta-tiled canopy falling north. Interpret the covered footprint as an L: south full-width bay P01–P03–P06–P05–P04 and east return P04–P05–P09–P08. Northern terrace beyond P08/P09 remains open.
3. Around the south bay perimeter P01 → P02 → P03 → P06 → P05 → P04 → P01, use 3 ft solid parapet + 6 ft open terracotta breeze blocks, total 9 ft (2743.2 mm). These are perimeter connections, not diagonal lines through sequential pillar numbers. Existing outer parapet is only 600 mm, so affected solid bases must first rise to 914.4 mm.
4. Replace the three existing stairwell guard runs with 6 ft solid parapet + 3 ft open terracotta breeze blocks, total 9 ft (2743.2 mm). Preserve a clear landing and entrance; no wall crosses stair arrival.
5. Provide separate terracotta-tiled stair headroom roof falling south, supported conceptually from P05, P06 and P07. Beams span to the stairwell enclosure as needed; pillar locations do not change. Column/beam sizes and three-support roof stability require engineering.
6. Interpret “close these walls with terracotta tiles” as tiled roof coverings over canopy and headroom, leaving breeze-block perforations open. Wall-face tile cladding awaits clarification.
7. Roof pitch and eaves heights will be chosen to clear 9 ft screens; they are design assumptions, not prescribed Vastu dimensions. Roof junctions must drain without discharge into the lift landing or stairwell.

## Traditional Vastu review

Higher south/west plot boundaries and canopy fall toward north agree with the reviewed guidance. Reducing the internal divider retains the higher outer west boundary. Existing east lift location approval is preserved.

New approval required: south-sloping headroom conflicts with preferred north/east roof fall; high east-side screens and increased eastern rooftop enclosure introduce uncertainty about keeping that side lighter/lower. The requested canopy is concentrated in southern and middle/eastern bays, not the extreme northeast corner. Do not describe the existing east lift location as a newly unapproved exception.

Reference: https://www.jainqq.org/pagetext/Vaastu_Principles_English/007748/83

These are traditional beliefs, not scientifically established effects or universal certification. AGENTS.md requires explicit approval before implementing a new conflict or uncertainty.

## Verification and limitations

Boundary model dimensions and unchanged terrace geometry verified against saved revision 27. Existing R27 gate/parking geometry checks pass. JSON, GLB, offline viewer and ZIP regenerated. The low internal divider is not a compliant fall-protection guard. Tall plot walls, rooftop screens, roof supports, wind loads and lift overhead need project-specific structural detailing.
