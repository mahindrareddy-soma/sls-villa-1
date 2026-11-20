"""Separate lift load path and weather-envelope systems, isolated steel concept only."""
from pathlib import Path
import copy,json,struct,math,collections,csv
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model'
D=json.loads((O/'lift-balcony-procurement-model.json').read_text())
if D.get('cementBoardIndependentRoofRevision'):
 print('Cement-board / independent roof revision already applied.');raise SystemExit
raw=(O/'lift-balcony-procurement.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0]
g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];bx,bz=D['buildingOrigin']
cat=D['liftSupportProcurement100']['catalog']
groups=[('cladframe','Secondary cladding frame','#8998aa','Non-lift-load secondary framing; sections/fixings/spacing and wind design TBD'),
 ('liftsupport','Lift-only top / guide support beam','#b34a91','Dedicated horizontal beam on S2/S3; lift vendor reactions/section/connections TBD; NO roof/cladding bearing'),
 ('roofsteel','Independent secondary RHS roof frame','#956326','Column-mounted brackets/posts and sloping RHS roof framing; roof dead/wind/uplift only; NOT lift support'),
 ('roofpuf','Sloping PUF sandwich roof panels','#d6dfe5','60 mm visual panel envelope; thickness/core/fire rating/spans/fixings and minimum slope require panel supplier'),
 ('weather','Flashing / drips / sealing / drainage','#546b7c','Weathering graphics; proprietary flashing/seals/gutter/downpipe/outlet design TBD'),
 ('guidesupport','Guide-rail bracket steel provisions','#944dd1','Steel-only bracket support reservations on main steel beams; actual rail locations/spacing/reactions from lift supplier'),
 ('doorsupport','Landing-door structural steel provisions','#d18046','Separate jamb/header steel substrate fixed to primary floor steel; supplier tolerances/reactions/sections/connection design TBD'),
 ('hoisting','Top / hoisting anchorage provisions','#d64848','Dedicated top beam anchorage reservations; vendor lifting loads, lifting scheme and rated attachment design TBD')]
for id,title,color,spec in groups:
 cat.append({'id':id,'title':title,'color':color,'specification':spec,'status':'CONCEPT ONLY — ENGINEERING / SUPPLIER DESIGN REQUIRED','readyToOrder':False})
matidx={m['name']:i for i,m in enumerate(g['materials'])}
for id,title,color,spec in groups+[('enclosure','Exterior finished cement board','#b9b5ab','')]:
 rgb=[int(color[i:i+2],16)/255 for i in (1,3,5)]+[1]
 name='buy100_'+id;D['materials'][name]=rgb
 g['materials'].append({'name':name,'pbrMetallicRoughness':{'baseColorFactor':rgb,'metallicFactor':0,'roughnessFactor':.75},'doubleSided':True});matidx[name]=len(g['materials'])-1
objects=[];nodes=[];panels=[]
def material_node(n,mat):
 mesh=copy.deepcopy(g['meshes'][n['mesh']])
 for p in mesh['primitives']:p['material']=matidx[mat]
 g['meshes'].append(mesh);n['mesh']=len(g['meshes'])-1
