"""Apply the owner-approved steel proposal; dimensions remain unengineered."""
proposal90=json.loads((ROOT/'output/lift-steel-option-1/steel-model.json').read_text())
removed90=[];changed90=[]
def remove90(pred):
 keep=[]
 for o in objects:
  if pred(o):removed90.append(o['name'])
  else:keep.append(o)
 objects[:]=keep
remove90(lambda o: o['kind'] in ['lift','lift-column'] or
 (o['kind']=='lift-beam' and 'glazing boundary' not in o['name']) or
 o['name'].startswith(('R49 Lift ','R49 Ground lift','R87 1 balcony','R87 2 balcony','R87 3 balcony','R57 North access grill')) or
 o.get('role')=='lift-connection')
# Modify only source balcony polygons, retaining untouched east portions and metadata.
def clip90(poly,axis,value,less=True):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  ia=a[axis]<=value if less else a[axis]>=value;ib=b[axis]<=value if less else b[axis]>=value
  if ia:out.append(a)
  if ia!=ib:
   t=(value-a[axis])/(b[axis]-a[axis]);out.append([a[j]+t*(b[j]-a[j]) for j in [0,1]])
 return out
for o in list(objects):
 if o.get('role') in ['original-balcony','balcony-adjustment']:
  o['beforeSteel90']=copy.deepcopy(o['poly']);o['poly']=clip90(o['poly'],0,PX+5.825);changed90.append(o['name'])
  o['steel90SlabNotch']='Architectural slab notch; structural support/removal not designed'
 elif o['name']=='R57 Joined north deck to lift':
  o['beforeSteel90']=copy.deepcopy(o['poly']);o['poly']=clip90(o['poly'],0,PX+5.825);changed90.append(o['name'])
 elif o['name']=='R57 Main door to lift walking path':
  o['poly']=clip90(o['poly'],0,PX+5.825);changed90.append(o['name'])
# Import new geometry, not the proposal's display-only cropped house/deck duplicates.
imported90=[]
for p in proposal90['objects']:
 if p['role'] in ['house','balconies','ground','adjustment']:continue
 if p['name'].startswith(('1780x1500','800x2100')):continue # references replaced by main doors
 o=copy.deepcopy(p);o.update(name='R90 '+o['name'],kind='lift-steel',rot=o.get('rot',0),liftSteelRevision90=True,displayRole90=p['role'])
 o['mat']='steel90_'+p['role'];materials[o['mat']]=proposal90['materials'][p['role']]
 # Tall columns are divided at landing levels for floor-selection compatibility.
 if p['name'].startswith(('S1 trial','S2 trial','S3 trial','S4 trial')):
  for f,(a,b) in enumerate(zip(proposal90['floorLevels'],proposal90['floorLevels'][1:]+[proposal90['ringTop']])):
   q=copy.deepcopy(o);q['floor']=f;q['p'][1]=(a+b)/2;q['s'][1]=b-a;q['name']+=' | storey '+str(f);objects.append(q);imported90.append(q['name'])
 else:
  # Assign hardware to its actual vertical storey, rather than all to ground.
  yy=o['p'][1] if 'p' in o else sum(v[1] for v in o['vertices'])/len(o['vertices'])
  if o['role'] in ['bolts','plates','welds']:o['floor']=max(0,min(3,sum(yy>=v for v in proposal90['floorLevels'])-1))
  objects.append(o);imported90.append(o['name'])
