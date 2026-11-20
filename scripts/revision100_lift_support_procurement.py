"""Apply authorized support/reused concepts; procurement colors distinguish uncalculated reservations."""
import csv
study100=json.loads((ROOT/'revisions/revision-100-before-support-model/reused-concept.json').read_text())
support100=json.loads((ROOT/'output/balcony-grating-support-concept/support-concept.json').read_text())
removed100=[o['name'] for o in objects if o.get('liftSteelRevision90') or o.get('role')=='balcony-adjustment']
objects[:]=[o for o in objects if not o.get('liftSteelRevision90') and o.get('role')!='balcony-adjustment']
# Frozen reused concept source keeps regeneration independent of later extraction.
for source in study100['objects']:
 if source.get('liftSteelRevision90') or source.get('kind')=='p12-reuse-study':
  if source.get('role')=='connections':continue # replace old solid decks / J6 with actual proposed frame and grating
  q=copy.deepcopy(source);q['mat']=source.get('sourceMat','steel90_'+source['role'])
  q.pop('sourceIndex',None);q['liftAssembly100']=True;objects.append(q)
# Existing house context stays RCC grey; first-floor old gold solid is replaced by grating.
materials['existingRCC100']=[.58,.60,.62,1]
for o in objects:
 if o['name'] in ['R26 Solid main entrance landing','R57 Joined north deck to lift'] or o.get('role') in ['original-balcony','house-beam'] or (o['kind']=='pillar' and o['name'].startswith(('P11 •','P12 •'))):
  o['mat']='existingRCC100';o['liftContext100']=True
catalog100=[]
def category100(id,title,color,spec,status='UNCALCULATED — verify before ordering'):
 h=color.lstrip('#');rgba=[int(h[i:i+2],16)/255 for i in [0,2,4]]+[1]
 materials['buy100_'+id]=rgba;catalog100.append({'id':id,'title':title,'color':color,'specification':spec,'status':status,'readyToOrder':False})
for row in [
 ('columns','Lift SHS columns','#1976d2','SHS 200 × 200 × 8 mm — inherited visual assumption'),
 ('rings','Lift ring / side beams','#1b8a5a','RHS 300 × 150 × 8 mm — inherited visual assumption'),
 ('braces','Lift bracing','#df7d19','SHS 75 × 75 × 5 mm — inherited visual assumption'),
 ('arms','Balcony arms / landing outriggers','#17546c','Section and wall thickness TBD; 100 × 150 mm visual envelope'),
 ('rails','Grating edge / threshold rails','#84a52c','Section and wall thickness TBD; 80 × 100 mm visual envelope'),
 ('b1','First-floor B1 support beam','#9655b6','Section / wall thickness TBD; 150 × 200 mm visual envelope'),
 ('posts','Canopy-post bearing reservations','#d678a5','Actual centres / count / section / footing TBD; guides only'),
 ('grating','Galvanized open steel grating','#edba20','Bar section / aperture / panel cuts TBD; 40 mm visual depth'),
 ('transition','Flush transition covers','#d23764','Width / thickness / bearing / movement gap TBD'),
 ('baseplate','Lift base plates','#7b5145','300 × 300 × 20 mm — inherited visual example; design TBD'),
 ('plate16','Lift end / splice / gusset plates','#a58e4b','16 mm visual example; shape / thickness / steel grade TBD'),
 ('rccplate','Steel-to-RCC bearing / seat plates','#677eaa','Plate / stiffener / grout / anchors TBD'),
 ('bolt','Structural bolt graphics','#a34727','M20 visual examples; actual sizes / count / grade TBD'),
 ('nut','Nut graphics','#654ab0','Match engineered bolt diameter / grade; M20 graphic only'),
 ('washer','Washer graphics','#51a2bf','Match engineered bolt / nut assembly; graphic only'),
 ('anchor','Concrete anchor markers','#c73428','System / diameter / count / embedment / edge distances TBD'),
 ('welding','Weld-location markers','#323d49','Welds / consumables / procedure / inspection TBD'),
 ('guards','Walkway guards / rails','#277b8c','Post / rail / infill / fixings / finish TBD'),
 ('enclosure','Shaft enclosure / cap','#68c5c8','Cladding / fire performance / frame / fixings TBD'),
 ('liftpackage','Lift doors / equipment package','#577caa','1780 × 1500 mm clear; doors 800 × 2100 mm; supplier GA pending'),
 ('newrcc','New RCC pit / plinth base','#95907d','Pit 1350 mm below landing; concrete / reinforcement / foundation TBD'),
 ('groundbase','Ground frame RCC bearings','#be9474','Bearing / base extents / rebar / pit-footing interface TBD'),
]:category100(*row)
lookup100={c['id']:c for c in catalog100}
def assign100(o,id):
 o['mat']='buy100_'+id;o['procurementCategory100']=id;o['procurementSpec100']=lookup100[id]['specification'];o['procurementStatus100']=lookup100[id]['status'];o['liftAssembly100']=True
