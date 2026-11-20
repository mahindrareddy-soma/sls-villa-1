"""Separate owner-requested landing support option; no engineered connections implied."""
from pathlib import Path
import copy,json,struct,collections,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('eastCornerSupportRevision'):
 print('East corner support already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];bx,bz=D['buildingOrigin']
objects=[];nodes=[];removed=[];extended=[];added=[]
for o,n in zip(D['objects'],g['nodes']):
 if o.get('procurementCategory100')=='arms' and (' O' in o['name'] or (o['floor']==0 and ' J' in o['name'])):
  removed.append(o);continue
 o=copy.deepcopy(o);n=copy.deepcopy(n)
 if o.get('procurementCategory100')=='arms' and o['floor']>0 and 'memberEnds100' in o and o['memberEnds100'][0][0]>=4.624:
  a,b=o['memberEnds100'];end=13.367-.075
  o['memberEnds100']=[a,[a[0],end]]
  o['p']=[bx+a[0],[.624,3.87,7.02,10.17][o['floor']]-.115,bz+(a[1]+end)/2]
  o['s'][2]=end-a[1]
  o['name']+=' — extended from house beam to north ring'
  o['note']='Arm terminates at extended north ring south face, below grating. House-beam root, web connection, section, deflection and loads require design.'
  n.update(name=o['name'],translation=o['p'],scale=o['s']);extended.append(o)
 # Remove old landing-end riser markers: the extended member now meets the ring.
 if 'riser / connection TBD' in o['name'] and o['p'][0]-bx>=4.624:
  removed.append(o);continue
 objects.append(o);nodes.append(n)
boxMesh=next(n['mesh'] for o,n in zip(objects,nodes) if o['kind']=='existing-house-beam')
matidx={m['name']:i for i,m in enumerate(g['materials'])}
def box(name,p,s,f,category,section=None):
 mat='buy100_'+category
 o={'name':name,'p':p,'s':s,'rot':0,'floor':f,'kind':'east-corner-support-concept','role':'lift','mat':mat,
 'procurementCategory100':category,'liftAssembly100':True,'eastCornerSupport':True,
 'procurementSpec100':('Matching existing candidate section '+str(section)+' mm; capacity/connections NOT verified') if section else 'Connection envelope only; anchor/bolt/weld/plate dimensions TBD',
 'procurementStatus100':'CONCEPT ONLY — ENGINEERING REQUIRED',
 'note':'Revised landing load path; foundations, eccentricity, buckling, stability and connections unverified.'}
 if section:o['candidateSection101']=section
 mesh=copy.deepcopy(g['meshes'][boxMesh])
 for q in mesh['primitives']:q['material']=matidx[mat]
 g['meshes'].append(mesh);objects.append(o);added.append(o)
 nodes.append({'name':name,'mesh':len(g['meshes'])-1,'translation':p,'scale':s,'extras':{'floor':f,'kind':o['kind'],'orderApproved':False}})
for o in list(objects):
 if 'Ring north trial' in o['name']:
  top=max(v[1] for v in o['vertices'])
  box('North ring EAST extension — S2 to new S4 landing-corner pillar',[bx+5.275,top-.1,bz+13.367],[1.3,.2,.15],o['floor'],'rings',[200,150,6])
for f,(lo,hi) in enumerate(zip([.624,3.87,7.02,10.17],[3.87,7.02,10.17,14.67])):
 box('S4 NEW EAST landing-corner pillar — foundation / connections TBD',[bx+4.625,(lo+hi)/2,bz+13.367],[.15,hi-lo,.15],f,'columns',[150,150,6])
for o in extended:
 box('Arm-to-extended north ring joint — design envelope',[o['p'][0],[.624,3.87,7.02,10.17][o['floor']]-.115,bz+13.292],[.13,.15,.04],o['floor'],'welding')
counts=collections.Counter(o.get('procurementCategory100') for o in objects)
cat=D['liftSupportProcurement100']['catalog']
for c in cat:c['modeledObjectCount']=counts[c['id']]
t=D['mainSteelTakeoff101']
for row in t['rows']:
 cats=[b['category'] for b in row['breakdown']]
 for b in row['breakdown']:
  items=[o for o in added if o.get('procurementCategory100')==b['category']]
  length=sum(o['s'][1] if b['category']=='columns' else o['s'][0] for o in items)
  b['modeledPieces']+=len(items);b['lengthM']+=length;b['netMassKg']=b['lengthM']*row['approxKgPerM']
 row['modelPieces']=sum(b['modeledPieces'] for b in row['breakdown'])
 row['netCentrelineLengthM']=sum(b['lengthM'] for b in row['breakdown']);row['approxNetMassKg']=sum(b['netMassKg'] for b in row['breakdown'])
t['rows'][0]['fulfills']='Terrace S1, S2/S3, new east-corner S4 and P12 upper extension'
t['rows'][1]['fulfills']='Existing rings, five east ring extensions, side beams, top tie and first-floor B1'
t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
for row in t['pendingMainItems']:
 if row['category']=='arms':row['netLineLengthM']=sum(o['s'][2] for o in objects if o.get('procurementCategory100')=='arms')
t['status']='Revised east-corner support concept; candidate-section net estimate only. S4 footing, ring/arm joints and unselected members excluded/TBD.'
D['eastCornerSupportRevision']={'newPillar':'S4 at lift-landing corner, 1300 mm east of S2','localCentre':[4.625,13.367],
 'ringsExtended':5,'shaftProjectingArmsRemoved':12,'houseArmsExtended':len(extended),
 'levels':'GF / first / second / terrace / overhead rings; continuous S4 GF to overhead',
 'sectionStatus':'Matching existing candidate envelopes only, not engineered member sizes',
 'loadPath':'House-beam arms to extended north ring; ring supported at S4/S2/S3; foundations and joints TBD',
 'vastu':'Within approved northern lift/landing arrangement; no new directional exception identified. Traditional guidance is not structural evidence.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')))
(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
with (O/'main-steel-takeoff.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'])
 for r in t['rows']:w.writerow([r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']])
with (O/'procurement-catalog.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Category','Description','Graphic objects','Specification','Ready to order'])
 for c in cat:w.writerow([c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'])
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Revised east landing-corner support\n'+json.dumps(D['eastCornerSupportRevision'],indent=2)+'\nS4 has no designed footing, base plate or anchors. Foundation footprint and ground access/clashes need review. Previous selected-steel totals superseded; current preliminary subtotal '+str(round(t['knownSectionsSubtotalKg'],2))+' kg.\n')
assert len(extended)==8 and len([o for o in removed if ' O' in o['name']])==9
print(json.dumps({'objects':len(objects),'extendedArms':len(extended),'removedShaftArms':12,'newPillarSegments':4,'steelKg':t['knownSectionsSubtotalKg']}))
