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
 window_start,pair_joint,door_end=.745+.1524,2.21,3.36-.2286
 window_width,door_width=pair_joint-window_start,door_end-pair_joint
 window_centre,door_centre=(window_start+pair_joint)/2,(pair_joint+door_end)/2
 leaf=door_width-.12
 for f in (1,2):
  ffl=model['levels'][f];plane=10.937;g=next(g for g in oldregs if g['floor']==f)
  def add(n,x,z,w,h,d,y,mat='trim',kind='opening',**kw):
   o=dict(name=TAG+n,p=[ox+x,ffl+y,oz+z],s=[w,h,d],rot=0,mat=mat,floor=f,kind=kind,**kw);obs.append(o);return o
  for name,a,b,hi in [
   ('P10 wall return',.52,window_start,2.75),
   ('window low wall',window_start,pair_joint,.9),
   ('P11 wall return',door_end,3.36,2.75),
  ]:
   wall=add(name,(a+b)/2,plane,b-a,hi,.2032,hi/2,'wall','structure',
            wallSpecification=copy.deepcopy(wallspec),northSitoutBalconyMasonry=True)
   wall['name']='Front glazed facade'
   for side in [-1,1]:
    add(name+' finish '+str(side),(a+b)/2,plane+side*.1021,b-a,hi,.001,hi/2,'wall','exterior-finish')
  # Continuous head and one shared aluminium mullion at the window/door joint.
  # The low wall and the three external window reveals stay in the assembly.
  add('continuous head aluminium rail',(window_start+door_end)/2,plane,door_end-window_start,.05,.10,2.725)
  add('shared window and door mullion',pair_joint,plane,.05,2.75,.10,1.375)
  first=None
  for i,(a,b) in enumerate([(window_start+.045,window_centre-.0225),(window_centre+.0225,pair_joint-.025)],1):
   pane=add('window glass '+str(i),(a+b)/2,plane,b-a,1.755,.035,1.8225,'glass',
            specification='Impact-safety glass type/thickness and wind design by glazing supplier')
   if first is None:first=pane
  for x in [window_start+.0225,window_centre]:
   add('window aluminium upright',x,plane,.045,1.85,.09,1.825)
  add('window aluminium bottom rail',window_centre,plane,window_width,.045,.09,.9225)
  window_name=f'Sit-out north fixed window • {window_width:.4f} × 1.850 m'
  g.update(name=window_name,p=[ox+window_centre,ffl+1.825,oz+plane],width=window_width,
           height=1.85,finishedWidth=window_width,finishedHeight=1.85,
           revealCenter=[ox+window_centre,ffl+1.825,oz+plane],sourceIndex=obs.index(first),
           sharedJamb='Aluminium mullion at door joint')
  stone_centre=window_centre-.01
  for side,x,y,w,h in [('jamb A',window_start-.01,1.825,.02,1.85),
                        ('sill',stone_centre,.89,window_width+.02,.02),
                        ('head',stone_centre,2.76,window_width+.02,.02)]:
   add('Granite '+side,x,plane,w,h,.2032,y,'graniteOpening',graniteOpeningId=g['id'],
       graniteSide=side,specification='20 mm modeled granite lining at masonry reveal')
  add('door west aluminium jamb',door_end-.025,plane,.05,2.75,.10,1.375)
  add('door/transom aluminium rail',door_centre,plane,door_width,.05,.10,2.4)
  add('door fixed transom glass',door_centre-.0125,plane,door_width-.075,.275,.035,2.5625,
      'glass',specification='Door-associated transom')
  hinge_x,hinge_z=door_end-.06,plane
  def leaf_part(n,along,y,w,h,depth,mat='trim'):
   o=add('door '+n,hinge_x,hinge_z-along,w,h,depth,y,mat,doorAssembly=True)
   o['rot']=math.pi/2
  leaf_part('operable safety glass',leaf/2,1.19,leaf-.10,2.25,.03,'glass')
  for along in [.025,leaf-.025]:leaf_part('leaf aluminium stile',along,1.19,.05,2.35,.05)
  for y in [.04,2.34]:leaf_part('leaf aluminium rail',leaf/2,y,leaf,.05,.05)
  leaf_part('handle reservation',leaf-.08,1.1,.025,.20,.10)
  for y in [.30,2.05]:leaf_part('hinge reservation',0,y,.04,.09,.06)
  clear_width=door_width-.075
  rows.append(dict(floor=f,axis=0,fixed=plane,
   window=dict(name='Sit-out north fixed window',start=window_start,end=pair_joint,
               width=window_width,sill=.9,height=1.85,head=2.75,granite=True),
   door=dict(name='Sit-out north balcony entrance',start=pair_joint,end=door_end,
             width=door_width,height=2.75,sill=0,head=2.75,doorModuleHead=2.4,
             transomModuleHeight=.35,frameClearWidth=clear_width,modeledClearWidthAt90=clear_width-.035,
             frameClearHeight=2.375,leafWidth=leaf,leafHeight=2.35,swing='inward90 degrees, west hinge'),
   P10OpeningGap=.1524,P11OpeningGap=.2286,sharedMullion=True))
 # Re-form only the three neighboring facade masonry pieces per floor from
 # their nominal boxes; apply ALL retained granite cutters, preserving other
 # window rebates while restoring removed full-height FW1 granite rebates.
 cutters=[bounds(o) for o in obs if o.get('graniteOpeningId')]
 changed=[]
 for o in obs:
  if facade_scope(o,ox) or o.get('northSitoutBalconyMasonry') or (o['name'].startswith(TAG) and o['kind']=='exterior-finish'):
   pieces=[bounds(o)]
   if o.get('northSitoutBalconyMasonry') or o['name'].startswith(TAG+'P10 wall return finish'):
    pillar=next(p for p in obs if p['floor']==o['floor'] and p['kind']=='pillar' and p['name'].startswith('P10 '))
    pieces=[part for piece in pieces for part in subtract(piece,bounds(pillar))]
   for cutter in cutters:pieces=[p for box in pieces for p in subtract(box,cutter)]
   assert pieces
   mesh_boxes(o,pieces);changed.append(o['name'])
 model['fourSideGraniteOpenings']['openingCount']=len(regs)
 model['fourSideGraniteOpenings']['stonePieces']=sum(bool(o.get('graniteOpeningId')) for o in obs)
 model['wallMaterialSpecification']['specifiedObjects']=sum(bool(o.get('wallSpecification')) for o in obs)
 model[KEY]=dict(status='continuous window and door frame with masonry returns to P10 and P11',
                 floors=rows,windowSillMM=900,doorModuleHeadMM=2400,transomModuleHeightMM=350,
                 windowDoorPierMM=0,P10OpeningGapMM=152.4,P11OpeningGapMM=228.6,
                 details=['Verify glazing and door hardware, frame fixings, head support and sill drainage.',
                          'The joint between door and fixed window is a shared aluminium mullion.'])
 model['notes'].insert(0,'First and second north sit-outs: 152.4 mm P10 and 228.6 mm P11 wall returns, with a 1312.6 mm fixed window and 921.4 mm door bay sharing a continuous aluminium frame. Retained window sill, door/transom heads and inward swing.')
