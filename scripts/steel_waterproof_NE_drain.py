"""Waterproof walking covers; NE roof fall and shared floor/roof rainwater riser."""
from pathlib import Path
import copy,json,struct,math,collections,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('waterproofCoverNEDrainRevision'):
 print('Waterproof covers / NE rainwater revision already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];bx,bz=D['buildingOrigin']
cat=D['liftSupportProcurement100']['catalog'];matidx={m['name']:i for i,m in enumerate(g['materials'])}
for id,title,color,spec in [('waterproof','Waterproof walking covers / finish','#738c85','Continuous supported substrate plus trafficable waterproof/slip-resistant finish; all thicknesses/falls/joints/load/threshold checks TBD'),('drainage','Shared NE rainwater riser / floor drains','#327eb1','Roof and ground/first/second/terrace branches to shared NE downpipe; diameters, falls, outlets, overflow/hydraulics/fixings TBD')]:
 cat.append({'id':id,'title':title,'color':color,'specification':spec,'status':'CONCEPT / SUPPLIER DESIGN REQUIRED','readyToOrder':False})
 rgba=[int(color[i:i+2],16)/255 for i in [1,3,5]]+[1];name='buy100_'+id;D['materials'][name]=rgba
 g['materials'].append({'name':name,'pbrMetallicRoughness':{'baseColorFactor':rgba,'metallicFactor':0,'roughnessFactor':.8},'doubleSided':True});matidx[name]=len(g['materials'])-1
objects=[];nodes=[]
boxMesh=next(n['mesh'] for o,n in zip(D['objects'],g['nodes']) if o['kind']=='existing-house-beam')
def shape_node(o,n,verts,faces):
 global binary
 o.pop('p',None);o.pop('s',None);o.pop('quat',None);o.update(vertices=verts,faces=faces)
 off=len(binary);pb=struct.pack('<'+'f'*(3*len(verts)),*[x for v in verts for x in v]);binary+=pb
 g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(pb),'target':34962});pv=len(g['bufferViews'])-1
 g['accessors'].append({'bufferView':pv,'componentType':5126,'count':len(verts),'type':'VEC3','min':[min(v[a] for v in verts) for a in range(3)],'max':[max(v[a] for v in verts) for a in range(3)]});pa=len(g['accessors'])-1
 idx=[]
 for f in faces:
  for i in range(1,len(f)-1):idx.extend([f[0],f[i],f[i+1]])
 off=len(binary);ib=struct.pack('<'+'H'*len(idx),*idx);binary+=ib;binary+=b'\0'*((-len(binary))%4)
 g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(ib),'target':34963});iv=len(g['bufferViews'])-1
 g['accessors'].append({'bufferView':iv,'componentType':5123,'count':len(idx),'type':'SCALAR'});ia=len(g['accessors'])-1
 g['meshes'].append({'primitives':[{'attributes':{'POSITION':pa},'indices':ia,'material':matidx[o['mat']]}]})
 n.clear();n.update(name=o['name'],mesh=len(g['meshes'])-1,extras={'floor':o['floor'],'orderApproved':False})
 g['buffers'][0]['byteLength']=len(binary)
def roof(x,z):return 15.55+.10*(x-7.95)-.10*(z-10.85)
qx=[math.sin(math.atan(.1)/2),0,0,math.cos(math.atan(.1)/2)]
qz=[0,0,math.sin(math.atan(.1)/2),math.cos(math.atan(.1)/2)]
def apply_box(o,n):
 n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o.get('quat'):n['rotation']=o['quat']
 else:n.pop('rotation',None)