for o,n in zip(D['objects'],g['nodes']):
 if o['name']=='R90 lift overhead roof envelope':continue
 o=copy.deepcopy(o);n=copy.deepcopy(n)
 if o.get('procurementCategory100')=='enclosure' or 'east door transom / fire design' in o['name']:
  o['procurementCategory100']='enclosure';o['mat']='buy100_enclosure'
  o['name']=o['name'].replace('enclosure envelope / fire design TBD','cement-board cladding / exterior finish').replace('enclosure / fire design TBD','cement-board cladding / exterior finish').replace('east door transom / fire design TBD','cement-board above-door infill / nonstructural')
  o['note']='NONSTRUCTURAL fiber-cement/cement-board with compatible exterior-grade finish, fixed to secondary steel frame. No guide rail/door/hoisting/lift reactions permitted on boards. Board thickness/joints/weather barrier/fire enclosure certification require specification.'
  o['procurementSpec100']='12 mm visual board envelope only; exterior coating, certified fire/weather assembly and secondary fixing design TBD'
  axis=0 if 'west ' in o['name'] or 'east ' in o['name'] else 2
  o['s'][axis]=.012;n.update(name=o['name'],translation=o['p'],scale=o['s']);material_node(n,o['mat']);panels.append(o)
 if 'Ring north trial' in o['name'] and min(v[1] for v in o['vertices'])>14:
  o['name']='LIFT-ONLY horizontal top / guide-support beam — supported by main S2/S3 columns'
  o['procurementCategory100']='liftsupport';o['mat']='buy100_liftsupport'
  o.pop('candidateSection101',None)
  o['procurementSpec100']='200 × 150 mm existing visual envelope retained; actual beam section, lift-only loads and connections per vendor/engineer'
  o['procurementStatus100']='VENDOR REACTIONS / STRUCTURAL DESIGN REQUIRED'
  o['note']='Main S2/S3 supported horizontal lift-only top beam. Roof posts/frame use separate column brackets; NO roof panel, roof purlin or cement-board bearing on this beam. Supplier must confirm guide/hoisting/machine loads and exact beam/attachment positions.'
  n['name']=o['name'];material_node(n,o['mat'])
 objects.append(o);nodes.append(n)
boxMesh=next(n['mesh'] for o,n in zip(objects,nodes) if o['kind']=='existing-house-beam')
specs={id:spec for id,title,color,spec in groups}
def box(name,p,s,f,category,quat=None,note=None):
 o={'name':name,'p':[bx+p[0],p[1],bz+p[2]],'s':s,'rot':0,'floor':f,'kind':'cementboard-roof-lift-support-concept',
 'role':'lift','mat':'buy100_'+category,'procurementCategory100':category,'liftAssembly100':True,
 'procurementSpec100':specs[category],'procurementStatus100':'VISUAL ENVELOPE ONLY — SUPPLIER / ENGINEER DESIGN REQUIRED',
 'note':note or specs[category]}
 if quat:o['quat']=quat
 mesh=copy.deepcopy(g['meshes'][boxMesh])
 for q in mesh['primitives']:q['material']=matidx[o['mat']]
 g['meshes'].append(mesh);objects.append(o)
 n={'name':name,'mesh':len(g['meshes'])-1,'translation':o['p'],'scale':s,'extras':{'floor':f,'kind':o['kind'],'orderApproved':False}}
 if quat:n['rotation']=quat
 nodes.append(n)
# Secondary backing members: no attachment to lift-only top beam, no assumed diaphragm action.
for panel in panels:
 x,y,z=panel['p'];w,h,dep=panel['s'];x-=bx;z-=bz;f=panel['floor']
 normalX='west ' in panel['name'] or 'east ' in panel['name']
 if normalX:
  back=x-.035 if 'west ' in panel['name'] else x+.035
  count=max(2,math.ceil(dep/.6)+1)
  for i in range(count):box('Cement-board secondary vertical backing — spacing/section TBD',[back,y,z-dep/2+i*dep/(count-1)],[.04,h,.04],f,'cladframe')
  for yy in [y-h/2+.04,y+h/2-.04]:box('Cement-board secondary horizontal backing — fix to main columns only',[back,yy,z],[.04,.04,dep],f,'cladframe')
 else:
  back=z+.035 if 'south ' in panel['name'] else z-.035
  count=max(2,math.ceil(w/.6)+1)
  for i in range(count):box('Cement-board secondary vertical backing — spacing/section TBD',[x-w/2+i*w/(count-1),y,back],[.04,h,.04],f,'cladframe')
  for yy in [y-h/2+.04,y+h/2-.04]:box('Cement-board secondary horizontal backing — fix to main columns only',[x,yy,back],[w,.04,.04],f,'cladframe')
# Roof surface: NORTH fall10%, provisional geometry, verify chosen PUF product.
x0,x1,z0,z1=5.65,7.95,10.85,13.65;slope=.10
def roof_y(z):return 15.30-slope*(z-z0)
theta=math.atan(slope);q=[math.sin(theta/2),0,0,math.cos(theta/2)]
def slope_member(name,x,za,zb,width,height,category,yoff):
 box(name,[x,roof_y((za+zb)/2)+yoff,(za+zb)/2],[width,height,(zb-za)*math.sqrt(1+slope*slope)],3,category,q)
