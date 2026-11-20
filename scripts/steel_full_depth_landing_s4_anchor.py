"""Clean ground landing, match shaft frame depth and show S4 plinth anchorage concept."""
from pathlib import Path
import copy,json,struct,collections,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('fullDepthLandingS4AnchorRevision'):
 print('Full-depth landing / S4 anchorage already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];bx,bz=D['buildingOrigin']
s2=next(o for o in D['objects'] if 'S2 trial' in o['name'] and o['floor']==0)
south=11.022-.075;north=s2['p'][2]-bz+s2['s'][2]/2
objects=[];nodes=[];templates=[];removed=[]
for o,n in zip(D['objects'],g['nodes']):
 if o['floor']==0 and o['name'].startswith('R90 J1 S2'):templates.append((copy.deepcopy(o),copy.deepcopy(n)))
 if o['floor']==0 and (o.get('procurementCategory100')=='transition' or o['name'].startswith(('Solid ground approach south strip',))):
  removed.append(o);continue
 o=copy.deepcopy(o);n=copy.deepcopy(n)
 if o['name'].startswith('Solid ground plinth landing'):
  o['p'][2]=bz+(12.337+north)/2;o['s'][2]=north-12.337
  o['name']='Solid ground plinth landing — full shaft-frame depth to S4'
  o['note']='Full north–south depth matches shaft structural outer faces, 2495 mm; top+624 mm and visual depth624 mm retained. Concrete build-up, support, joint and drainage TBD.'
  n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o['name'].startswith('S4 NEW EAST') and o['floor']==0:
  top=o['p'][1]+o['s'][1]/2;oldbottom=o['p'][1]-o['s'][1]/2
  bottom=s2['p'][1]-s2['s'][1]/2;shortened=bottom-oldbottom
  o['p'][1]=(top+bottom)/2;o['s'][1]=top-bottom
  o['name']='S4 NEW EAST landing-corner pillar — base-plate anchorage to proposed RCC plinth pedestal'
  o['note']='Aligned with S2/S3 north axis; base level+624 mm matches S2/S3. Proposed base plate/grout/anchors on RCC plinth pedestal; all sizes/grade/edge distance/embedment/foundation TBD. Stops at terrace.'
  n.update(name=o['name'],translation=o['p'],scale=o['s'])
 if o['floor']==0 and o['name'].startswith('R90 ground landing north guard'):
  o['p'][2]=bz+north-.020;n.update(translation=o['p'])
 objects.append(o);nodes.append(n)
# Same base connection graphics as S2, moved exactly 1300 mm east to S4.
for o,n in templates:
 dx=-1.3;o['name']=o['name'].replace('J1 S2','J1 S4 PROPOSED')
 if 'p' in o:
  o['p'][0]+=dx;n['translation']=o['p']
 elif 'vertices' in o:
  for v in o['vertices']:v[0]+=dx
  n['translation']=[dx,0,0] # Original polygon mesh has baked world positions.
 o['note']='S4 plinth anchorage visual reference matching S2/S3 only. Plate, anchor count/size/embedment, grout, welds and RCC pedestal/foundation NOT designed.'
 o['procurementSpec100']='Proposed S4 anchorage envelope only; sizes copied for visualization, not fabrication or drilling dimensions'
 o['procurementStatus100']='CONCEPT ONLY — ENGINEERING REQUIRED';o['s4PlinthAnchorage']=True
 n['name']=o['name'];objects.append(o);nodes.append(n)
# Concrete bearing reservation beneath plate/grout, separate from the lift pit void.
boxMesh=next(n['mesh'] for o,n in zip(objects,nodes) if o['kind']=='existing-house-beam')
mi=next(i for i,m in enumerate(g['materials']) if m['name']=='buy100_newrcc')
o={'name':'S4 proposed RCC plinth pedestal — anchorage / foundation design TBD',
 'p':[bx+4.625,.285,bz+13.367],'s':[.35,.57,.35],'rot':0,'floor':0,'role':'concrete','kind':'s4-plinth-pedestal-concept',
 'mat':'buy100_newrcc','liftAssembly100':True,'procurementCategory100':'newrcc',
 'procurementSpec100':'350 mm visual pedestal envelope only; actual width/depth/reinforcement and footing TBD',
 'procurementStatus100':'CONCEPT ONLY — ENGINEERING REQUIRED',
 'note':'Pedestal below proposed base plate/grout; not an existing surveyed RCC pillar and not a designed foundation. Engineer anchor edge distances, bearing and developed load path to foundation.'}
mesh=copy.deepcopy(g['meshes'][boxMesh])
for p in mesh['primitives']:p['material']=mi
g['meshes'].append(mesh);objects.append(o);nodes.append({'name':o['name'],'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':o['s'],'extras':{'floor':0,'orderApproved':False}})
o=copy.deepcopy(o);o.update(name='Solid full-width ground landing south extension — aligned with shaft south face',p=[bx+5.225,.312,bz+(south+11.1902)/2],s=[1.2,.624,11.1902-south],kind='solid-ground-landing-concept',procurementSpec100='Ground plinth extension coordination volume; reinforcement/support/construction build-up TBD',note='Completes full shaft-frame landing depth without overlapping the retained R57 deck. Top+624 mm; foundation/joint/drainage TBD.')
objects.append(o);nodes.append({'name':o['name'],'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':o['s'],'extras':{'floor':0,'orderApproved':False}})
t=D['mainSteelTakeoff101'];r=t['rows'][0];r['netCentrelineLengthM']-=shortened;r['approxNetMassKg']=r['netCentrelineLengthM']*r['approxKgPerM'];r['breakdown'][0].update(lengthM=r['netCentrelineLengthM'],netMassKg=r['approxNetMassKg']);t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
cat=D['liftSupportProcurement100']['catalog'];counts=collections.Counter(o.get('procurementCategory100') for o in objects)
for c in cat:c['modeledObjectCount']=counts[c['id']]
D['fullDepthLandingS4AnchorRevision']={'landingSouthLocalZ':south,'landingNorthLocalZ':north,'landingNorthSouthDepthMM':round((north-south)*1000),
 'landingTopMM':624,'landingVisualThicknessMM':624,'S4CentreLocal':[4.625,13.367],'S4BaseMM':624,'S4TopMM':10170,
 'S4Connection':'Proposed base plate/grout/anchor reference on new RCC plinth pedestal; same visualization as S2/S3, all anchorage/foundation design TBD',
 'groundFlushCoversRemoved':True,'noGroundGrating':True,'overheadS4Absent':True,
 'vastu':'Retains approved northern lift/landing arrangement; no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')));(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
for filename,header,rows in [('main-steel-takeoff.csv',['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'],[[r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']] for r in t['rows']]),('procurement-catalog.csv',['Category','Description','Graphic objects','Specification','Ready to order'],[[c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'] for c in cat])]:
 with (O/filename).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Full-depth ground landing / S4 anchored base — latest\n'+json.dumps(D['fullDepthLandingS4AnchorRevision'],indent=2)+'\nPrevious embedded S4/short landing descriptions superseded. Current selected steel subtotal '+str(round(t['knownSectionsSubtotalKg'],2))+' kg, anchorage/pedestal excluded.\n')
print(json.dumps({'objects':len(objects),'landingDepthMM':round((north-south)*1000),'baseGraphics':len(templates),'steelKg':t['knownSectionsSubtotalKg']}))