for o,n in zip(D['objects'],g['nodes']):
 if o['name'].startswith('Rainwater downpipe reservation'):continue
 o=copy.deepcopy(o);n=copy.deepcopy(n);name=o['name'];c=o.get('procurementCategory100')
 if c in ['roofsteel','roofpuf','weather'] and 'p' in o:
  x,y,z=o['p'];x-=bx;z-=bz
  if 'secondary RHS post' in name:
   hi=roof(x,z)-.10;o['p'][1]=(14.67+hi)/2;o['s'][1]=hi-14.67
  elif 'column bracket' in name:pass
  elif c=='roofpuf':
   xa,xb=x-o['s'][0]/2,x+o['s'][0]/2;za,zb_=10.85,13.65
   pp=[(xa,za),(xb,za),(xb,zb_),(xa,zb_)]
   vv=[[bx+xx,roof(xx,zz)+dy,bz+zz] for dy in [0,.06] for xx,zz in pp]
   shape_node(o,n,vv,[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]])
   o['name']='NE-falling PUF roof panel — independent roof only';n['name']=o['name']
  elif 'sloping RHS edge' in name:o['p'][1]=roof(x,z)-.05
  elif 'cross-purlin' in name:o['p'][1]=roof(x,z)-.05;o['quat']=qz;o['s'][0]=2.3*math.sqrt(1.01)
  elif 'side flashing' in name:o['p'][1]=roof(x,z)+.01
  elif 'end flashing' in name:o['p'][1]=roof(x,z)+.04;o['quat']=qz;o['s'][0]=2.3*math.sqrt(1.01)
  elif 'drip edge' in name:
   zz=10.85 if z<12 else 13.65;o['p'][1]=roof(x,zz)-.01;o['quat']=qz;o['s'][0]=2.3*math.sqrt(1.01)
  elif 'side-lap sealing' in name:o['p'][1]=roof(x,z)+.06
  elif 'low-edge gutter' in name:
   o['p'][1]=roof(x,13.65)-.045;o['quat']=qz;o['s'][0]=2.3*math.sqrt(1.01)
   o['name']='North roof gutter falling EAST to NE outlet';n['name']=o['name']
  if 'p' in o:apply_box(o,n)
 if o['kind']=='sloped-cementboard-fascia':
  for v in o['vertices']:
   if v[1]>14.67+1e-6:v[1]=roof(v[0]-bx,v[2]-bz)-.015
  shape_node(o,n,o['vertices'],o['faces'])
 if c=='cladframe' and name.startswith('Upper cladding secondary'):
  x,y,z=o['p'];x-=bx;z-=bz
  if 'vertical' in name:
   hi=roof(x,z)-.045;o['p'][1]=(14.67+hi)/2;o['s'][1]=hi-14.67
  elif 'sloped' in name:o['p'][1]=roof(x,z)-.045
  elif 'end rail' in name:o['p'][1]=roof(x,z)-.045;o['quat']=qz;o['s'][0]=2.06*math.sqrt(1.01)
  apply_box(o,n)
 objects.append(o);nodes.append(n)
def box(name,p,s,f,category='drainage',quat=None,note='Drainage visual reservation only; dimensions, gradients, sealing, supports and hydraulic sizing TBD.'):
 o={'name':name,'p':[bx+p[0],p[1],bz+p[2]],'s':s,'rot':0,'floor':f,'role':'lift','kind':'waterproof-drainage-concept','mat':'buy100_'+category,'liftAssembly100':True,'procurementCategory100':category,'procurementSpec100':note,'procurementStatus100':'CONCEPT ONLY — SUPPLIER / ENGINEER DESIGN REQUIRED','note':note}
 if quat:o['quat']=quat
 mesh=copy.deepcopy(g['meshes'][boxMesh])
 for p_ in mesh['primitives']:p_['material']=matidx[o['mat']]
 g['meshes'].append(mesh);objects.append(o);n={'name':name,'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':s,'extras':{'floor':f,'orderApproved':False}}
 if quat:n['rotation']=quat
 nodes.append(n)
def pipe(name,a,b,f,diam=.075):
 dx,dy,dz=[b[i]-a[i] for i in range(3)];L=math.sqrt(dx*dx+dy*dy+dz*dz);v=[dx/L,dy/L,dz/L]
 # Quaternion from local Y to pipe direction.
 q=[v[2],0,-v[0],1+v[1]];ql=math.sqrt(sum(x*x for x in q));q=([1,0,0,0] if ql<1e-8 else [x/ql for x in q])
 box(name,[(a[i]+b[i])/2 for i in range(3)],[diam,L,diam],f,quat=q)