for mainx,z,roofx in [(5.925,11.022,5.8),(5.925,13.367,5.8),(7.725,13.367,7.85),(7.6,11.022,7.85)]:
 hi=roof_y(z)-.10
 box('ROOF-ONLY secondary RHS post — separate main-column bracket',[roofx,(14.67+hi)/2,z],[.06,hi-14.67,.06],3,'roofsteel')
 box('ROOF-ONLY column bracket location — NOT on lift top beam',[(mainx+(.075 if roofx>mainx else -.075)+roofx)/2,14.68,z],[abs(roofx-mainx)-.075+.03,.04,.10],3,'roofsteel',note='Separate engineered main-column bracket for roof gravity/wind/uplift. No bearing on lift-only top beam. Column/foundation design includes combined loads; brackets and stand-offs TBD.')
for x in [5.8,7.85]:slope_member('ROOF-ONLY sloping RHS edge member',x,z0,z1,.06,.10,'roofsteel',-.05)
for z in [z0,11.55,12.25,12.95,z1]:box('ROOF-ONLY RHS cross-purlin — section/span/uplift TBD',[(x0+x1)/2,roof_y(z)-.05,z],[x1-x0,.10,.06],3,'roofsteel')
for i in range(3):slope_member('Sloping PUF sandwich roof panel — weather covering ONLY',x0+(i+.5)*(x1-x0)/3,z0,z1,(x1-x0)/3-.006,.06,'roofpuf',.03)
for x in [x0,x1]:
 slope_member('Roof side flashing / edge trim — proprietary detail TBD',x,z0,z1,.025,.10,'weather',.01)
for z in [z0,z1]:
 box('Roof end flashing / closure — seal to board enclosure',[(x0+x1)/2,roof_y(z)+.04,z],[x1-x0,.04,.08],3,'weather')
 box('Roof drip edge — divert water clear of cladding',[(x0+x1)/2,roof_y(z)-.01,z+(.045 if z==z1 else -.045)],[x1-x0,.03,.02],3,'weather')
for i in [1,2]:slope_member('PUF side-lap sealing reservation — proprietary tapes/gaskets TBD',x0+i*(x1-x0)/3,z0,z1,.008,.012,'weather',.06)
box('North low-edge gutter — hydraulic sizing/outlet TBD',[(x0+x1)/2,roof_y(z1)-.045,z1+.075],[x1-x0,.09,.12],3,'weather')
box('Rainwater downpipe reservation — route to approved stormwater outlet',[7.98,(10.25+roof_y(z1))/2,z1+.075],[.075,roof_y(z1)-10.25,.075],3,'weather',note='Diagrammatic pipe route/outlet reservation, not open discharge onto landing or parking. Coordinate approved stormwater drainage, hydraulic capacity, overflow and maintenance access.')
# Sloped upper closure above the former flat cap, retaining a flashed roof junction.
def fascia(name,verts):
 global binary
 faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]]
 o={'name':name,'vertices':verts,'faces':faces,'rot':0,'floor':3,'kind':'sloped-cementboard-fascia','role':'lift','mat':'buy100_enclosure','liftAssembly100':True,'procurementCategory100':'enclosure','procurementSpec100':'Nonstructural sloping board closure on secondary frame; exterior coating/flashing/ventilation/fire assembly TBD','procurementStatus100':'CONCEPT ONLY — SUPPLIER DETAIL REQUIRED','note':'Closes roof-to-wall gap; board carries NO lift reactions. Sloping upper edge seals beneath roof flashing.'}
 objects.append(o)
 pos=struct.pack('<'+'f'*24,*[v for a in verts for v in a]);off=len(binary);binary+=pos
 g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(pos),'target':34962});pv=len(g['bufferViews'])-1
 g['accessors'].append({'bufferView':pv,'componentType':5126,'count':8,'type':'VEC3','min':[min(v[a] for v in verts) for a in range(3)],'max':[max(v[a] for v in verts) for a in range(3)]});pa=len(g['accessors'])-1
 idx=[q for f in faces for q in [f[0],f[1],f[2],f[0],f[2],f[3]]];off=len(binary);ib=struct.pack('<'+'H'*len(idx),*idx);binary+=ib
 g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(ib),'target':34963});iv=len(g['bufferViews'])-1
 g['accessors'].append({'bufferView':iv,'componentType':5123,'count':len(idx),'type':'SCALAR'});ia=len(g['accessors'])-1
 g['meshes'].append({'primitives':[{'attributes':{'POSITION':pa},'indices':ia,'material':matidx['buy100_enclosure']} ]});nodes.append({'name':name,'mesh':len(g['meshes'])-1,'extras':{'floor':3,'orderApproved':False}})
 g['buffers'][0]['byteLength']=len(binary)
