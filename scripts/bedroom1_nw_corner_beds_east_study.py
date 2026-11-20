"""Owner-corrected NW south-head bed + east-extending west-head bed."""
KEY='bedroom1NorthwestCornerBedsEastStudy'
PREFIX='Bedroom 1 corner '

def in_scope(o):
 return o['floor']==1 and o['name'].startswith(('Bedroom 1 kids ',PREFIX))

def apply(model):
 if model.get(KEY):return
 ox,oz=model['buildingOrigin'];ffl=model['levels'][1];obs=model['objects']
 old=[o for o in obs if in_scope(o)];obs[:]=[o for o in obs if not in_scope(o)]
 def add(n,x,z,w,h,d,y,mat='oak'):
  obs.append(dict(name=PREFIX+n,p=[ox+x,ffl+y,oz+z],s=[w,h,d],mat=mat,floor=1,kind='furniture',rot=0))
 # 900x1900 mattresses; NW platform2000, east platform1900 long +40 mm heads.
 # Bed A in northwest: head SOUTH, foot north; stop 20 mm from wall faces.
 add('NW south-head platform',7.0784,9.8154,.9,.25,2.,.125)
 add('NW south-head mattress',7.0784,9.8154,.9,.15,1.9,.325,'bed')
 add('NW south-head headboard',7.0784,8.7954,.9,.65,.04,.325)
 add('NW south-head pillow',7.0784,9.1404,.60,.10,.38,.45,'white')
 # Bed B at north wall, head WEST, joined at Bed A's northeast-facing side.
 add('north west-head platform',5.6384,10.3654,1.9,.25,.9,.125)
 add('north west-head mattress',5.6384,10.3654,1.9,.15,.9,.325,'fabric')
 add('north west-head headboard',6.6084,10.3654,.04,.65,.9,.325)
 add('north west-head pillow',6.2634,10.3654,.38,.10,.60,.45,'white')
 # North-return study would conflict with the moved bed; straight east-wall desk.
 add('east study top',3.725,9.7054,.4,.035,1.8,.7325)
 for x in [3.565,3.885]:
  for z in [8.8454,10.5654]:add('east study leg',x,z,.035,.715,.035,.3575,'trim')
 for i,z in [(1,9.25),(2,10.15)]:
  x=4.225
  add(f'chair {i} seat',x,z,.4,.06,.4,.4,'fabric')
  add(f'chair {i} back',x+.18,z,.035,.36,.4,.55,'fabric')
  for dx in [-.15,.15]:
   for dz in [-.15,.15]:add(f'chair {i} leg',x+dx,z+dz,.03,.37,.03,.185,'wood')
  add(f'notebook {i}',3.725,z,.30,.012,.25,.756,'white')
 model[KEY]=dict(status='implemented latest owner steering: NW head south; second head west moved to north wall',children=2,ages='not supplied; school-age furniture assumption',
  beds=dict(arrangement='Northwest corner L, west bed head south; north bed head west; no platform overlap',mattressSizeMM=[900,1900],platformSizesMM=dict(northwest=[900,2000],eastExtending=[900,1900]),headPanelThicknessMM=40,mattressTopAboveFFLMM=400,headboardHeightMM=650,
   northwest=dict(head='south',centreLocal=[7.0784,9.8154],fullLocalX=[6.6284,7.5284],fullLocalZ=[8.7754,10.8154]),
   eastExtending=dict(head='west',centreLocal=[5.6384,10.3654],fullLocalX=[4.6884,6.6284],fullLocalZ=[9.9154,10.8154])),
  clearancesMM=dict(cupboardToNWBed=756.2,cupboardToNorthBed=1896.2,eastStudyFrontToNorthBedFoot=763.4,eastChairUseReservation=700,NWBedToNorthWall=20,NWBedToWestWall=20,northBedToNorthWall=20,entryPassage=1185),
  desk=dict(shape='Straight two-seat desk aligned to east wall',sizeMM=[1800,400,750],localX=[3.525,3.925],localZ=[8.8054,10.6054],chairFaces=['east','east'],note='L north return omitted because second bed is now on north wall. Compact 763.4 mm north chair bay; tuck chair for access, not a through-route behind an occupied child. Fit adjustable chair/footrest and depth to ages before purchase.'),
  fan=dict(localPoint=[6.0244,9.086],above='open central floor south of north bed and east of NW bed',geometryAdded=False,reference='Owner 5 ft from west and south inner faces; assumed actual-wall datum',note='Location retained; equal airflow to both beds and blade/drop clearances are not established.'),
  retained='All construction/openings/windows/granite/doors, fitted south cupboards, vestibule storage, RCC/stairs/lift and other rooms/floors exactly retained.',
  childDetails=['NW bed lies next to west window; north bed is below north window. Resolve window guards/stops, escape and cordless coverings before child use; screens do not prevent falls.',
   'Joined beds require a fitted connection and mattress/frame junction detail to avoid an unintended gap; zero-gap graphic contact is not an entrapment certification.',
   'Retain low 400 mm sleeping surfaces, 650 mm headboards; specify rounded edges, anti-tip storage anchorage and soft-close anti-jump cupboard tracks.',
   'No bunks/ladder/overhead bed storage. Ages and product safety details remain unknown.'],
  vastuReview='South head and previously approved west head retained. Both study seats face east. No new traditional directional exception identified; belief-based preferences are not scientific certification.',
  removedFurnitureGraphics=len(old),addedFurnitureGraphics=27)
 model['bedroom1KidsTwinLayout']['status']='Furniture superseded by bedroom1NorthwestCornerBedsEastStudy; fitted south cupboards retained.'
 model['notes'].insert(0,'Bedroom 1 latest owner steering: NW bed head SOUTH; second bed head WEST moved against NORTH wall. Straight east-wall two-seat desk1800x400x750 mm; north L return omitted for bed clearance. Cupboard aisles756.2 mm to NW bed/1896.2 mm to north bed; north study-chair bay763.4 mm. Fan point retained over central open floor. Construction/openings/storage and other rooms/floors unchanged. Window protection and joined-bed/product details pending.')
