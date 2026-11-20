# -*- coding: utf-8 -*-
"""Extract existing lift and adjacent house context without changing villa geometry."""
from pathlib import Path
import json,copy,struct,collections,zipfile,math
R=Path(__file__).resolve().parent.parent; O=R/'output/lift-shaft';O.mkdir(exist_ok=True)
m=json.loads((R/'output/villa-002-model.json').read_text()); objects=[]
def o_role(o):return o.get('role')
for source_index, source in enumerate(m['objects']):
 n=source['name']; k=source['kind']; role=None
 if source.get('liftSteelRevision90'):role=source.get('displayRole90','lift')
 elif source.get('role')=='house-beam':role='house'
 elif k=='slab' and source.get('role')=='balcony-adjustment':role='adjustment'
 elif k=='lift-column':role='house' if 'P12' in n else 'lift'
 elif k=='lift-beam' and 'glazing boundary' not in n:role='connections' if o_role(source)=='lift-connection' else ('house' if 'balcony' in n or 'short lift-connection' in n else 'lift')
 elif k=='pillar' and n.startswith(('P11 •','P12 •')):role='house'
 elif k=='slab' and source.get('role')=='original-balcony':role='balconies'
 elif k=='slab' and source.get('role')=='lift-connection':role='connections'
 elif k=='railing' and n.startswith('R87'):role='enclosure'
 elif k=='slab' and n=='Level slab with stair opening' and source.get('p',[0,0,0])[2]>13:role='slabs'
 elif source['floor']==0 and n in ['R25 Northeast north wing open to sky','R26 Solid main entrance landing','R57 Joined north deck to lift','R49 Ground lift external landing']:role='ground'
 elif k=='lift' or n.startswith('R49 Lift '):role='enclosure'
 if role:
  o=copy.deepcopy(source);o['sourceIndex']=source_index;o['sourceMat']=o['mat'];o['role']=role;o['mat']=role
  if n=='R25 Northeast north wing open to sky':
   # Crop existing NE deck for display only to the span/projection under the upper balconies.
   o['sourceGeometry']=copy.deepcopy(source);poly=o['poly']
   xmin=m['buildingOrigin'][0]+m['balconyOutlineRevision87']['second']['eastStart'];zmax=m['buildingOrigin'][1]+11.137+1.2
   def clip87(poly,axis,value,keep_less):
    out=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
     ia=a[axis]<=value if keep_less else a[axis]>=value;ib=b[axis]<=value if keep_less else b[axis]>=value
     if ia:out.append(a)
     if ia!=ib:
      t=(value-a[axis])/(b[axis]-a[axis]);out.append([a[j]+t*(b[j]-a[j]) for j in [0,1]])
    return out
   o['poly']=clip87(clip87(poly,0,xmin,False),1,zmax,True);o['displayCrop']=True;o['name']=n+' | cropped existing ground balcony context'
  objects.append(o)
data={'houseBeamSchedule':m.get('houseBeamRevision89'), 'firstBalconyAdjustment':m.get('firstBalconyRevision88'), 'title':'Lift shaft — extracted structure','sourceRevision':m['revision'],'units':'metres','buildingOrigin':m['buildingOrigin'],'objects':objects,'materials':{'lift':[.12,.46,.72,1],'house':[.9,.42,.12,1],'adjustment':[1.0,.72,.12,1],'ground':[.9,.42,.12,.82],'slabs':[.9,.42,.12,.20],'balconies':[.9,.42,.12,.82],'connections':[.10,.65,.57,.65],'enclosure':[.57,.7,.8,.25]},'shaft':m['liftRevision58'],'doors':m['liftRevision59'],'notes':['Blue: added lift columns and five levels of ring beams. Orange: existing P12/P11, P12 extension and original balcony slabs. Teal: added lift connections.','Orange preserves drawing balcony areas. Gold marks R88 first-floor widening to a straight1200 mm lift-entry edge. Teal marks added lift connections. P11-P12 beams at ground, first, second and terrace are orange and visible with house columns; this is the rear house-face line, not an outer balcony rim beam.','Optional enclosure includes cladding, cap, doors, thresholds, cabin floor and balcony guards; hidden initially.','Ground deck shown across the upper balcony span. Existing NE deck is cropped in this view only; main villa geometry is unchanged by this display correction. Existing approved location and directions retained; extraction introduces no Vastu design change. Traditional guidance is not scientific validation.','Conceptual 230 mm columns and 230 × 300 mm lift beams are existing visual assumptions. Foundations, pit, headroom, equipment fit, P12 capacity and balcony support require engineering.']}
if m.get('liftSteelRevision90'):
 data.update(title='R90 approved steel lift / RCC pit and plinth',shaft=m['liftSteelRevision90'],doors={'width':.8,'height':2.1,'centreZ':12.327},notes=m['notes'][:1],materials=json.loads((R/'output/lift-steel-option-1/steel-model.json').read_text())['materials'])