for x,back in [(5.795,5.83),(7.855,7.815)]:
 za,zb=11.157,13.497
 verts=[[bx+xx,yy,bz+zz] for xx in [x-.006,x+.006] for yy,zz in [(14.67,za),(14.67,zb),(roof_y(zb)-.015,zb),(roof_y(za)-.015,za)]]
 fascia('Nonstructural sloped cement-board upper side closure',verts)
 for z in [za,(za+zb)/2,zb]:
  hi=roof_y(z)-.045;box('Upper cladding secondary vertical backing — roof junction',[back,(14.67+hi)/2,z],[.04,hi-14.67,.04],3,'cladframe')
 slope_member('Upper cladding secondary sloped backing — not lift beam',back,za,zb,.04,.04,'cladframe',-.045)
for z in [11.157,13.497]:
 hi=roof_y(z)-.015
 verts=[[bx+xx,yy,bz+zz] for zz in [z-.006,z+.006] for xx,yy in [(5.795,14.67),(7.855,14.67),(7.855,hi),(5.795,hi)]]
 fascia('Nonstructural cement-board upper end closure',verts)
 for x in [5.795,6.825,7.855]:box('Upper cladding secondary vertical backing — roof junction',[x,(14.67+hi)/2,z],[.04,hi-14.67,.04],3,'cladframe')
 box('Upper cladding secondary end rail — roof junction',[6.825,hi-.03,z],[2.06,.04,.04],3,'cladframe')
# Rail supports fixed to the main steel side beams, clear of boards and roof members.
for f,y in enumerate([.624,3.87,7.02,10.17]):
 for z in [11.7,12.8]:box('Guide-rail bracket STEEL support reservation — vendor locations/reactions TBD',[7.725,y-.10,z],[.12,.20,.12],f,'guidesupport')
 for z in [11.847,12.807]:
  box('Landing-door structural steel jamb support — separate from cement board',[5.85,y+1.10,z],[.06,2.20,.06],f,'doorsupport')
  box('Landing-door steel floor connection reservation — main frame / plinth',[5.8875,y-.04,z],[.135,.08,.10],f,'doorsupport')
 box('Landing-door structural steel header support — section / restraint TBD',[5.85,y+2.23,12.327],[.06,.08,1.02],f,'doorsupport')
for x in [6.35,7.20]:box('Top / hoisting anchorage reservation — dedicated lift beam ONLY',[x,14.435,13.367],[.12,.07,.12],3,'hoisting',note='Position/attachment graphic only; no rated lifting eye or drilled fixing supplied. Vendor lifting method, dynamic loads, load directions, clearances and engineered rated connection required. NEVER anchor into roof RHS/PUF/boards.')
counts=collections.Counter(o.get('procurementCategory100') for o in objects)
for c in cat:
 c['modeledObjectCount']=counts[c['id']]
 if c['id']=='enclosure':c.update(title='Nonstructural cement-board cladding',specification='Exterior finished fiber-cement/cement board on secondary steel frame; thickness/fire/weather assembly TBD; NO lift loads',color='#b9b5ab')
