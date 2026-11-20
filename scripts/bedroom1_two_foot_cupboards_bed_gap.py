"""Owner request: 2 ft deep main cupboards and 2 ft between Bedroom 1 beds."""
KEY='bedroom1TwoFootCupboardsBedGap'
CUPNAMES=['Bedroom 1 south cupboard','Bedroom 1 cupboard sliding front','Bedroom 1 cupboard recessed pull']
def in_scope(o):
 return o['floor']==1 and (o['name'] in CUPNAMES or o['name'].startswith(('Bedroom 1 corner north west-head ','Bedroom 1 corner east study ','Bedroom 1 corner chair ','Bedroom 1 corner notebook ')))
def apply(model):
 if model.get(KEY):return
 ox,oz=model['buildingOrigin'];obs=model['objects'];depth=.6096;front=7.562+depth
 for o in obs:
  if o['floor']!=1:continue
  n=o['name']
  if n==CUPNAMES[0]:o['s'][2]=depth;o['p'][2]=oz+7.562+depth/2
  elif n in CUPNAMES[1:]:o['p'][2]+=.1524
  elif n.startswith('Bedroom 1 corner north west-head '):o['p'][0]-=.6096
  elif n.startswith('Bedroom 1 corner east study '):o['p'][2]-=.710
  elif n.startswith(('Bedroom 1 corner chair ','Bedroom 1 corner notebook ')):
   # Keep two seats usable below Bed B; 700 mm centre spacing. Lower end of
   # retained 1800 mm desktop also provides shared supplies / activity space.
   o['p'][2]-=.300 if ('chair 1 ' in n or 'notebook 1' in n) else .500
 layout=model['bedroom1NorthwestCornerBedsEastStudy']
 model[KEY]=dict(status='owner-finalised layout; window/product coordination pending',ownerFinalised=True,ownerFinalisedOn='2026-10-20',cupboardSizeMM=[2753.4,609.6,2400],cupboardFrontLocalZ=front,
  bedGapMM=609.6,northBedShiftEastMM=609.6,
  northwestBed=dict(head='south',centreLocal=[7.0784,9.8154],retained=True),
  northBed=dict(head='west',centreLocal=[5.0288,10.3654],fullLocalX=[4.0788,6.0188],fullLocalZ=[9.9154,10.8154]),
  clearancesMM=dict(cupboardToNWBed=603.8,cupboardToNorthBed=1743.8,betweenBedFramesIncludingHeadboard=609.6,shortfallFromTwoFeetAtNWBed=5.8,studyNorthEndToNorthBedSouthEdge=20,entryPassage=1185),
  study=dict(sizeMM=[1800,400,750],alignedWall='east',shiftSouthMM=710,localX=[3.525,3.925],localZ=[8.0954,9.8954],seatCentresLocal=[[4.225,8.95],[4.225,9.65]],seatCentreSpacingMM=700,chairFaces=['east','east'],note='Study stops 20 mm south of north bed; upper chair and notebook stay below bed. Check actual chair/child movements and product dimensions; this is not an occupied circulation certification.'),
  fan=layout['fan'].copy(),
  retained='NW bed, both bed directions/mattresses/heights, north-bed north-wall setback, cupboard width/height/sliding pulls, vestibule storage, all construction/openings/doors/granite/RCC/stairs/lift/other rooms/floors retained.',
  childDetails=['Existing window safeguards/escape/cordless-covering requirements retained for west/north windows.',
   'Beds are now separated by 609.6 mm; previous joined-bed junction is superseded.',
   'Cupboard-to-NW-bed space is only 603.8 mm, 5.8 mm less than 2 ft: compact circulation, not comfortable wide access.',
   'Rounded edges, anchored tall storage and soft-close anti-jump cupboard hardware remain product details; no fabrication/safety certification.'],
  vastuReview='Same south-head/west-head beds, south storage and east-facing study; existing west-head approval retained; no new traditional directional exception identified. Belief-based preferences, not scientific certification.')
 layout['status']='Furniture/storage positions superseded by bedroom1TwoFootCupboardsBedGap; directions/openings retained.'
 model['notes'].insert(0,'Bedroom 1: main south cupboards now609.6 mm (2 ft) deep, width2753.4/height2400 retained. North bed moved609.6 mm east for exact609.6 mm frame/headboard gap to NW bed; study moves710 mm south, two east-facing seats repositioned. Actual cupboard clearances603.8 mm NW and1743.8 mm north bed. NW bed and all construction/openings/vestibule storage/other rooms unchanged. Compact aisle and child-window/product details remain pending.')
