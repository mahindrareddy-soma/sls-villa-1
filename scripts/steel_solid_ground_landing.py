"""Solid ground landing to S4; S4/ring extension stops at terrace. Concept only."""
from pathlib import Path
import copy,json,struct,csv,collections
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('solidGroundLandingRevision'):
 print('Solid landing / terrace S4 termination already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];bx,bz=D['buildingOrigin']
objects=[];nodes=[];removed=[]
for o,n in zip(D['objects'],g['nodes']):
 c=o.get('procurementCategory100')
 drop=o['floor']==0 and c in ['grating','rails','groundbase','covers']
 drop=drop or (o.get('eastCornerSupport') and ((c=='columns' and o['floor']==3) or (c=='rings' and o['p'][1]>14)))
 if drop:removed.append(o)
 else:objects.append(o);nodes.append(n)
boxMesh=next(n['mesh'] for o,n in zip(objects,nodes) if o['kind']=='existing-house-beam')
matidx=next(i for i,m in enumerate(g['materials']) if m['name']=='buy100_newrcc')
def solid(name,x0,z0,x1,z1,lo=0,hi=.624):
 o={'name':name,'p':[bx+(x0+x1)/2,(lo+hi)/2,bz+(z0+z1)/2],'s':[x1-x0,hi-lo,z1-z0],
 'rot':0,'floor':0,'kind':'solid-ground-landing-concept','role':'concrete','mat':'buy100_newrcc','liftAssembly100':True,
 'procurementCategory100':'newrcc','procurementSpec100':'Solid RCC/plinth coordination volume; reinforcement, foundations, fill/support and joints TBD',
 'procurementStatus100':'CONCEPT ONLY — NOT FOR CONSTRUCTION',
 'note':'Replaces ground grating at +624 mm; landing outline preserved. Solid graphic is not a specified full-mass concrete construction build-up. Support, reinforcement, drainage, waterproofing and column anchorage require design.'}
 mesh=copy.deepcopy(g['meshes'][boxMesh])
 for p in mesh['primitives']:p['material']=matidx
 g['meshes'].append(mesh);objects.append(o)
 nodes.append({'name':name,'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':o['s'],'extras':{'floor':0,'orderApproved':False}})
# Full ground landing under the former grating, including the S4 corner.
solid('Solid ground plinth landing — complete landing to S4',4.625,12.337,5.825,13.467)
# Complete the former approach strip without duplicating the retained R57 deck.
solid('Solid ground plinth approach — deck to lift east wall',5.575,11.1902,5.825,12.337)
solid('Solid ground approach south strip — former grating footprint',5.425,11.137,5.825,11.1902)
# Threshold projection is a shallow bridge; keep the lift pit void below it.
solid('Solid ground threshold bridge — supplier interface / support TBD',5.825,11.927,6.075,12.727,.474,.624)
colRemoved=sum(o['s'][1] for o in removed if o.get('eastCornerSupport') and o.get('procurementCategory100')=='columns')
ringRemoved=sum(o['s'][0] for o in removed if o.get('eastCornerSupport') and o.get('procurementCategory100')=='rings')
t=D['mainSteelTakeoff101']
for row,category,length in [(t['rows'][0],'columns',colRemoved),(t['rows'][1],'rings',ringRemoved)]:
 b=next(b for b in row['breakdown'] if b['category']==category)
 b['modeledPieces']-=1;b['lengthM']-=length;b['netMassKg']=b['lengthM']*row['approxKgPerM']
 row['modelPieces']=sum(b['modeledPieces'] for b in row['breakdown']);row['netCentrelineLengthM']=sum(b['lengthM'] for b in row['breakdown']);row['approxNetMassKg']=sum(b['netMassKg'] for b in row['breakdown'])
t['rows'][0]['fulfills']='Terrace S1, S2/S3, S4 only up to terrace and P12 upper extension'
t['rows'][1]['fulfills']='Existing rings, four east ring extensions GF through terrace, side beams, top tie and first-floor B1'
t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
for r in t['pendingMainItems']:
 if r['category']=='rails':r['netLineLengthM']=sum(o['s'][2] for o in objects if o.get('procurementCategory100')=='rails')
t['status']='Solid ground landing / S4 stops at terrace; preliminary candidate steel subtotal, remaining support/grating/guards/connections/foundations excluded.'
cat=D['liftSupportProcurement100']['catalog'];counts=collections.Counter(o.get('procurementCategory100') for o in objects)
for c in cat:c['modeledObjectCount']=counts[c['id']]
D['eastCornerSupportRevision'].update(ringsExtended=4,levels='GF / first / second / terrace ring extensions; S4 GF to terrace ONLY')
D['solidGroundLandingRevision']={'groundGratingRemoved':True,'groundLanding':'Solid plinth/deck volume to S4; +624 mm top retained',
 'landingPlanLocal':[4.625,12.337,5.825,13.467],'groundThreshold':'150 mm visual bridge; pit void retained below',
 'S4TopMM':10170,'overheadS4AndExtensionRemoved':True,'terraceRailingRetained':True,
 'status':'Construction build-up / support / foundations / embedded steel / joints require structural design',
 'vastu':'Approved northern deck/landing footprint retained; no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')))
(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
for filename,header,rows in [('main-steel-takeoff.csv',['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'],[[r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']] for r in t['rows']]),('procurement-catalog.csv',['Category','Description','Graphic objects','Specification','Ready to order'],[[c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'] for c in cat])]:
 with (O/filename).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Solid ground landing / terrace termination — latest\n'+json.dumps(D['solidGroundLandingRevision'],indent=2)+'\nPrevious overhead S4 and steel-grating ground descriptions are superseded. Current preliminary selected steel subtotal '+str(round(t['knownSectionsSubtotalKg'],2))+' kg.\n')
assert not any(o['floor']==0 and o.get('procurementCategory100')=='grating' for o in objects)
assert not any(o.get('eastCornerSupport') and o.get('procurementCategory100')=='columns' and o['floor']==3 for o in objects)
print(json.dumps({'objects':len(objects),'removedGroundGratingGraphics':sum(o.get('procurementCategory100')=='grating' for o in removed),'steelKg':t['knownSectionsSubtotalKg']}))