t=D['mainSteelTakeoff101'];r=t['rows'][1];b=next(b for b in r['breakdown'] if b['category']=='rings')
b['modeledPieces']-=1;b['lengthM']-=1.8;b['netMassKg']=b['lengthM']*r['approxKgPerM'];r['modelPieces']-=1;r['netCentrelineLengthM']-=1.8;r['approxNetMassKg']=sum(b['netMassKg'] for b in r['breakdown'])
r['fulfills']='Remaining candidate ring/side members, four east landing ring extensions, top south tie and B1; dedicated vendor top beam excluded/TBD'
t['knownSectionsSubtotalKg']=sum(r['approxNetMassKg'] for r in t['rows'])
t['status']='Candidate main-steel subtotal only; dedicated vendor top beam and all added roof/cladding/guide/door/hoisting support steel excluded pending sizing.'
for id,title,color,spec in groups:
 t['pendingMainItems'].append({'category':id,'section':'TBD / vendor-engineer design','weightKg':None,'reason':spec})
D['cementBoardIndependentRoofRevision']={'cladding':'Exterior finished fiber-cement/cement boards, nonstructural on secondary frame',
 'liftSupport':'Existing north overhead member reassigned as dedicated horizontal lift-only top/guide support beam, directly on S2/S3; envelope not a structural size',
 'roofSupport':'Independent roof-only RHS posts/purlins on separate main-column brackets; no roof bearing on lift top beam',
 'roofCovering':'Sloping PUF sandwich panels; 60 mm visual envelope, thickness/core/fire rating/fixings manufacturer TBD',
 'roofSlope':'NORTH fall10% provisional; final slope per selected panel manufacturer and drainage design',
 'roofSurfaceLowMM':round(roof_y(z1)*1000),'roofSurfaceHighMM':15300,
 'weathering':'Flashing, edge closures, drip edges, lap sealing, low-edge gutter and downpipe route reservation; approved stormwater connection TBD',
 'vendorSteel':'Separate guide bracket supports, door structural jamb/header supports and dedicated top/hoisting anchorage reservations; NO lift loads on boards/PUF/roof-only RHS',
 'limits':'Supplier GA/reactions, rail locations, lifting scheme, machine arrangement, fire enclosure and structural/combined column/foundation checks unverified',
 'vastu':'Same approved northern lift footprint and north-falling parking roof treatment; no new traditional directional exception identified.',
 'mainVillaModified':False,'rccOptionModified':False}
D['objects']=objects;g['nodes']=nodes;g['scenes']=[{'nodes':list(range(len(nodes)))}];g['scene']=0
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-balcony-procurement.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(D,separators=(',',':')));(O/'main-steel-takeoff.json').write_text(json.dumps(t,indent=2));(O/'procurement-catalog.json').write_text(json.dumps(cat,indent=2))
for filename,header,rows in [('main-steel-takeoff.csv',['Section','Modeled pieces','Net length m','Approx kg/m','Approx net kg','Fulfills'],[[r['profile']+' '+'x'.join(str(v) for v in r['sectionMM']),r['modelPieces'],round(r['netCentrelineLengthM'],3),round(r['approxKgPerM'],3),round(r['approxNetMassKg'],1),r['fulfills']] for r in t['rows']]),('procurement-catalog.csv',['Category','Description','Graphic objects','Specification','Ready to order'],[[c['id'],c['title'],c['modeledObjectCount'],c['specification'],'No'] for c in cat])]:
 with (O/filename).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
(O/'README.md').write_text((O/'README.md').read_text()+'\n\n## Cement-board / independent PUF roof — latest\n'+json.dumps(D['cementBoardIndependentRoofRevision'],indent=2)+'\nSelected candidate subtotal '+str(round(t['knownSectionsSubtotalKg'],2))+' kg; added systems and vendor top beam excluded/TBD. Board exterior finish and weather-barrier/joint details per manufacturer (James Hardie external cladding technical specification). Roof slope/fixings/weathering per selected PUF manufacturer;10% is a model assumption, not a universal minimum.\n')
print(json.dumps({'objects':len(objects),'categories':len(cat),'candidateSteelKg':t['knownSectionsSubtotalKg'],'roofLow':roof_y(z1),'roofHigh':15.30}))