for o in objects:
 if not o.get('liftAssembly100'):continue
 n=o['name'].lower();role=o.get('role');id='rings'
 if role=='lift':id='columns' if any(w in n for w in ['column','segment','extension on','trial shs 200']) else 'rings'
 elif role=='bracing':id='braces'
 elif role=='concrete':id='newrcc'
 elif role=='plates':id='baseplate' if 'j1' in n else ('rccplate' if any(w in n for w in ['j7','j8','p12 terrace']) else 'plate16')
 elif role=='welds':id='welding'
 elif role=='bolts':id='anchor' if 'anchor' in n else ('washer' if 'washer' in n else ('nut' if 'nut' in n else 'bolt'))
 elif role=='enclosure':id='guards' if any(w in n for w in ['guard','grill','handrail']) else ('liftpackage' if any(w in n for w in ['door','cabin','threshold','call panel']) else 'enclosure')
 assign100(o,id)
# Structural rectangular visual reservations, not required RHS specifications.
def supportbox100(name,x,y,z,w,h,d,f,id):
 box(name,PX+x,y,PZ+z,w,h,d,'buy100_'+id,f,'lift-support-concept');assign100(objects[-1],id);objects[-1]['supportRevision100']=True
levels100=[.624,3.87,7.02,10.17]
def beam100(name,a,b,y,w,h,f,id):
 dx,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dz)
 supportbox100(name,(a[0]+b[0])/2,y,(a[1]+b[1])/2,w,h,L,f,id);objects[-1]['rot']=math.atan2(dx,dz);objects[-1]['memberEnds100']=[a,b]
for floor in support100['floors']:
 f=floor['floor'];ff=levels100[f]
 for mm in floor['members']:
  idm=mm['id'];a,b=copy.deepcopy(mm['localPlanEnds']);
  if idm=='T1':a[0]=b[0]=6.035 # keep rail east face outside finished-clear X6.075
  id='b1' if idm=='B1' else ('arms' if idm.startswith(('A','O','J')) else 'rails')
  low=idm.startswith('A') or idm=='B1';y=ff-.32 if low else ff-.09
  beam100('R100 '+str(f)+' '+idm+' | '+lookup100[id]['title'],a,b,y,.15 if id=='b1' else (.10 if id=='arms' else .08),.20 if id=='b1' else (.15 if id=='arms' else .10),f,id)
  if idm.startswith('A'):
   x=a[0]
   # Risers outside existing slab, at new inner/outer edge rails.
   if f==1:zi=12.197704+(11.77761839272338-12.197704)*(x-.52)/(5.825-.52)
   elif f==2:zi=12.23428 if x<5.545 else 11.7466
   else:zi=12.205 if x<5.545 else 11.137
   for z in [zi+.025,12.337]:supportbox100('R100 '+str(f)+' '+idm+' riser / connection TBD',x,ff-.1925,z,.08,.105,.08,f,'rails')
  # Ground bearing envelopes follow frame edges only, not foundation specifications.
  if f==0 and idm in ['L1','L2']:
   beam100('R100 ground RCC bearing reservation / design TBD',a,b,ff-.23,.15,.18,0,'groundbase')
 # Illustrative canopy post reservations on owner-confirmed support line; NOT actual positions.
 if f==1:
  for x in [1.10,4.25]:
   supportbox100('R100 indicative canopy-post bearing zone | actual position / section TBD',x,(ff-.42)/2,12.337,.10,ff-.42,.10,0,'posts');objects[-1]['diagramGuideOnly100']=True
# Open bar representation clipped to each footprint. Texture spacing is not a selected grating product.
def cut_poly100(o):
 if 'poly' in o:return [[x-PX,z-PZ] for x,z in o['poly']]
 x,y,z=o['p'];w,h,d=o['s'];return [[x-PX-w/2,z-PZ-d/2],[x-PX+w/2,z-PZ-d/2],[x-PX+w/2,z-PZ+d/2],[x-PX-w/2,z-PZ+d/2]]
