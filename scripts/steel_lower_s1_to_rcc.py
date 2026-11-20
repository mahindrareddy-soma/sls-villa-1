"""Owner-requested lower S1 omission / direct RCC support concept, isolated options only."""
from pathlib import Path
import copy,json,struct,csv,collections,shutil,sys
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
B=R/'revisions/steel-before-lower-S1-removal';B.mkdir(exist_ok=True)
if not (B/'lift-procurement-model').exists():shutil.copytree(O,B/'lift-procurement-model')
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('lowerS1RCCSupportRevision'):
 print('Terrace-only S1 / direct RCC support option already applied; no repeated mutation.')
 sys.exit(0)
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+jl]);binary=raw[28+jl:]
bx,bz=D['buildingOrigin'];objects=[];nodes=[];removed=[]
for o,node in zip(D['objects'],g['nodes']):
 n=o['name'];keep=True
 if 'S1 segment' in n and o['floor']<3:keep=False
 if n.startswith('J8') and not ('upper bearing' in n and o['floor']==3):keep=False
 if not keep:removed.append(o);continue
 o=copy.deepcopy(o);node=copy.deepcopy(node)
 if 'Existing P11–P12 RCC beam' in n:
  top=o['p'][1]+o['s'][1]/2;o['s'][1]=.452;o['p'][1]=top-.226
  o['name']='Existing P11–P12 RCC beam | 452 mm overall including150 mm slab owner-confirmed depth'
  o['note']='452 mm overall including150 mm slab vertical depth confirmed; width230 mm provisional. Existing reinforcement, torsion/axial/shear capacity and foundations must be assessed for direct steel supports.'
  node.update(name=o['name'],translation=o['p'],scale=o['s'])
 if 'S1 segment' in n:o['name']='S1 TERRACE ONLY — retained above terrace RCC beam';node['name']=o['name']
 if 'S1–S2 east beam' in n and o['floor']<3:
  o['name']='East steel side beam — direct RCC beam support, no lower S1'
  o['note']='House-side end transfers reactions directly to existing452 mm overall including150 mm slab RCC beam. Moment/shear/uplift/lateral restraint, RCC torsion and engineered steel-to-RCC connection require design; brick is not bearing support.'
  node['name']=o['name']
 objects.append(o);nodes.append(node)

boxMesh=next(n['mesh'] for o,n in zip(objects,nodes) if o['kind']=='existing-house-beam')
materialNames={m['name']:i for i,m in enumerate(g['materials'])}
D['materials']['brickReference']=[.69,.24,.14,1]
g['materials'].append({'name':'brickReference','pbrMetallicRoughness':{'baseColorFactor':[.69,.24,.14,1],'metallicFactor':0,'roughnessFactor':1},'doubleSided':True})
materialNames['brickReference']=len(g['materials'])-1
def box(name,x,y,z,w,h,dep,f,category,mat,note):
 o={'name':name,'p':[bx+x,y,bz+z],'s':[w,h,dep],'rot':0,'floor':f,'role':category,'kind':'steel-RCC-support-concept',
 'mat':mat,'note':note,'liftAssembly100':True,'procurementCategory100':category,
 'procurementSpec100':'Wall reference only; thickness/height/openings unverified' if category=='brick' else 'Connection envelope only; plate / stiffener / anchors / bearing / reinforcement TBD',
 'procurementStatus100':'NOT DESIGNED / NOT FOR FABRICATION'}
 objects.append(o)
 mesh=copy.deepcopy(g['meshes'][boxMesh])
 for p in mesh['primitives']:p['material']=materialNames[mat]
 g['meshes'].append(mesh)
 nodes.append({'name':name,'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':o['s'],
 'extras':{'floor':f,'kind':o['kind'],'procurementCategory':category,'procurementSpec':o['procurementSpec100'],'orderApproved':False}})
