# Steel option — lower S1 omitted, terrace S1 retained

{
  "lowerS1RemovedFloors": [
    0,
    1,
    2
  ],
  "S1RetainedFloor": 3,
  "existingBeamDepthMM": 900,
  "lowerWall": "Red brick infill; location reference only, no support reactions assigned",
  "support": "Lower east side steel beams connect directly to existing RCC beams; all reactions/connections unverified",
  "removedS1LengthM": 8.546,
  "netSelectedSteelSubtotalKg": 2536.4703493441953,
  "mainVillaModified": false,
  "vastu": "Approved shaft location/directions retained; no new traditional directional exception. Not scientific structural evidence."
}

Existing RCC beams now show owner-confirmed452 mm overall including 150 mm slab depth;230 mm width remains provisional. Lower steel beams require engineered direct RCC connections (moment/shear/uplift/lateral restraint and RCC torsion); red-brick wall is not structural support. Terrace S1 still requires designed bearing/force transfer on its terrace RCC beam. No anchorage, weld or foundation design provided. Ground steel top+624 mm versus RCC top+600 mm remains a junction to resolve. Existing P12 and all other shaft/balcony members retained; main villa unchanged.

Selected main steel estimate now 2536.5 kg; incomplete and unverified. Reconcile supplier GA/reactions, frame stability, P12/beam/foundation capacities, pit/footing interface, first B1 post locations and inherited car/landing clash. Wall is a20 mm symbolic location plane, not prescribed masonry thickness.

Owner dimension correction: existing beam overall depth 452 mm = 150 mm slab + 302 mm downstand. Floor tops retained.


