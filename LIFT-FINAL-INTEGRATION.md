# Final lift integration and red-brick wall specifications

The owner-finalized steel lift layout is now integrated into the full villa model from the current procurement viewer. Its 1143 source objects comprise 1140 integrated assembly/context objects and three wall location-only reference planes. The latter are omitted in the villa because the actual villa walls already represent the masonry; their existing finish colors are retained.

The latest layout includes the continuous +624 mm ground plinth aligned with the western shaft plinth and southern deck, the pit retained below, S4 anchored on the continuous plinth and ending at terrace, upper-floor grating, terrace railing and lower direct RCC support with S1 retained above terrace only. Existing P11–P12 RCC beams use the latest 452 mm overall depth including 150 mm slab. The existing car positions and approved northern footprint remain. Known ground landing/car coordination remains unresolved.

249 solid wall graphics now carry red-brick masonry specifications in the model JSON, GLB node extras and wall-material-specifications.csv. Their geometry, material color keys and paint/render finishes are unchanged. Open terracotta screens, wooden partitions, RCC beams/columns and lift pit concrete retain their materials. No lift or steel reactions are assigned to brick masonry. Brick grade, mortar, reinforcement/restraints and construction build-up remain to be detailed.

Finalization records the owner's architectural layout choice. Candidate steel sections, connections, foundations, existing RCC capacity and supplier lift fit remain subject to structural/supplier validation; this is not a construction or fabrication release.

Traditional Vastu review: retains the previously approved northern shaft, landing and deck arrangement. No new directional exception identified. Traditional guidance is not scientific evidence of structural performance.

A preserved pre-integration snapshot is in revisions/before-final-lift-villa-integration. build_model.py reapplies the finalized lift from its canonical isolated model so regeneration retains this decision.


## Latest house synchronization
The main house now includes the latest1403 assembly/context elements from the1406-object lift source. Three location-only red-brick planes remain omitted in favor of actual house walls. Villa total6921 objects. This supersedes the earlier1143/1140-source/integrated counts. New features: independent NE-falling PUF roof, cement-board secondary enclosure framing, dedicated lift-only/guide/door/hoisting steel provisions,11 waterproof walkway covers and shared NE roof/floor drainage. All5518 non-lift house elements and249 red-brick wall specifications/finishes are unchanged. Current lift enclosure uses the latest cement-board finish. Architectural concept geometry only; existing engineering/supplier/TBD constraints remain. No new traditional directional Vastu exception identified.
