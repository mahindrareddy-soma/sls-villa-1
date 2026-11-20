"""Extract current Q01 stair; add explicitly provisional plinth beam envelopes."""
from pathlib import Path
import json,copy,struct,math,zipfile,html
R=Path(__file__).resolve().parent.parent; O=R/'output/staircase-only';O.mkdir(exist_ok=True)
m=json.loads((R/'output/villa-002-model.json').read_text());bx,bz=m['buildingOrigin']; datum=.6
objs=copy.deepcopy([o for o in m['objects'] if o['kind']=='q01'])
for o in objs:o['p']=[o['p'][0]-bx-3.425,o['p'][1]-datum,o['p'][2]-bz-3.695]
# Same symbolic support axes as prior stair brief, plus requested guest-wall beam.
# These envelopes are presentation references, not extracted/surveyed RC members.
beams=[('B1 Guest north-wall plinth beam',3.425,7.375,3.695,3.695),('B2 North post-bearing plinth beam',3.425,7.375,5.525,5.525),('B3 C1 post-bearing plinth beam',5.7606,5.7606,3.695,5.525)]
for name,x,X,z,Z in beams:
 objs.append(dict(name=name+' | PROVISIONAL axis / 230 x 300 mm envelope',p=[(x+X)/2-3.425,-.1524-.15,(z+Z)/2-3.695],s=[max(X-x,.23),.30,max(Z-z,.23)],mat='beamRef',floor=0,kind='beam-reference',rot=0))
materials={k:m['materials'][k] for k in {o['mat'] for o in objs if o['mat']!='beamRef'}};materials['beamRef']=[.64,.67,.70,.65]
data=dict(title='Ground-to-first staircase — isolated revision 65',units='metres',revision=m['revision'],origin='local x=3.425, z=3.695; y=GF FFL +0.600 m',objects=objs,materials=materials,groundStair=m['groundStair'],beamReferences='Added schematic beam envelopes only: axes/span/230 x 300 mm section and bearing level need survey/engineering. No separate surveyed plinth beam geometry exists in source model.')
(O/'staircase-model.json').write_text(json.dumps(data,separators=(',',':')))
# Compact standalone GLB contains only the extracted staircase and references.
v=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]];fs=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]];pp=[];nn=[]
for f in fs:
 for j in range(1,len(f)-1):
  tri=[v[f[0]],v[f[j]],v[f[j+1]]];u=[tri[1][k]-tri[0][k] for k in range(3)];w=[tri[2][k]-tri[0][k] for k in range(3)];n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];mag=math.sqrt(sum(t*t for t in n));n=[t/mag for t in n]
  for p in tri:pp+=p;nn+=n
blob=struct.pack('<'+'f'*(len(pp)+len(nn)),*(pp+nn));keys=list(materials);nodes=[]
for o in objs:
 node=dict(name=o['name'],mesh=keys.index(o['mat']),translation=o['p'],scale=o['s'],extras={'kind':o['kind']})
 if o.get('quat'):node['rotation']=o['quat']
 nodes.append(node)
g=dict(asset={'version':'2.0','generator':'Isolated current Villa Q01 staircase'},scene=0,scenes=[{'nodes':list(range(len(nodes)))}],nodes=nodes,meshes=[{'primitives':[{'attributes':{'POSITION':0,'NORMAL':1},'material':i}]} for i in range(len(keys))],materials=[{'name':k,'pbrMetallicRoughness':{'baseColorFactor':materials[k],'metallicFactor':.25 if k=='qsteel' else 0,'roughnessFactor':.7},'alphaMode':'BLEND' if materials[k][3]<1 else 'OPAQUE','doubleSided':True} for k in keys],buffers=[{'byteLength':len(blob)}],bufferViews=[{'buffer':0,'byteOffset':0,'byteLength':len(pp)*4},{'buffer':0,'byteOffset':len(pp)*4,'byteLength':len(nn)*4}],accessors=[{'bufferView':0,'componentType':5126,'count':36,'type':'VEC3','min':[-.5]*3,'max':[.5]*3},{'bufferView':1,'componentType':5126,'count':36,'type':'VEC3'}],extras={'revision':m['revision'],'beamReferences':data['beamReferences']})
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4)
(O/'staircase-only.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(blob))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(blob),0x004e4942)+blob)
# Standalone vector plan.
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1400" height="950" viewBox="0 0 1400 950"><rect width="1400" height="950" fill="#f4f6f8"/>']
def text(x,y,t,size=18,color='#213545'):
 s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}">{html.escape(t)}</text>')
def pt(x,z):return (65+(x-3.425)*195,720-(z-3.695)*195)
def rect(x,z,w,d,color,dash=''):
 a,b=pt(x,z+d);s.append(f'<rect x="{a}" y="{b}" width="{w*195}" height="{d*195}" fill="{color}" stroke="#526673" stroke-dasharray="{dash}"/>')