def intervals100(pp,axis,t):
 vv=[]
 for a,b in zip(pp,pp[1:]+pp[:1]):
  if (a[axis]<=t<b[axis]) or (b[axis]<=t<a[axis]):vv.append(a[1-axis]+(b[1-axis]-a[1-axis])*(t-a[axis])/(b[axis]-a[axis]))
 vv.sort();return list(zip(vv[::2],vv[1::2]))
for source in study100['objects']:
 if source.get('role') not in ['connections','adjustment'] or 'J6' in source['name']:continue
 f=source['floor'];pp=cut_poly100(source);ff=levels100[f]
 # Narrow transition threshold also stays separately carried; no equipment intrusion.
 for axis,step,width,h in [(0,.075,.005,.04),(1,.200,.005,.015)]:
  lo=min(p[axis] for p in pp);hi=max(p[axis] for p in pp);v=lo+.012
  while v<hi-.004:
   for a,b in intervals100(pp,axis,v):
    if b-a<.012:continue
    ends=([v,a],[v,b]) if axis==0 else ([a,v],[b,v])
    beam100('R100 '+str(f)+' open grating | '+source['name'],*ends,ff-h/2,width,h,f,'grating')
   v+=step
 # Cut panel banding, also non-product-specific.
 for a,b in zip(pp,pp[1:]+pp[:1]):
  dx,dz=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dz);nx,nz=-dz/L,dx/L;cx=sum(p[0] for p in pp)/len(pp);cz=sum(p[1] for p in pp)/len(pp)
  if nx*(cx-(a[0]+b[0])/2)+nz*(cz-(a[1]+b[1])/2)<0:nx,nz=-nx,-nz
  aa=[a[0]+.003*nx,a[1]+.003*nz];bb=[b[0]+.003*nx,b[1]+.003*nz]
  beam100('R100 '+str(f)+' cut grating panel edge band',aa,bb,ff-.02,.006,.04,f,'grating')
# Transition covers at original/new interfaces from approved concept edge-rail paths.
for floor in support100['floors']:
 f=floor['floor'];ff=levels100[f]
 for mm in floor['members']:
  if mm['id'].startswith('I'):beam100('R100 '+str(f)+' flush transition cover | movement gap / thickness TBD',*mm['localPlanEnds'],ff-.004,.070,.008,f,'transition')
# Procurement rows represent model categories; quantities are geometry references, not order takeoff.
for c in catalog100:
 c['modeledObjectCount']=sum(o.get('procurementCategory100')==c['id'] for o in objects)
 c['quantityStatus']='Graphic object count only; not purchase quantity / bolt count / fabrication takeoff'
metadata['liftSteelRevision90'].update(status='Superseded by R100 applied reused/support coordination concept; not for fabrication',columns='S1 segmented on existing RCC beam line; S2 / S3; existing P12 plus upper extension; no S4',outerFrameMM=[2545,2000],localSteelBounds=[5.825,10.922,7.825,13.467])
metadata['revision']=100
metadata['liftSupportProcurement100']={'status':'Owner-authorized model integration; structural feasibility and product specifications NOT VERIFIED','catalog':catalog100,'appliedSupportConceptRevision':99,'appliedReusedShaft':'R94/R95 conditional S1 segmented on RCC beam / P12 reuse; no S4','localFinishedClearBounds':[6.075,11.437,7.575,13.217],'clearMM':[1780,1500],'removed':removed100,'canopyPostPositions':'Guide reservations at diagram positions only; no relocation of modeled parking-perimeter posts. Actual centres / count unknown.','scope':'Complete lift and balcony assembly only; other villa materials unchanged','readyForProcurement':False,'vastu':'Previously approved lift/balcony/canopy footprint and directions retained; no new exception identified. Traditional guidance is not structural evidence.'}
metadata['notes'].insert(0,'R100: authorized integration of conditional reused lift and R99 grating support concepts. Lift/balcony assembly colored by procurement category, existing RCC grey. Required sizes remain uncalculated; inherited dimensions and new visual envelopes explicitly labeled. No purchase/fabrication schedule approval. Actual canopy posts / house RCC capacities / combined lift loads unverified; parking positions unchanged.')
(ROOT/'output/lift-procurement-model/procurement-catalog.json').write_text(json.dumps(catalog100,indent=2))
with (ROOT/'output/lift-procurement-model/procurement-catalog.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Category','Color','Specification / model reference','Status','Ready to order','Graphic object count (NOT order quantity)'])
 for c in catalog100:w.writerow([c['title'],c['color'],c['specification'],c['status'],False,c['modeledObjectCount']])
