"""Uniform ground plinth: north aligned with shaft plinth, south with deck."""
from pathlib import Path
import json,copy,struct,collections,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('uniformPlinthRevision'):
 print('Uniform plinth already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:]
deck=next(o for o in D['objects'] if o['name'].startswith('R57 Ground deck'))
wall=next(o for o in D['objects'] if 'RCC north pit wall to plinth' in o['name'])
south=min(v[1] for v in deck['poly']);north=wall['p'][2]+wall['s'][2]/2
east=8.015-.175;west=9.215;top=deck['y']+deck['h']
objects=[];nodes=[]
for o,n in zip(D['objects'],g['nodes']):
 if o['name'].startswith(('S4 proposed RCC plinth pedestal','Solid ground plinth approach','Solid full-width ground landing south extension')):continue
 o=copy.deepcopy(o);n=copy.deepcopy(n)
 if o['name'].startswith('Solid ground plinth landing'):
  o['name']='Uniform solid ground plinth / landing — west plinth and south deck aligned'
  o['p']=[(east+west)/2,top/2,(south+north)/2];o['s']=[west-east,top,north-south]
  o['note']='Continuous plinth envelope incorporating S4 bearing zone, no separate projecting pedestal. North outer face aligns with shaft plinth; south face aligns with deck. Top+624 mm. Actual concrete build-up, reinforcement, anchorage and foundations TBD.'
  n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o['name'].startswith('R57 Ground deck'):
  oldmin=min(v[0] for v in o['poly']);oldmax=max(v[0] for v in o['poly']);factor=(east-oldmin)/(oldmax-oldmin)
  for v in o['poly']:
   if abs(v[0]-oldmax)<1e-8:v[0]=east
  oldscale=n.get('scale',[1,1,1]);oldt=n.get('translation',[0,0,0]);n['scale']=[oldscale[0]*factor,oldscale[1],oldscale[2]];n['translation']=[oldmin+(oldt[0]-oldmin)*factor,oldt[1],oldt[2]]
  o['name']='R57 Ground deck — flush join to uniform lift plinth';n['name']=o['name']
  o['note']='Outer deck/landing union retained; deck partition meets uniform plinth without overlapping coplanar surfaces. Existing deck south edge/top retained.'
 if 'RCC ' in o['name'] and 'pit wall to plinth' in o['name']:
  bottom=o['p'][1]-o['s'][1]/2;o['s'][1]=top-bottom;o['p'][1]=(top+bottom)/2
  o['note']='Plinth top coordinated at deck+624 mm; inherited pit/footing geometry below unchanged. Reinforcement, bearing and waterproofing TBD.'
  n.update(translation=o['p'],scale=o['s'])
 # Keep exposed north/east guards on the continuous perimeter, with deck access open.
 if o['name'].startswith('R90 ground landing east guard'):
  start=17.00593431309904;end=north-.02;o['p'][0]=east+.02
  if 'rail' in o['name']:o['p'][2]=(start+end)/2;o['s'][0]=end-start
  else:
   oldstart=16.97593431309904;oldend=18.11593431309904
   o['p'][2]=start+(o['p'][2]-oldstart)/(oldend-oldstart)*(end-start)
  n.update(translation=o['p'],scale=o['s'])
 if o['name'].startswith('R90 ground landing north guard'):
  o['p'][2]=north-.02
  if 'rail' in o['name']:o['p'][0]=(east+.02+west-.02)/2;o['s'][0]=west-east-.04
  else:o['p'][0]=east+.02+(o['p'][0]-7.985)/1.2*(west-east-.04)
  n.update(translation=o['p'],scale=o['s'])
 if o['name'].startswith('S4 NEW EAST') and o['floor']==0:
  o['name']='S4 NEW EAST pillar — proposed base anchorage on continuous RCC plinth'
  o['note']='S2/S3-aligned axis/base level; S4 anchored to continuous plinth bearing zone, no isolated projecting pad. Anchor/base plate/reinforcement/foundation design TBD; terrace termination retained.'
  n['name']=o['name']
 if o.get('s4PlinthAnchorage'):
  o['note']='Proposed S4 anchorage on continuous plinth, not a separate pedestal; graphic sizes/edge distances/embedment are unverified and require engineering.'
 objects.append(o);nodes.append(n)
counts=collections.Counter(o.get('procurementCategory100') for o in objects);cat=D['liftSupportProcurement100']['catalog']
for c in cat:c['modeledObjectCount']=counts[c['id']]
D['uniformPlinthRevision']={'continuousLandingBounds':[east,south,west,north],'topMM':round(top*1000),
 'northAlignedWith':'Outer north face of western shaft plinth','southAlignedWith':'Existing ground deck south edge',
 'S4Bearing':'Integrated continuous plinth; separate 350 mm projecting pedestal removed',
 'depthMM':round((north-south)*1000,1),'constructionStatus':'Coordination envelope only; reinforcement, anchors, support/build-up and foundation TBD',
 'vastu':'Approved northern lift/deck arrangement retained; no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
with (O/'procurement-catalog.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Category','Description','Graphic objects','Specification','Ready to order'])
 for c in cat:w.writerow([c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'])
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Uniform plinth — latest\n'+json.dumps(D['uniformPlinthRevision'],indent=2)+'\nPrevious separate S4 pedestal and 2495 mm landing-depth descriptions superseded by alignment with western plinth / southern deck edges.\n')
print(json.dumps({'objects':len(objects),'uniformPlinth':D['uniformPlinthRevision']}))