joint='Proposed direct steel-to-existing RCC interface; graphical envelope only. Engineer shear/moment/uplift/lateral restraint, bearing, anchors and existing rebar/beam torsion. No drilling pattern or fabricated plate specification supplied.'
for f,y in enumerate([.624,3.87,7.02]):
 box('Direct RCC beam support — connection plate reference',5.925,y-.20,11.145,.25,.40,.016,f,'rccplate','buy100_rccplate',joint)
 box('Direct RCC beam support — seat / stiffener reference',5.925,y-.225,11.237,.25,.05,.20,f,'rccplate','buy100_rccplate',joint)
 nextTop=[3.87,7.02,10.17][f]
 lo=y;hi=nextTop-.452
 box('Red-brick lower wall — LOCATION REFERENCE, not structural support',6.6,(lo+hi)/2,10.887,1.55,hi-lo,.020,f,'brick','brickReference',
     'Owner identifies lower wall as red brick. 20 mm display plane indicates LOCATION ONLY, not selected masonry thickness. Actual wall thickness/openings and enclosure tie/fire details unconfirmed. No lift/steel gravity or lateral reactions assigned to brick.')

cat=D['liftSupportProcurement100']['catalog'];cat.append({'id':'brick','title':'Lower red-brick wall reference','color':'#b03d24','specification':'Nonstructural location graphic only; wall thickness/openings/ties TBD','status':'Wall is not steel support','readyToOrder':False})
counts=collections.Counter(o.get('procurementCategory100') for o in objects)
for c in cat:c['modeledObjectCount']=counts[c['id']]
removedLength=sum(o['s'][1] for o in removed if 'S1 segment' in o['name'])
t=D['mainSteelTakeoff101'];row=t['rows'][0];row['modelPieces']-=3;row['netCentrelineLengthM']-=removedLength;row['approxNetMassKg']=row['netCentrelineLengthM']*row['approxKgPerM'];row['fulfills']='Terrace-only S1, S2/S3 columns and P12 upper extension'
row['breakdown'][0].update(modeledPieces=row['modelPieces'],lengthM=row['netCentrelineLengthM'],netMassKg=row['approxNetMassKg'])
t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
t['status']='Lower S1 removed; preliminary remaining selected-section net estimate. Direct RCC connections and new supports are excluded/TBD; NOT a fabrication takeoff.'
D['objects']=objects;D['lowerS1RCCSupportRevision']={'lowerS1RemovedFloors':[0,1,2],'S1RetainedFloor':3,'existingBeamDepthMM':452,'existingSlabThicknessMM':150,'beamDownstandBelowSlabMM':302,
 'lowerWall':'Red brick infill; location reference only, no support reactions assigned','support':'Lower east side steel beams connect directly to existing RCC beams; all reactions/connections unverified',
 'removedS1LengthM':removedLength,'netSelectedSteelSubtotalKg':t['knownSectionsSubtotalKg'],'mainVillaModified':False,
 'vastu':'Approved shaft location/directions retained; no new traditional directional exception. Not scientific structural evidence.'}
g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
glb=struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')));(O/'lift-balcony-procurement.glb').write_bytes(glb)
(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
with (O/'main-steel-takeoff.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'])
 for r in t['rows']:w.writerow([r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']])
with (O/'procurement-catalog.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['Category','Description','Graphic objects','Specification','Ready to order'])
 for c in cat:w.writerow([c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'])
(O/'README.md').write_text('# Steel option — lower S1 omitted, terrace S1 retained\n\n'+json.dumps(D['lowerS1RCCSupportRevision'],indent=2)+'\n\nExisting RCC beams now show owner-confirmed452 mm overall including150 mm slab depth;230 mm width remains provisional. Lower steel beams require engineered direct RCC connections (moment/shear/uplift/lateral restraint and RCC torsion); red-brick wall is not structural support. Terrace S1 still requires designed bearing/force transfer on its terrace RCC beam. No anchorage, weld or foundation design provided. Ground steel top+624 mm versus RCC top+600 mm remains a junction to resolve. Existing P12 and all other shaft/balcony members retained; main villa unchanged.\n\nSelected main steel estimate now '+f"{t['knownSectionsSubtotalKg']:.1f}"+' kg; incomplete and unverified. Reconcile supplier GA/reactions, frame stability, P12/beam/foundation capacities, pit/footing interface, first B1 post locations and inherited car/landing clash. Wall is a20 mm symbolic location plane, not prescribed masonry thickness.\n')
assert not any('S1 segment' in o['name'] and o['floor']<3 for o in objects)
assert len([o for o in objects if o['name'].startswith('S1 TERRACE ONLY')])==1
print(json.dumps({'objects':len(objects),'removedS1LengthM':removedLength,'remainingMainSteelKg':t['knownSectionsSubtotalKg']}))