(O/'lift-shaft-model.json').write_text(json.dumps(data,separators=(',',':')))
# Native geometry, unchanged transforms, new display materials. Export frame as default scene.
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+jl]);bl=struct.unpack('<I',raw[20+jl:24+jl])[0];binary=raw[28+jl:28+jl+bl]
lookup={o['sourceIndex']:o for o in objects};nodes=[];meshes=[];binary=bytearray(binary)
def crop_mesh(o,material_id):
 poly=o['poly'];N=len(poly);vv=[[x,o['y'],z] for x,z in poly]+[[x,o['y']+o['h'],z] for x,z in poly]
 ff=[list(range(N)),list(range(2*N-1,N-1,-1))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)];pos=[];normal=[]
 for face in ff:
  for j in range(1,len(face)-1):
   tri=[vv[face[0]],vv[face[j]],vv[face[j+1]]];u=[tri[1][k]-tri[0][k] for k in range(3)];v=[tri[2][k]-tri[0][k] for k in range(3)];nn=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];length=math.sqrt(sum(t*t for t in nn)) or 1
   for p in tri:pos.extend(p);normal.extend(t/length for t in nn)
 def acc(vals):
  binary.extend(b'\0'*((-len(binary))%4));off=len(binary);binary.extend(struct.pack('<'+'f'*len(vals),*vals));vid=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(vals)*4,'target':34962});aid=len(g['accessors']);g['accessors'].append({'bufferView':vid,'componentType':5126,'count':len(vals)//3,'type':'VEC3','min':[min(vals[k::3]) for k in range(3)],'max':[max(vals[k::3]) for k in range(3)]});return aid
 return {'primitives':[{'attributes':{'POSITION':acc(pos),'NORMAL':acc(normal)},'material':material_id}]}

roles=list(data['materials']);g['materials']=[{'name':r,'pbrMetallicRoughness':{'baseColorFactor':data['materials'][r],'metallicFactor':0,'roughnessFactor':.7},'alphaMode':'BLEND' if data['materials'][r][3]<1 else 'OPAQUE','doubleSided':True} for r in roles]
for node_index,node in enumerate(g['nodes']):
 o=lookup.get(node_index)
 if o:
  node=copy.deepcopy(node);mesh=crop_mesh(o,roles.index(o['role'])) if o.get('displayCrop') else copy.deepcopy(g['meshes'][node['mesh']]);node['mesh']=len(meshes);node['name']=o['name']
  for p in mesh['primitives']:p['material']=roles.index(o['role'])
  meshes.append(mesh);node.setdefault('extras',{})['displayRole']=o['role'];nodes.append(node)
assert len(nodes)==len(objects),(len(nodes),len(objects))
g['nodes']=nodes;g['meshes']=meshes;g['scenes']=[{'name':'Structure','nodes':[i for i,n in enumerate(nodes) if n['extras']['displayRole'] in ['lift','house','balconies','connections','ground','adjustment','concrete','plates','bolts','welds','bracing']]},{'name':'With slabs and enclosure','nodes':list(range(len(nodes)))}];g['scene']=0;g['extras']={'sourceRevision':m['revision'],'extractionOnly':True,'notes':data['notes']}
g['buffers'][0]['byteLength']=len(binary)
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'lift-shaft.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
t=(R/'scripts/lift-shaft-template.html').read_text().replace('/*THREE*/',(R/'vendor/three.min.js').read_text()).replace('/*DATA*/',json.dumps(data,separators=(',',':')))
if m.get('liftSteelRevision90'):
 t=(R/'output/lift-steel-option-1/steel-viewer.html').read_text();a=t.rindex('\nconst D=')+len('\nconst D=');b=t.index(';const scene',a);t=t[:a]+json.dumps(data,separators=(',',':'))+t[b:];t=t.replace('Larger footprint / taller shaft pending approval.','Owner approved larger footprint / taller shaft; structural design pending.').replace('Option 1 · Steel proposal','R93 · Existing RCC house beams')
t=t.replace('Existing RCC house / P11 & P12','Existing RCC pillars / P11–P12 beams')
(O/'lift-shaft-viewer.html').write_text(t)
(O/'README.md').write_text('# Lift shaft extraction\n\n'+ '\n\n'.join(data['notes'])+'\n\nOverall entrance-facing width 1780 mm (north–south), depth 1500 mm (east–west). Four centered 800 × 2100 mm east-facing doors. Ground threshold +624 mm; upper stops +3870, +7020 and +10170 mm. Ring beam tops +600, +3870, +7020, +10170 and +13020 mm above site datum.\n\nViewer: drag to orbit; wheel to zoom; right-drag to pan. Click a member to inspect. House slabs, enclosure and labels can be toggled. R87 balcony profiles, R88 first-floor widening and R89 P11-P12 beams on all four floors are applied to the main villa. Lift columns, shaft and doors retained.\n')
if m.get('liftSteelRevision90'):
 (O/'README.md').write_text('# R90 applied steel lift extraction\n\n'+m['notes'][0]+'\n\nSee ../lift-steel-option-1/README.md and trial-member-schedule.csv for engineering limitations. Four stops; finished clear1780x1500; pit1350; overhead4200; not for fabrication. Owner Vastu approval recorded; parking study separate.\n')
with zipfile.ZipFile(O/'lift-shaft-package.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name in ['lift-shaft-viewer.html','lift-shaft-model.json','lift-shaft.glb','README.md','balcony-outlines-check.png','lift-shaft-preview.png']:z.write(O/name,name)
print(json.dumps({'objects':len(objects),'roles':dict(collections.Counter(o['role'] for o in objects)),'output':str(O)}))
