# Plinth-beam / wall alignment review

Owner supplied `Villa no.01 LS North PB.pdf` on 8 October 2026 as a future reference and requested all walls aligned to it. The original is preserved in `source-structure/plinth-beams/`. SD-4, revision R0, dated 30-11-2025, is titled PLINTH BEAM LAYOUT & DETAILS for LS NORTH FACING VILLA - 01. Document notes are reference content, not additional user instructions.

**Primary wall planes have been coordinated. Full wall support verification remains incomplete.** The current model's metadata and generator identify Villa 002 architectural plans on the Villa 001 plot. The owner explicitly confirmed this Villa 01 structural plan supersedes that architectural trace as the governing plinth reference.

## Before-correction comparison

The source E edge is provisionally treated as south and A as north, based on the column pattern. The sheet does not show a north arrow. Source east/south outer beam corner is provisionally placed at house local (0,0). This is an illustrative comparison, not a confirmed survey registration or permission to relocate structural columns.

Using the visually labelled 200 mm PB1 width and clear dimensions gives east/internal/west beam centrelines X=0.100/3.475/7.650 m. The source outer width is approximately 7.750 m (the 3176 mm lower east bay differs by 1 mm). Source E/D/B/A transverse centrelines are approximately Z=0.100/3.644/7.761/10.937 m. The left chain gives approximately 11.037 m overall.

| Ground wall | Previous model centreline | Conditional source beam centreline | Model minus source |
|---|---:|---:|---:|
| Kitchen / guest separation | X 3.600 m | X 3.475 m | +125 mm west |
| Guest front / north wall | Z 3.695 m | Z 3.644 m | +51 mm north |
| East exterior | X 0.0484 m | X 0.100 m | -51.6 mm east |
| West exterior (main thickness) | X 7.7766 m | X 7.650 m | +126.6 mm west |
| South exterior | Z 0.0484 m | Z 0.100 m | -51.6 mm south |
| North entrance | Z 11.0886 m | Z 10.937 m | +151.6 mm north |

These are centreline differences, not a structural acceptance tolerance. Wall faces need not always coincide with beam faces, and complete bearing/load-path adequacy cannot be established from this projection. Existing pillars, stairs, lift interfaces, openings and furniture are tied to the current trace; shifting wall pieces in isolation would leave an inconsistent house.

## Source closure issues

- Left depth chain: 3344 + 200 + 3917 + 200 + 2976 + 400 = 11037 mm.
- Right depth chain: 3344 + 200 + 1372 + 200 + 1094 + 200 + 4202 + 400 = 11012 mm: **25 mm discrepancy**.
- East clear width labels are 3175 and 3176 mm: **1 mm discrepancy**.
- Northern short-spine width chain: 2453 + 200 + 1297 = 3950 mm versus the full western clear bay 3975 mm: **25 mm discrepancy**.

These require face/dimension clarification. They must not be silently averaged or treated as surveyed coordinates. The comparison uses the left depth chain and positions the short northern spine from the 2453 mm dimension; its other face then does not satisfy the 1297 mm label.

## All-wall coverage

`all-wall-audit.csv` inventories all **249** current red-brick specified graphic objects (including split panels above openings, not 249 independent wall runs). 44 ground-wall graphics have a provisional parallel-beam comparison; 121 upper-level graphics require the relevant upper-floor framing/slab drawings; 84 graphics fall outside the source comparison or require separate support references. This includes site boundaries, external utility/baths/decks, parapets and other additions. A plinth plan cannot confirm upper-floor wall support or foundations for those external additions.

The 200 x 300 mm PB1 source detail does not supersede the separate owner-confirmed 452 mm overall P11–P12 floor beam depth. Existing measured stair plinth-face revision 66 remains a separate owner reference and must be reconciled with this drawing rather than erased.

## Applied correction

120 masonry graphic objects were corrected within 371 modified objects, including attached openings and selected wall-mounted contents. Kitchen/guest divider now X=3.475 m, guest front wall Z=3.644 m, east/south exterior centrelines 0.100 m, west exterior X=7.650 m, and north exterior Z=10.937 m. The west stair-back wall also follows X=7.650 m. Split wall panels preserve the doorway; all 249 masonry objects retain materials and finishes. Ground kitchen west cabinets/refrigerator and guest TV/north cabinets move with their internal walls; ground living north TV moves with its wall.

This applies the primary wall axes with the left depth chain. It does not settle the 25 mm conflict, establish absolute site coordinates, or redesign RCC/slabs/stairs/lift. Model object count stays 6921. Existing RCC/pillars/slabs, stairs and lift geometry were checked unchanged; these interfaces remain to be coordinated against verified structural coordinates. Main JSON, GLB, viewer and ZIP refreshed. The build hook retains the correction. Backup: revisions/before-Villa01-plinth-wall-alignment. Applied object details: applied-wall-changes.json; validation: validation.json.

## Remaining coordination

SD-4 is now the confirmed governing plinth reference. Resolve source site registration/25 mm closure ambiguity and coordinate the revised wall interfaces with verified RCC coordinates; upper-floor walls need their actual floor support drawings. Do not reshape confirmed existing RCC based solely on this provisional overlay.

Vastu: wall-plane corrections retain room uses/directions and every existing approval; no new directional exception identified. Any later layout changes must be reviewed under the owner's existing traditional Vastu requirement. Traditional guidance is not structural evidence or universal certification.

Artifacts: `reference-dimensions.json`, `all-wall-audit.csv`, `plinth-wall-comparison.png`; reproducible read-only script `scripts/audit_plinth_wall_alignment.py`.


## Subsequent stair-post coordination

Owner subsequently authorized C1/CP relocation while retaining stair length and risers. See STAIR-POST-PLINTH-ALIGNMENT.md. C1 nowX5.087 andCPX7.650; related support connections/reference beams coordinated. All stair walking geometry, risers and stringers remain unchanged. The earlier statement that stairs were retained applies to the wall correction stage; the current post update supersedes that stage for support geometry only.
