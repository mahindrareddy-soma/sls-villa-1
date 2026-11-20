"""First/second north sit-outs: west inward door + 900 mm wall below side light."""
import copy,math
from scripts.granite_opening_linings import bounds,subtract,mesh_boxes
KEY='northSitoutBalconyEntrances'
TAG='North sit-out balcony '
def facade_scope(o,ox):
 if o['floor'] not in [1,2] or 'p' not in o:return False
 return o['name'] in ['Front glazed facade','R48 North front paint • Front glazed facade'] and o['p'][0]-ox-o['s'][0]/2<=3.525+1e-7 and o['p'][0]-ox+o['s'][0]/2>=.52-1e-7

def apply(model):
 if model.get(KEY):return
 ox,oz=model['buildingOrigin'];obs=model['objects'];regs=model['fourSideGraniteOpenings']['openings']
 oldregs=[g for g in regs if g['floor'] in [1,2] and g['name'].startswith('FW1')]
 assert len(oldregs)==2
 oldids=[g['id'] for g in oldregs]
 removed=[o for o in obs if o['floor'] in [1,2] and (o['name'].startswith('FW1') or o.get('graniteOpeningId') in oldids)]
 obs[:]=[o for o in obs if o not in removed]
 wallspec=copy.deepcopy(next(o['wallSpecification'] for o in obs if o.get('wallSpecification') and o['name']=='Front glazed facade'))
 rows=[]
 for f in [1,2]:
  ffl=model['levels'][f];plane=10.937;g=next(g for g in oldregs if g['floor']==f)
  def add(n,x,z,w,h,d,y,mat='trim',kind='opening',**kw):
   o=dict(name=TAG+n,p=[ox+x,ffl+y,oz+z],s=[w,h,d],rot=0,mat=mat,floor=f,kind=kind,**kw);obs.append(o);return o
  def masonry(n,a,b,lo,hi):
   return add(n,(a+b)/2,plane,b-a,hi-lo,.2032,(lo+hi)/2,'wall','structure',wallSpecification=copy.deepcopy(wallspec),northSitoutBalconyMasonry=True)
  # Same facade wall name lets the setting-out extractor form one continuous run.
  for name,a,b,lo,hi in [('window low wall',.52,2.11,0,.9),('door/window pier',2.11,2.21,0,2.75)]:
   wall=masonry(name,a,b,lo,hi);wall['name']='Front glazed facade'
   # Actual wall-face coatings; same existing finish materials/colors.
   for side in [-1,1]:add(name+' finish '+str(side),(a+b)/2,plane+side*.1021,b-a,hi-lo,.001,(lo+hi)/2,'wall','exterior-finish')
  # P11 starts at local X3.36. Do not fill/cut its existing footprint.
  add('west jamb weather closure',3.335,plane,.05,2.75,.2032,1.375,'trim','opening',specification='Nonstructural 50 mm aluminium closure to retained P11 east face; seals/fixings TBD')
  # Finished side-light aperture1590 x1850, sill900, head2750.
  window_name='Sit-out north fixed window • 1.590 × 1.850 m'
  first=None
  for i,(a,b) in enumerate([(.565,1.2925),(1.3375,2.065)],1):
   pane=add('window glass '+str(i),(a+b)/2,plane,b-a,1.76,.035,1.825,'glass',specification='Impact-safety glass type/thickness and wind design by glazing supplier')
   if first is None:first=pane
  for x in [.5425,1.315,2.0875]:add('window aluminium upright',x,plane,.045,1.85,.09,1.825)
  for y in [.9225,2.7275]:add('window aluminium rail',1.315,plane,1.59,.045,.09,y)
  # Replace old lining register with the new window; door/transom excluded.
  g.update(name=window_name,p=[ox+1.315,ffl+1.825,oz+plane],width=1.59,height=1.85,finishedWidth=1.59,finishedHeight=1.85,revealCenter=[ox+1.315,ffl+1.825,oz+plane],sourceIndex=obs.index(first))
  for side,x,y,w,h in [('jamb A',.51,1.825,.02,1.85),('jamb B',2.12,1.825,.02,1.85),('sill',1.315,.89,1.63,.02),('head',1.315,2.76,1.63,.02)]:
   add('Granite '+side,x,plane,w,h,.2032,y,'graniteOpening',graniteOpeningId=g['id'],graniteSide=side,specification='20 mm modeled granite lining; bedding/restraint/waterproofing TBD')
  # Door opening1100 x2750 overall, including a fixed350 mm transom module.
  for x in [2.235,3.285]:add('door stationary aluminium jamb',x,plane,.05,2.75,.10,1.375)
  add('door top aluminium rail',2.76,plane,1.1,.05,.10,2.725)
  add('door/transom aluminium rail',2.76,plane,1.1,.05,.10,2.4)
  add('door fixed transom glass',2.76,plane,1.,.275,.035,2.5625,'glass',specification='Door-associated transom; no granite lining')
  # Door shown90 degrees inward. 980 mm leaf / 1000 mm frame opening.
  hinge_x,hinge_z=3.25,plane;leaf=.98;rot=math.pi/2
  def leaf_part(n,along,y,w,h,depth,mat='trim'):
   o=add('door '+n,hinge_x,hinge_z-along,w,h,depth,y,mat,doorAssembly=True);o['rot']=rot;return o
  leaf_part('operable safety glass',leaf/2,1.19,.88,2.25,.03,'glass')
  for along in [.025,.955]:leaf_part('leaf aluminium stile',along,1.19,.05,2.35,.05)
  for y in [.04,2.34]:leaf_part('leaf aluminium rail',leaf/2,y,.98,.05,.05)
  leaf_part('handle reservation',.90,1.1,.025,.20,.10)
  for y in [.30,2.05]:leaf_part('hinge reservation',0,y,.04,.09,.06)
  rows.append(dict(floor=f,axis=0,fixed=plane,window=dict(name='Sit-out north fixed window',start=.52,end=2.11,width=1.59,sill=.9,height=1.85,head=2.75,granite=True),door=dict(name='Sit-out north balcony entrance',start=2.21,end=3.31,width=1.1,height=2.75,sill=0,head=2.75,doorModuleHead=2.4,transomModuleHeight=.35,frameClearWidth=1.,modeledClearWidthAt90=.965,frameClearHeight=2.375,leafWidth=.98,leafHeight=2.35,swing='inward90 degrees, west hinge'),P11FrameClearance=.05))
 # Re-form only the three neighboring facade masonry pieces per floor from
 # their nominal boxes; apply ALL retained granite cutters, preserving other
 # window rebates while restoring removed full-height FW1 granite rebates.
 cutters=[bounds(o) for o in obs if o.get('graniteOpeningId')]
 changed=[]
 for o in obs:
  if facade_scope(o,ox) or o.get('northSitoutBalconyMasonry') or (o['name'].startswith(TAG) and o['kind']=='exterior-finish'):
   pieces=[bounds(o)]
   for cutter in cutters:pieces=[p for box in pieces for p in subtract(box,cutter)]
   assert pieces
   mesh_boxes(o,pieces);changed.append(o['name'])
 model['fourSideGraniteOpenings']['openingCount']=len(regs)
 model['fourSideGraniteOpenings']['stonePieces']=sum(bool(o.get('graniteOpeningId')) for o in obs)
 model['wallMaterialSpecification']['specifiedObjects']=sum(bool(o.get('wallSpecification')) for o in obs)
 model[KEY]=dict(status='owner-authorised balcony access layout; supplier/structural/weathering details pending',floors=rows,originalBayMM=[3005,2750],newWindowMM=[1590,1850],windowSillMM=900,doorBayMM=[1100,2750],doorModuleHeadMM=2400,transomModuleHeightMM=350,frameClearWidthMM=1000,modeledClearWidthAt90MM=965,frameClearHeightMM=2375,windowDoorPierMM=100,P11WeatherClosureMM=50,removedGraphics=len(removed),retained='All columns/RCC/beams/slabs/balconies/lift/stairs, Bedroom1 final furniture/windows and all other rooms/openings unchanged',details=['Powder-coated aluminium visual frames; profile, safety glass type/thickness, hinges/locks, head support, anchorage and wind loads require supplier design.','900 mm wall includes granite sill top; red-brick masonry loading and support require engineer verification.','Inward door keeps balcony walkway clear; opening/clear dimensions are modeled allowances, not manufacturer certified clear access.','Threshold/track drainage, waterproofing and weather seals remain to be coordinated; no outer balcony guard replaced.','Use age-appropriate access control for balcony doors; no child-safety certification.'],vastuReview='Existing approved north balcony access/footprint retained; north glazing reduced with low-wall side light and west-side door. No new traditional directional exception identified; traditional preferences are not scientific certification.')
 model['notes'].insert(0,'Both north sit-outs: former3005x2750 fixed glazing replaced with west1100 door bay including2400 mm door module+350 transom,1000 mm nominal frame-clear width (~965 at modeled90deg leaf), and1590x1850 fixed side window on900 mm sill wall. Door kept50 mm clear of P11; columns/RCC/balconies/other rooms unchanged. Granite follows side window only, no door/transom granite; support/glass/threshold/weathering/product details pending.')