text(40,48,'GROUND → FIRST | STAIRCASE & PLINTH REFERENCES',28);text(40,82,'Current revision 65 · 18 equal risers × 181.667 mm = 3270 mm',20)
for o in objs:
 if o['kind']=='beam-reference':
  x,y,z=o['p'];w,h,d=o['s'];rect(x+3.425-w/2,z+3.695-d/2,w,d,'#dfe3e6','8 5')
for o in data['groundStair']['surfaces']:
 x,X=o['x'];z,Z=o['z'];rect(x,z,X-x,Z-z,'#94cbd0' if 'landing' in o['mark'] else '#ecd4ad');a,b=pt((x+X)/2,(z+Z)/2);text(a-10,b+6,str(o['rise']),16)
for o in objs:
 if o['kind']=='beam-reference':
  x,y,z=o['p'];w,h,d=o['s'];rect(x+3.425-w/2,z+3.695-d/2,w,d,'none','8 5')
for name,x,z in [('C1',5.7606,4.245),('C2',6.9178,5.525),('C3',6.9178,3.695)]:
 rect(x-.075,z-.075,.15,.15,'#273e50');a,b=pt(x,z);text(a+20,b-14,name,18)
a,b=pt(6.9178,3.695);A,B=pt(6.9178,5.525);s.append(f'<line x1="{a}" y1="{b}" x2="{A}" y2="{B}" stroke="#de7544" stroke-width="2" stroke-dasharray="6 5"/>')
a,b=pt(3.65,3.695);A,B=pt(4.55,3.695);s.append(f'<line x1="{a}" y1="{b}" x2="{A}" y2="{B}" stroke="#28818b" stroke-width="5"/>');text(a,780,'Bedroom doorway opening',17)
a,b=pt(4.55,3.695);A,B=pt(4.7024,3.695);s.append(f'<line x1="{a}" y1="{b+35}" x2="{A}" y2="{B+35}" stroke="#de7544" stroke-width="3"/>');text(a+60,815,'152.4 mm / ½ ft to first tread',17)
for i,t in enumerate(['CURRENT GEOMETRY','Lower: 6 × 293.033 mm goings','Upper: 10 × 280 mm goings','Flight width: 1000 mm','Landing: 914.4 × 2280 mm','Landing level: +1271.667 mm','First-floor arrival: +3270 mm','','SUPPORT REFERENCES','C1 / C2 / C3: indicative steel posts','Orange dash: C2–C3 alignment','B1: guest north-wall beam','B2: north post-bearing beam','B3: C1 post-bearing beam','','Grey dashed beams are schematic.','Axes, spans, section and bearing','require survey / structural design.']):text(900,145+i*32,t,19 if i in [0,8] else 17)
text(55,160,'NORTH ↑   ·   +X WEST →',19);text(40,900,'Stair surfaces extracted from villa. Plinth envelopes added for reference; main villa unchanged.',18);s.append('</svg>');(O/'staircase-plan.svg').write_text('\n'.join(s))
# HTML is built from a concise viewer template alongside this script.
t=(R/'scripts/staircase-isolated-template.html').read_text();t=t.replace('/*THREE*/',(R/'vendor/three.min.js').read_text()).replace('/*DATA*/',json.dumps(data,separators=(',',':')))
(O/'staircase-viewer.html').write_text(t)
(O/'README.md').write_text('# Isolated ground-to-first staircase\n\nOpen staircase-viewer.html for orbitable 3D, plan, side and front views. All dependencies are embedded; it works offline. Beam/steel/tread/label controls isolate each layer. staircase-plan.svg is a printable vector plan. staircase-only.glb is a standalone 3D model.\n\nExtracted from current villa revision 65, including the single landing, 18 risers, half-foot doorway starter gap and C3 aligned with C2. The guest doorway is indicated only as a measurement reference.\n\nPlinth beam envelopes are ADDED SCHEMATIC REFERENCES, not extracted actual RC geometry: 230 × 300 mm illustration, top at the posts’ assumed bearing datum 152.4 mm below GF FFL. B1 follows the guest north wall; B2 and B3 follow the existing symbolic C2/C1 bearing axes. Actual axes, lengths, depth, elevation, bearing, reinforcement and support capacity need survey and structural design. Existing conceptual stair steel/connection limitations remain. No changes to main villa or traditional Vastu layout.\n')
with zipfile.ZipFile(O/'staircase-only-package.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in O.iterdir():
  if p.suffix in ['.html','.svg','.glb','.json','.md','.png']:z.write(p,p.name)
print(json.dumps({'stairObjects':len(objs)-3,'provisionalBeams':3,'output':str(O)}))