# Walking covers use exactly the inherited grating footprints (never original slabs).
src=json.loads((R/'revisions/rcc-steel-options-before-full-assembly-update/lift-p12-reuse-study/p12-reuse-model.json').read_text())
coverCount=0
for old in src['objects']:
 if old.get('role') not in ['connections','adjustment'] or old['floor']==0 or 'J6' in old['name']:continue
 f=old['floor'];ff=[.624,3.87,7.02,10.17][f]
 if 'poly' in old:pp=[[x-bx,z-bz] for x,z in old['poly']]
 else:
  x,_,z=old['p'];w,_,dep=old['s'];pp=[[x-bx-w/2,z-bz-dep/2],[x-bx+w/2,z-bz-dep/2],[x-bx+w/2,z-bz+dep/2],[x-bx-w/2,z-bz+dep/2]]
 lowx,northz=(.52,12.337) if f==1 else (4.625,13.467)
 # Common plane within each floor keeps threshold/landing/infill seams continuous.
 # Shallow falls to NE, 1% each axis. 6 mm is a render envelope, not a specification.
 yy=lambda x,z:ff+.006+.01*(x-lowx)+.01*(northz-z)
 vv=[[bx+x,(ff if bottom else yy(x,z)),bz+z] for bottom in [True,False] for x,z in pp];N=len(pp)
 faces=[list(reversed(range(N))),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 o={'name':'Waterproof trafficable cover OVER grating — '+old['name'],'vertices':vv,'faces':faces,'rot':0,'floor':f,'role':'lift','kind':'waterproof-cover','mat':'buy100_waterproof','liftAssembly100':True,'procurementCategory100':'waterproof','procurementSpec100':'Continuous supported tray/substrate + trafficable waterproof/slip-resistant finish; thickness/attachment/fire/load/fall/threshold/joints TBD','procurementStatus100':'VISUAL COVER ONLY — SYSTEM DESIGN REQUIRED','note':'Grating/subframe remains underneath.1% east +1% north visual falls. Not a loose membrane over open bars.Minimum6 mm skin plus fall-forming support envelope is a rendering assumption, not a construction specification. Check additional loads, ponding, thresholds and support deflection.'}
 n={};shape_node(o,n,vv,faces);objects.append(o);nodes.append(n);coverCount+=1
# Main NE riser segmented only for floor visibility; all segments form one continuous pipe.
px,pz=5.575,13.80;pipeTop=roof(5.65,13.65)-.10
cuts=[.12,3.15,6.30,9.45,pipeTop]
for f,(lo,hi) in enumerate(zip(cuts,cuts[1:])):
 box('NE shared rainwater downpipe — continuous to ground',[px,(lo+hi)/2,pz],[.10,hi-lo,.10],f)
 box('Downpipe stand-off / steel support reservation',[px+.08,(lo+hi)/2,pz],[.10,.06,.10],f,note='Pipe clamp/stand-off reservation; fix to designed steel/plinth support, not nonstructural cement board. Fixing design TBD.')
box('NE roof outlet / hopper — gutter to shared downpipe',[px,pipeTop+.01,13.75],[.20,.18,.18],3)
pipe('NE roof gutter outlet connection to hopper',[5.65,pipeTop+.04,13.725],[px,pipeTop+.01,13.75],3)
# Separate branches at GF, first, second and terrace, clear below north ring underside.
for f,ff in enumerate([.624,3.87,7.02,10.17]):
 edge=13.717 if f==0 else 13.467;gx=4.45 if f==0 else 4.625;gz=edge+.05
 box('Floor '+str(f)+' sealed edge collector / drain — to NE riser',[(gx+5.825)/2,ff-.025,gz],[5.825-gx,.05,.06],f,note='Sealed surface edge collection / scupper reservation. Ground plinth grading and each cover fall to collection must be detailed; overflow and upstands TBD.')
 pipe('Floor '+str(f)+' drain outlet drop',[gx,ff-.025,gz],[gx,ff-.28,gz],f)
 yj=ff-.28-.02*(px-gx)
 pipe('Floor '+str(f)+' branch drain — below frame to shared riser',[gx,ff-.28,gz],[px,yj,gz],f)
 pipe('Floor '+str(f)+' branch connection to NE downpipe',[px,yj,gz],[px,yj-.02*(pz-gz),pz],f)
 box('Floor '+str(f)+' sealed drain-to-riser junction',[px,yj-.02*(pz-gz),pz],[.12,.12,.12],f)
# The first-floor long widening has its own collector; connected to the SAME floor1 branch/riser.
ff=3.87
box('First-floor widening waterproof edge collector',[2.5725,ff-.025,12.367],[4.105,.05,.06],1)
pipe('First-floor widening scupper outlet',[.52,ff-.025,12.367],[.40,ff-.045,12.367],1)
pipe('First-floor widening drain drop — outside B1',[.40,ff-.045,12.367],[.40,ff-.52,12.367],1)
pipe('First-floor widening drain branch to NE shared riser',[.40,ff-.52,12.367],[px,ff-.52-.02*(px-.40),12.367],1)
pipe('First-floor widening branch continuation to NE riser',[px,ff-.52-.02*(px-.40),12.367],[px,ff-.52-.02*(px-.40)-.02*(pz-12.367),pz],1)
box('Ground rainwater cleanout / stormwater connection reservation',[px,.12,pz],[.15,.18,.15],0,note='Connect to designed stormwater system/catchpit, not open discharge onto deck, parking or lift pit. Cleanout/overflow/backflow/rainfall hydraulic sizing TBD.')
counts=collections.Counter(o.get('procurementCategory100') for o in objects)
for c in cat:c['modeledObjectCount']=counts[c['id']]
t=D['mainSteelTakeoff101'];t['pendingMainItems'].extend([{'category':id,'section':'TBD','weightKg':None,'reason':'Added system not included in existing candidate steel subtotal'} for id in ['waterproof','drainage']])
D['cementBoardIndependentRoofRevision'].update(roofSlope='NORTH-EAST compound fall:10% north +10% east, provisional product-specific geometry',roofSurfaceLowMM=round(roof(5.65,13.65)*1000),roofSurfaceHighMM=15550)
D['waterproofCoverNEDrainRevision']={'covers':coverCount,'upperFloors':[1,2,3],'coverSystem':'Continuous supported substrate/tray + trafficable waterproof/slip-resistant finish over retained grating',
 'coverFalls':'1% north +1% east visual gradients; threshold/build-up/load/ponding checks and joints TBD',
 'roofFalls':'10% north +10% east provisional; PUF rib/joint orientation and manufacturer slope confirmation required',
 'lowRoofCornerLocal':[5.65,13.65],'sharedRiserLocal':[px,pz],'riserBottomMM':120,'riserTopMM':round(pipeTop*1000),
 'connectedFloors':[0,1,2,3],'firstFloorWideningDrain':True,'outlet':'Ground stormwater connection reservation; no discharge onto deck/parking/pit',
 'roofLiftSeparation':'Dedicated lift-only beam, roof-only frame and independent steel provisions retained',
 'vastu':'Approved northern lift/deck arrangement retained; NE water direction reviewed, no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')));(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
with (O/'procurement-catalog.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Category','Description','Graphic objects','Specification','Ready to order'])
 for c in cat:w.writerow([c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'])
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Waterproof covers / NE rainwater — latest\n'+json.dumps(D['waterproofCoverNEDrainRevision'],indent=2)+'\nEarlier NORTH-only roof fall and terrace-terminating rainwater pipe descriptions superseded. Added covers/drains excluded from candidate takeoff.\n')
print(json.dumps({'objects':len(objects),'covers':coverCount,'roofLowMM':round(roof(5.65,13.65)*1000),'roofHighMM':15550,'riserTop':pipeTop,'connectedFloors':[0,1,2,3]}))