# Connect retained source profiles to a full 1200 mm nominal L-shaped access landing.
for f,y in enumerate(proposal90['floorLevels']):
 if f==0:
  prism('R90 ground approach missing side strip',[[PX+5.425,PZ+11.137],[PX+5.825,PZ+11.137],[PX+5.825,PZ+12.337],[PX+5.425,PZ+12.337]],y-.15,.15,'steel90_connections',f,'lift-steel');objects[-1].update(role='connections',liftSteelRevision90=True,displayRole90='connections')
 if f:
  if f==3:
   prism('R90 terrace approach side infill',[[PX+5.545,PZ+11.137],[PX+5.825,PZ+11.137],[PX+5.825,PZ+12.337],[PX+5.545,PZ+12.337]],y-.15,.15,'steel90_connections',f,'lift-steel');objects[-1].update(role='connections',liftSteelRevision90=True,displayRole90='connections')
  # Fill shallow original west ends to the retained 1200 mm approach line.
  for o in [q for q in objects if q['floor']==f and q.get('role')=='original-balcony' and q['kind']=='slab']:
   original=o['poly'];front=original[-2:]
   if f==1:continue # existing gold widening fills the first floor
   x0=max(PX+4.625,min(v[0] for v in original));x1=min(PX+5.825,max(v[0] for v in original))
   z0=max(v[1] for v in original)
   if x1>x0 and PZ+12.337>z0:
    prism('R90 source-to-access infill',[[x0,z0],[x1,z0],[x1,PZ+12.337],[x0,PZ+12.337]],y-.15,.15,'steel90_connections',f,'lift-steel');objects[-1].update(role='connections',liftSteelRevision90=True,displayRole90='connections')
 # Nominal 800 mm threshold reference retained; actual lift doors, panel and frames.
 for zz in [11.927,12.727]:local('R90 lift door jamb',6.063,y+1.05,zz,.040,2.100,.025,'steel90_plates',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 for zz in [12.127,12.527]:local('R90 lift door leaf',6.064,y+1.05,zz,.018,2.100,.396,'steel90_bolts',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 local('R90 lift door header',6.064,y+2.125,12.327,.050,.050,.850,'steel90_plates',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 local('R90 lift call panel',5.795,y+1.10,12.897,.025,.18,.08,'steel90_plates',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
# Outer translucent lining represents enclosure coordination, not a certified fire system.
materials['steel90_lining']=[.65,.75,.78,.15]
for f,(a,b) in enumerate(zip(proposal90['floorLevels'],proposal90['floorLevels'][1:]+[14.67])):
 for n,x,z,w,d in [('west',7.855,12.327,.025,2.280),('north',6.825,13.497,2.060,.025),('south',6.825,11.157,2.060,.025)]:
  local('R90 '+n+' enclosure envelope / fire design TBD',x,(a+b)/2,z,w,b-a,d,'steel90_lining',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 local('R90 east north enclosure / fire design TBD',5.795,(a+b)/2,(12.727+13.467)/2,.025,b-a,.740,'steel90_lining',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 local('R90 east south enclosure / fire design TBD',5.795,(a+b)/2,(11.187+11.927)/2,.025,b-a,.740,'steel90_lining',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 local('R90 east door transom / fire design TBD',5.795,(a+2.1+b)/2,12.327,.025,b-a-2.1,.8,'steel90_lining',f,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
local('R90 lift overhead roof envelope',6.825,14.72,12.327,2.1,.10,2.38,'steel90_plates',3,'lift-steel');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
# Rebuild parking roof around the expanded frame, preserving extents, fall, cars/gates.
remove90(lambda o:o['kind']=='parking-canopy')
ra90,rb90=parking27['canopy']['xInterval'];ha90=PX+5.725;hb90=PX+7.925;hn90=PZ+13.567
patches90=[('east',ra90,ha90,roof_s),('north of lift',ha90,hb90,hn90),('west',hb90,rb90,roof_s)]
beam27('R90 Front clear-span beam',(ra90,roof_y(roof_n(ra90))-.12,roof_n(ra90)-.08),(rb90,roof_y(roof_n(rb90))-.12,roof_n(rb90)-.08),.14,.24)
for label,aa,bb,ss in patches90:
 beam27('R90 '+label+' rear/header beam',(aa,roof_y(ss)-.12,ss),(bb,roof_y(ss)-.12,ss),.14,.24)
 count=max(2,math.ceil((bb-aa)/.65)+1)
 for i in range(count):
  x=aa+(bb-aa)*i/(count-1);beam27('R90 '+label+' rafter',(x,roof_y(ss)-.08,ss),(x,roof_y(roof_n(x))-.08,roof_n(x)),.065,.14)
 count=math.ceil((bb-aa)/.25)
 for i in range(count):
  ta=aa+(bb-aa)*i/count;tb=aa+(bb-aa)*(i+1)/count;x=(ta+tb)/2;nn=min(roof_n(ta),roof_n(tb))
  beam27('R90 Waterproof parking substrate',(x,roof_y(ss),ss),(x,roof_y(nn),nn),tb-ta-.004,.035,'roof27')
  rows=math.ceil((nn-ss)/.32)
  for j in range(rows):
   sa=ss+(nn-ss)*j/rows;sb=ss+(nn-ss)*(j+1)/rows
   beam27('R90 Parking terracotta finish',(x,roof_y(sa)+.04,sa),(x,roof_y(sb)+.04,sb),tb-ta-.004,.04,'parkingClayLight48' if (i+3*j)%7==0 else 'parkingClay48')
# Preserve the previous perimeter support locations, adding no gate posts.
for x,z in [(veh_a-.10*front_cos,front_at(veh_a-.10*front_cos)-.15),(veh_b+.10*front_cos,front_at(veh_b+.10*front_cos)-.15),(rb90,roof_s+.08),(rb90,front_at(rb90)-.15),(ra90+.05,front_at(ra90+.05)-.15)]:
 top=roof_y(z)-.16;box('R90 Parking perimeter post',x,top/2,z,.1,top,.1,'trim',0,'parking-canopy')
beam27('R90 Parking front gutter',(ra90,roof_y(roof_n(ra90))-.03,roof_n(ra90)-.04),(rb90,roof_y(roof_n(rb90))-.03,roof_n(rb90)-.04),.12,.08,'roof27')
box('R90 Parking downpipe',rb90-.07,1.4,front_at(rb90)-.15,.055,2.75,.055,'roof27',0,'parking-canopy')
parking27['canopy'].update(shaftNotch={'siteBounds':[ha90,roof_s,hb90,hn90],'nominalGapToFrame':.100,'enclosureAndFlashing':'TBD'},patches=patches90,status='R90 rebuilt around enlarged steel shaft; north fall and extents retained')
# Site display opening in the pit, rather than a ground plane filling the hollow shell.
for o in list(objects):
 if o['name'].startswith('Villa 001 plot') and 'poly' in o:
  objects.remove(o);changed90.append(o['name']);poly=o['poly'];hole=[PX+5.575,PZ+10.937,PX+8.075,PZ+13.717]
  pp=[clip90(poly,0,hole[0]),clip90(poly,0,hole[2],False),clip90(clip90(clip90(poly,0,hole[0],False),0,hole[2]),1,hole[1]),clip90(clip90(clip90(poly,0,hole[0],False),0,hole[2]),1,hole[3],False)]
  for i,p in enumerate(pp):
   q=copy.deepcopy(o);q['poly']=p;q['name']+=' | R90 pit opening part '+str(i);objects.append(q)
# Guards follow retained balcony profiles with an opening onto the extended landing.
def guard90(f,label,a,b):
 y=proposal90['floorLevels'][f]
 for yy,hh in [(y+.04,.035),(y+1.08,.04)]:seg('R90 '+label+' guard rail',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),yy,hh,.04,'trim',f,'railing');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
 L=math.dist(a,b);N=math.ceil(L/.1)
 for i in range(N+1):
  t=i/N;local('R90 '+label+' guard vertical',a[0]+t*(b[0]-a[0]),y+.55,a[1]+t*(b[1]-a[1]),.016,1.0,.016,'trim',f,'railing');objects[-1].update(liftSteelRevision90=True,displayRole90='enclosure')
for f in [1,2,3]:
 p=metadata['balconyOutlineRevision87']['sourcePolygonsLocal'][f][0];start=p[-1];end=(4.625,12.337 if f==1 else p[-2][1])
 guard90(f,'source north', (start[0],12.337 if f==1 else start[1]),end)
 guard90(f,'source east',(p[0][0],11.137),(start[0],12.337 if f==1 else start[1]))
 guard90(f,'landing east',(4.625,end[1]),(4.625,13.447));guard90(f,'landing north',(4.625,13.447),(5.825,13.447))
# Ground retains the 1500 mm main-step opening. L-shaped guard goes around new access.
start90=(ne_end+1.500-PX,12.307)
guard90(0,'ground north',start90,(4.595,12.307));guard90(0,'ground landing east',(4.595,12.307),(4.595,13.447));guard90(0,'ground landing north',(4.595,13.447),(5.795,13.447))
# The bigger deck conflicts with unchanged car 1: show the review zone explicitly.
car90=next(o for o in objects if o['name']=='R27 Compact car 1 body')
cx90,cy90,cz90=car90['p'];cw90,ch90,cd90=car90['s'];deck90=[PX+4.625,PZ+12.337,PX+5.825,PZ+13.467]
overlap90=[max(cx90-cw90/2,deck90[0]),max(cz90-cd90/2,deck90[1]),min(cx90+cw90/2,deck90[2]),min(cz90+cd90/2,deck90[3])]
materials['steel90_clash']=[.95,.12,.10,.55]
prism('R90 Car 1 / ground landing clash — parking study pending',[[overlap90[0],overlap90[1]],[overlap90[2],overlap90[1]],[overlap90[2],overlap90[3]],[overlap90[0],overlap90[3]]],.65,.08,'steel90_clash',0,'coordination-clash')
rev90={'status':'applied architectural steel option; NOT FOR FABRICATION','ownerApproval':'Owner replied go ahead to enlarged footprint / taller shaft and disclosed northern Vastu uncertainty.','clearDimensionsMM':[1780,1500],'outerFrameMM':[2280,2000],'localSteelBounds':[5.825,11.187,7.825,13.467],'localFinishedClearBounds':[6.075,11.437,7.575,13.217],'doorCentreZ':12.327,'doorMM':[800,2100],'levels':proposal90['floorLevels'],'pitFloor':-.726,'overheadUnderside':14.370,'ringTop':14.670,'columns':'four independent new columns; existing P12 retained without assumed lift load','trialSections':'SHS200x200x8 / RHS300x150x8 / brace SHS75x75x5; all UNCALCULATED','hardware':'J1–J6 visible plates, bolt/nut/washer examples, pink weld locations; required specifications TBD','concrete':'hollow grey pit / shell / plinth pedestals; foundation and rebar not designed','modified':changed90,'removed':removed90,'parking':{'car1ClashSiteBounds':overlap90,'ownerStudyChoice':'Keep two cars; study bay 1 east of pedestrian gate','carPositions':'Owner explicitly kept the east-bay option as a study and instructed leaving car positions unchanged'},'limits':['Supplier OTIS vs owner KONE identity and GA must be reconciled.','Quote travel10500 vs model9546 mm requires supplier confirmation.','RCC foundation shell overlaps P12 zone; engineer must resolve existing footing / pit wall interface before excavation.','No rail bracket, hook/ISM, machine reaction design, fire certification, bolt/weld calculations or complete balcony load-path verification.','Parking swept path, gate operation, occupied access, guard and threshold detailing unverified.']}
metadata['liftSteelRevision90']=rev90
for key in ['liftRevision49','liftRevision58','liftRevision59','liftRevision51','houseBeamRevision89']:metadata[key]['supersededBySteel90']='See liftSteelRevision90; historical geometry/dimensions are no longer current.'
metadata['northDeckRevision57']['supersededBySteel90']='New north-return landing and revised guards; car1 access conflict marked'
metadata['revision']='90-owner-approved-steel-lift-and-RCC-pit-plinth'
metadata['notes'].insert(0,'Revision90: approved enlarged/taller steel-lift option applied. Four new independent columns, beam rings, external bracing, visible J1–J6 hardware and grey hollow RCC pit/plinth base. Finished-clear reference1780x1500, minimum4200 overhead,1350 pit; all members/connections UNCALCULATED. Old shaft frame/doors/connection bands replaced, original balconies notched at new shaft, gold first widening retained, new1200 nominal L access. Parking roof notch rebuilt preserving north fall/extents/cars/gates. Car1 ground access conflict marked; owner chose a separate east-bay parking study. Existing P12 footing/pit interface, supplier GA and complete structural/fire/access design remain unresolved. Explicit northern-mass Vastu exception approval recorded; traditional guidance is not scientific certification.')