## Revised east landing-corner support
{
  "newPillar": "S4 at lift-landing corner, 1300 mm east of S2",
  "localCentre": [
    4.625,
    13.367
  ],
  "ringsExtended": 5,
  "shaftProjectingArmsRemoved": 12,
  "houseArmsExtended": 8,
  "levels": "GF / first / second / terrace / overhead rings; continuous S4 GF to overhead",
  "sectionStatus": "Matching existing candidate envelopes only, not engineered member sizes",
  "loadPath": "House-beam arms to extended north ring; ring supported at S4/S2/S3; foundations and joints TBD",
  "vastu": "Within approved northern lift/landing arrangement; no new directional exception identified. Traditional guidance is not structural evidence.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
S4 has no designed footing, base plate or anchors. Foundation footprint and ground access/clashes need review. Previous selected-steel totals superseded; current preliminary subtotal 3124.49 kg.


## S4 plinth / deck join
{
  "S4ExtensionMM": 320,
  "S4BottomModelLevelMM": 304,
  "deckGapClosedMM": 150,
  "deckNorthSouthDepthMM": 1146.8,
  "deckThicknessMM": 624,
  "deckTopMM": 624,
  "status": "Visual coordination only; column anchorage, bearing/pedestal/footing and deck joint/support not designed",
  "vastu": "Same approved northern deck/lift direction; no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Current selected-steel subtotal 3133.17 kg supersedes earlier totals.


## Solid ground landing / terrace termination — latest
{
  "groundGratingRemoved": true,
  "groundLanding": "Solid plinth/deck volume to S4; +624 mm top retained",
  "landingPlanLocal": [
    4.625,
    12.337,
    5.825,
    13.467
  ],
  "groundThreshold": "150 mm visual bridge; pit void retained below",
  "S4TopMM": 10170,
  "overheadS4AndExtensionRemoved": true,
  "terraceRailingRetained": true,
  "status": "Construction build-up / support / foundations / embedded steel / joints require structural design",
  "vastu": "Approved northern deck/landing footprint retained; no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Previous overhead S4 and steel-grating ground descriptions are superseded. Current preliminary selected steel subtotal 2969.7 kg.


## Full-depth ground landing / S4 anchored base — latest
{
  "landingSouthLocalZ": 10.947000000000001,
  "landingNorthLocalZ": 13.442,
  "landingNorthSouthDepthMM": 2495,
  "landingTopMM": 624,
  "landingVisualThicknessMM": 624,
  "S4CentreLocal": [
    4.625,
    13.367
  ],
  "S4BaseMM": 624,
  "S4TopMM": 10170,
  "S4Connection": "Proposed base plate/grout/anchor reference on new RCC plinth pedestal; same visualization as S2/S3, all anchorage/foundation design TBD",
  "groundFlushCoversRemoved": true,
  "noGroundGrating": true,
  "overheadS4Absent": true,
  "vastu": "Retains approved northern lift/landing arrangement; no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Previous embedded S4/short landing descriptions superseded. Current selected steel subtotal 2961.02 kg, anchorage/pedestal excluded.


## Uniform plinth — latest
{
  "continuousLandingBounds": [
    7.840000000000001,
    15.859134313099041,
    9.215,
    18.385934313099042
  ],
  "topMM": 624,
  "northAlignedWith": "Outer north face of western shaft plinth",
  "southAlignedWith": "Existing ground deck south edge",
  "S4Bearing": "Integrated continuous plinth; separate 350 mm projecting pedestal removed",
  "depthMM": 2526.8,
  "constructionStatus": "Coordination envelope only; reinforcement, anchors, support/build-up and foundation TBD",
  "vastu": "Approved northern lift/deck arrangement retained; no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Previous separate S4 pedestal and 2495 mm landing-depth descriptions superseded by alignment with western plinth / southern deck edges.


## Owner-finalized layout
Current uniform-plinth steel layout selected for integration into the main villa on 2026-10-04. Engineering/supplier validation remains pending. See ../../LIFT-FINAL-INTEGRATION.md.


## Cement-board / independent PUF roof — latest
{
  "cladding": "Exterior finished fiber-cement/cement boards, nonstructural on secondary frame",
  "liftSupport": "Existing north overhead member reassigned as dedicated horizontal lift-only top/guide support beam, directly on S2/S3; envelope not a structural size",
  "roofSupport": "Independent roof-only RHS posts/purlins on separate main-column brackets; no roof bearing on lift top beam",
  "roofCovering": "Sloping PUF sandwich panels; 60 mm visual envelope, thickness/core/fire rating/fixings manufacturer TBD",
  "roofSlope": "NORTH fall10% provisional; final slope per selected panel manufacturer and drainage design",
  "roofSurfaceLowMM": 15020,
  "roofSurfaceHighMM": 15300,
  "weathering": "Flashing, edge closures, drip edges, lap sealing, low-edge gutter and downpipe route reservation; approved stormwater connection TBD",
  "vendorSteel": "Separate guide bracket supports, door structural jamb/header supports and dedicated top/hoisting anchorage reservations; NO lift loads on boards/PUF/roof-only RHS",
  "limits": "Supplier GA/reactions, rail locations, lifting scheme, machine arrangement, fire enclosure and structural/combined column/foundation checks unverified",
  "vastu": "Same approved northern lift footprint and north-falling parking roof treatment; no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Selected candidate subtotal 2903.7 kg; added systems and vendor top beam excluded/TBD. Board exterior finish and weather-barrier/joint details per manufacturer (James Hardie external cladding technical specification). Roof slope/fixings/weathering per selected PUF manufacturer;10% is a model assumption, not a universal minimum.


## Waterproof covers / NE rainwater — latest
{
  "covers": 11,
  "upperFloors": [
    1,
    2,
    3
  ],
  "coverSystem": "Continuous supported substrate/tray + trafficable waterproof/slip-resistant finish over retained grating",
  "coverFalls": "1% north +1% east visual gradients; threshold/build-up/load/ponding checks and joints TBD",
  "roofFalls": "10% north +10% east provisional; PUF rib/joint orientation and manufacturer slope confirmation required",
  "lowRoofCornerLocal": [
    5.65,
    13.65
  ],
  "sharedRiserLocal": [
    5.575,
    13.8
  ],
  "riserBottomMM": 120,
  "riserTopMM": 14940,
  "connectedFloors": [
    0,
    1,
    2,
    3
  ],
  "firstFloorWideningDrain": true,
  "outlet": "Ground stormwater connection reservation; no discharge onto deck/parking/pit",
  "roofLiftSeparation": "Dedicated lift-only beam, roof-only frame and independent steel provisions retained",
  "vastu": "Approved northern lift/deck arrangement retained; NE water direction reviewed, no new traditional directional exception identified.",
  "mainVillaModified": false,
  "rccOptionModified": false
}
Earlier NORTH-only roof fall and terrace-terminating rainwater pipe descriptions superseded. Added covers/drains excluded from candidate takeoff.


This separate P12 viewer, JSON and GLB are synchronized with the revised steel option. S1 is terrace-only; lower steel supports are direct RCC connection concepts.
