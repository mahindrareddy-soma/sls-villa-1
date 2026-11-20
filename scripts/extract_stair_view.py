"""Current isolated stair, steel-only R67 with retained concrete support context."""
from pathlib import Path
import json,copy,struct,zipfile,math,html
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';O.mkdir(exist_ok=True)
m=json.loads((R/'output/villa-002-model.json').read_text());bx,bz=m['buildingOrigin'];sx=bx+3.425;sy=.6;sz=bz+3.695
select=lambda o:o['kind']=='q01' or o['kind']=='stair-plinth' and o['name'].startswith(('B3 C1 longitudinal','B5 P06-P07 west')) or o['floor']==0 and o['kind']=='pillar' and o['name'].startswith(('P06 • traced','P07 • traced'))
objs=copy.deepcopy([o for o in m['objects'] if select(o)])
for o in objs:
 if 'p' in o:o['p']=[o['p'][0]-sx,o['p'][1]-sy,o['p'][2]-sz]
 if 'vertices' in o:o['vertices']=[[x-sx,y-sy,z-sz] for x,y,z in o['vertices']]
 if o['kind']=='stair-plinth':o['kind']='beam-reference';o['role']='beam-reference'
 if o['kind']=='pillar':o['mat']='concrete67';o['role']='concrete'
materials={k:m['materials'][k] for k in {o['mat'] for o in objs}}
data=dict(title='Steel-only staircase — Villa 01 plinth post alignment',units='metres',revision=m['revision'],objects=objs,materials=materials,groundStair=m['groundStair'],steel=m['stairSteelRevision67'],treadFrames=m['stairTreadFrameRevision71'],landingFrame=m['stairLandingFrameRevision73'],landingAlternative=m['stairLandingAlternativeRevision76'],measuredPlinth=m['stairMeasuredPlinthRevision66'],viewOptions={'landingFrames':{'toggle':'landingFrames','defaultVisible':True,'role':'landing-frame','scope':'diagram only'},'treadFrames':{'toggle':'treadFrames','defaultVisible':True,'role':'tread-frame','scope':'diagram only'},'CU':{'removed':True,'scope':'removed from model in revision 86'}},viewCleanup={'revision':68,'retainedPlinthBeams':['B3 C1 anchor support','B5 CP anchor support'],'removedDisplayBeams':['B1','B2','B4'],'scope':'isolated display only; main villa plinth references retained'})
data['postAlignment']=m.get('stairPostsVilla01Plinth',{})
data['P06AnchorCorrection']=m.get('stairP06AnchorFaceCorrection',{})
data['dimensionsAndJoints']=json.loads((O/'dimensions-and-joints.json').read_text())
(O/'staircase-model.json').write_text(json.dumps(data,separators=(',',':')))
# Prune native export to selected geometry, keeping only referenced resources.
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+n]);bn=struct.unpack('<I',raw[20+n:24+n])[0];binary=raw[28+n:28+n+bn]
want={o['name'] for o in objs};nodes=[copy.deepcopy(o) for o in g['nodes'] if o['name'] in want and o['extras']['floor']==0]
assert len(nodes)==len(objs),(len(nodes),len(objs))
mesh_ids=sorted({o['mesh'] for o in nodes});meshes=[copy.deepcopy(g['meshes'][i]) for i in mesh_ids];mi={v:i for i,v in enumerate(mesh_ids)}
acc_ids=sorted({a for me in meshes for p in me['primitives'] for a in p['attributes'].values()});ai={v:i for i,v in enumerate(acc_ids)};access=[copy.deepcopy(g['accessors'][i]) for i in acc_ids]
view_ids=sorted({a['bufferView'] for a in access});vi={v:i for i,v in enumerate(view_ids)};views=[];blob=bytearray()
for i in view_ids:
 v=copy.deepcopy(g['bufferViews'][i]);off=v.get('byteOffset',0);piece=binary[off:off+v['byteLength']];blob.extend(b'\0'*((-len(blob))%4));v['byteOffset']=len(blob);v['buffer']=0;views.append(v);blob.extend(piece)
mat_ids=sorted({p['material'] for me in meshes for p in me['primitives']});mt={v:i for i,v in enumerate(mat_ids)}
for o in nodes:o['mesh']=mi[o['mesh']]
for me in meshes:
 for p in me['primitives']:p['material']=mt[p['material']];p['attributes']={k:ai[v] for k,v in p['attributes'].items()}
for a in access:a['bufferView']=vi[a['bufferView']]
new=dict(asset=g['asset'],scene=0,scenes=[{'nodes':list(range(len(nodes)))}],nodes=nodes,meshes=meshes,materials=[g['materials'][i] for i in mat_ids],accessors=access,bufferViews=views,buffers=[{'byteLength':len(blob)}],extras={'revision':m['revision'],'steel':data['steel'],'origin':'Original villa world coordinates; geometry isolated'})
j=json.dumps(new,separators=(',',':')).encode();j+=b' '*((-len(j))%4);blob.extend(b'\0'*((-len(blob))%4));(O/'staircase-only.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(blob))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(blob),0x004e4942)+blob)
# Steel-only plan: dotted walking outlines are reference geometry, not surfaces.
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1650" height="1000" viewBox="0 0 1650 1000"><rect width="1650" height="1000" fill="#f5f7f9"/>']
def text(x,y,t,size=18,col='#213747'):
 s.append(f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{col}">{html.escape(t)}</text>')
def pt(x,z):return [100+(x-3.425)*180,770-(z-3.695)*180]
def rect(x,z,w,d,fill='none',stroke='#687b89',dash=''):
 a,b=pt(x,z+d);s.append(f'<rect x="{a}" y="{b}" width="{w*180}" height="{d*180}" fill="{fill}" stroke="{stroke}" stroke-dasharray="{dash}"/>')
def line(a,b,col='#203b4c',w=22,dash=''):
 x,y=pt(*a);X,Y=pt(*b);s.append(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{col}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
text(40,48,'STEEL-ONLY STAIR | ANCHORED BEAMS & CONNECTIONS',27);text(40,84,'Plinth-aligned posts · SHS 125 × 125 × 6 mm · tread RHS 100 × 150 × 4 mm · open 20 × 40 × 3 mm RHS frames',20)
for o in objs:
 if o['kind']=='beam-reference':
  x,y,z=o['p'];w,h,d=o['s'];rect(x+3.425-w/2,z+3.695-d/2,w,d,'#e0e5e9',dash='8 5')
for p in data['groundStair']['surfaces']:
 x,X=p['x'];z,Z=p['z'];rect(x,z,X-x,Z-z,stroke='#a6b2ba',dash='3 5')
for name,x,z,w,d in [('P06',7.710,3.585,.230,.450),('P07',7.600,5.997,.450,.230)]:
 rect(x-w/2,z-d/2,w,d,'#969fa7');a,b=pt(x,z);text(a+30,b,name,18)
steel=data['steel'];z1=4.245;z2=5.384;jx=m['stairLandingFrameRevision73']['outerX'][0];wx=steel['beamLineLocalX']
for a,b in [([wx,4.012 if m.get('stairP06AnchorFaceCorrection') else 3.810],[wx,5.870 if m.get('stairP06AnchorFaceCorrection') else 5.882]),([4.771664,z1],[jx,z1]),([jx,z1],[wx,z1]),([jx,z2],[3.552,z2]),([jx,z2],[wx,z2])]:line(a,b)
if m.get('stairP06AnchorFaceCorrection'):
 e=steel['landingBeamEndConnection'];line([e['P06BeamEndLocalX'],e['beamEndsLocalZ'][0]],[wx,4.012],col='#ad6c31',w=23)
for p in steel['treadSupports']:
 x,z=p['centreLocalXZ'];rect(x-.075,z-.050,.150,.100,'#a4b5c0',stroke='#344e5e');a,b=pt(x,z);text(a-8,b-17,str(p['rise']),14)
for f in data['treadFrames']['frames']:
 x0,x1=f['outerX'];z0,z1=f['outerZ'];rect(x0,z0,x1-x0,z1-z0,'none',stroke='#6f93a8');rect(x0+.040,z0+.040,x1-x0-.080,z1-z0-.080,'none',stroke='#6f93a8')
 for xc in f['middleMemberCentresX']:rect(xc-.020,z0+.040,.040,z1-z0-.080,'#9eb4c2',stroke='#6f93a8')
lf=data['landingFrame'];x0,x1=lf['outerX'];z0,z1=lf['outerZ']
rect(x0,z0,x1-x0,z1-z0,'none',stroke='#456e85');rect(x0+.100,z0+.100,x1-x0-.200,z1-z0-.200,'none',stroke='#456e85')
for zz in lf['internalRailCentresZ']:rect(x0+.100,zz-.050,x1-x0-.200,.100,'#b5c5cf',stroke='#456e85')
for name,key in [('C1','C1PostXZ'),('CP','centralPostXZ')]:
 x,z=steel[key];rect(x-.0625,z-.0625,.125,.125,'#db8c46');a,b=pt(x,z);text(a+26,b-20,name,19)
for p in steel['anchorGroups']:
 x,y,z=p['centreGF'];a,b=pt(x,z);s.append(f'<circle cx="{a}" cy="{b}" r="16" fill="none" stroke="#b36c31" stroke-width="3"/>')
for i,t in enumerate(['OWNER MEMBER SIZES','Beam / posts / stringers:','125 ×125 SHS, 6 mm walls','Tread pipe: 100 ×150 ×4 mm','Frame: 20 × 40 mm RHS / 3 mm','','FRAME ARRANGEMENT','P06–P07 iron beam','C1 + CP; CU/C2/C3 removed','Landing 50 ×100 / six rails','Landing branches at 90°','Miter-cut / welded slope joints','','ANCHOR REFERENCES','P06 / P07 beam-end plates','C1 / CP plinth base plates','Upper RC beam + anchor plate','4 bolts at each of 5 groups','','CONNECTION SIZES PROVISIONAL','M16 bolts / 12 mm plates shown','Welds / anchors / RC require design']):text(1050,150+i*31,t,19 if i in [0,6,13,19] else 17)
text(65,155,'N ↑  ·  West →',18);text(65,195,'Dashed step / landing outlines show intended levels only; no walking surfaces are added.',17);text(65,232,'Orange rings: anchor-plate groups. Grey: concrete / plinth references.',17)
stair=data['groundStair']
if 'firstTreadP05GapMetres' in stair:
 step_x=stair['firstTreadStartX'];gap=stair['firstTreadP05GapMetres'];face=step_x-gap
 for x in (face,step_x):line([x,3.745],[x,3.35],col='#237c92',w=1.5)
 line([face,3.35],[step_x,3.35],col='#237c92',w=2)
 a,b=pt(face,3.35);text(a,b+24,f'P05 face to step 1: {gap*1000:.1f} mm (3 ft)',16,'#237c92')
text(40,945,'First tread extended toward P05. Confirm the extension support, door swing and finished approach.',17);s.append('</svg>');(O/'staircase-plan.svg').write_text('\n'.join(s))
# Side detail of a representative lower and upper RHS cut, with wall thickness.
s=['<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="950" viewBox="0 0 1500 950"><rect width="1500" height="950" fill="#f5f7f9"/>'];text(40,50,'CUT TREAD-SUPPORT RHS | STEEL ONLY',28);text(40,88,'150 mm along stringer × 100 mm across stair · 4 mm wall · level top / sloped bottom',20)
for idx,sup in enumerate([steel['treadSupports'][2],steel['treadSupports'][8]]):
 ox=100+idx*700;oy=675;scale=.90;slope=math.tan(math.radians(sup['cutAngleDegrees']))*(1 if idx==0 else -1);h=(sup['topGF']-sup['bottomAtCentreGF'])*1000;half=75
 pts=[(ox,oy+scale*slope*half),(ox+150*scale,oy-scale*slope*half),(ox+150*scale,oy-h*scale),(ox,oy-h*scale)]
 s.append('<polygon points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="#8cabbc" stroke="#29495d" stroke-width="3"/>')
 s.append(f'<line x1="{ox-60}" y1="{oy+scale*slope*(half+48)}" x2="{ox+250}" y2="{oy-scale*slope*(200-half)}" stroke="#253e4e" stroke-width="28"/>')
 # Frame cross-sections at front/rear tread edges; shown above trimmed pipe.
 frame_bottom=oy-h*scale;going=data['groundStair']['lowerGoingMetres' if idx==0 else 'upperGoingMetres']*1000;rail=40*scale;fh=20*scale
 for px in [ox-(going-150)*scale/2,ox+150*scale+(going-150)*scale/2-rail]:
  s.append(f'<rect x="{px}" y="{frame_bottom-fh}" width="{rail}" height="{fh}" fill="#7795a7" stroke="#314e60"/><rect x="{px+3*scale}" y="{frame_bottom-fh+3*scale}" width="{rail-6*scale}" height="{fh-6*scale}" fill="#f5f7f9"/>')
 text(ox,145,'LOWER STRINGER' if idx==0 else 'UPPER STRINGER',22);text(ox,190,f'Slope cut: {sup["cutAngleDegrees"]:.2f}°',20);text(ox,230,'Top cut horizontal',20);text(ox,275,'Pipe axis upright; hollow 4 mm walls',17);text(ox,325,'Support heights vary to meet fixed riser levels.',16)
 # Cross section inset, displaying true wall thickness in plan.
 cx=ox+320;cy=455;ss=1.3;s.append(f'<rect x="{cx}" y="{cy}" width="{150*ss}" height="{100*ss}" fill="#647f91"/><rect x="{cx+4*ss}" y="{cy+4*ss}" width="{(150-8)*ss}" height="{(100-8)*ss}" fill="#f5f7f9"/>');text(cx,cy+165,'150 mm along stringer',16);text(cx,cy+194,'100 mm across stair',16);text(ox,805,'Open RHS frame only; no tread board.',18)
text(40,912,'Angles generated from current member endpoints. Tube lengths, weld prep and joint reinforcement are not released fabrication details.',17);s.append('</svg>');(O/'tread-pipe-detail.svg').write_text('\n'.join(s))
t=(R/'scripts/staircase-isolated-template.html').read_text().replace('/*THREE*/',(R/'vendor/three.min.js').read_text()).replace('/*DATA*/',json.dumps(data,separators=(',',':')));(O/'staircase-viewer.html').write_text(t);(O/'README.md').write_text((R/'STAIR-P06-ANCHOR-CORRECTION.md').read_text()+'\n\n'+(R/'STAIR-POST-PLINTH-ALIGNMENT.md').read_text()+'\n\n'+(R/'STAIR-REVISION-86.md').read_text()+'\n\n'+(R/'STAIR-REVISION-84.md').read_text()+'\n\n'+(R/'STAIR-REVISION-82.md').read_text()+'\n\n'+(R/'STAIR-REVISION-76.md').read_text()+'\n\n'+(R/'STAIR-REVISION-75.md').read_text()+'\n\n'+(R/'STAIR-REVISION-74.md').read_text()+'\n\n'+(R/'STAIR-REVISION-73.md').read_text()+'\n\n'+(R/'STAIR-REVISION-72.md').read_text()+'\n\n'+(R/'STAIR-REVISION-71.md').read_text()+'\n\n'+(R/'STAIR-REVISION-69.md').read_text()+'\n\n'+(R/'STAIR-VIEW-REVISION-68.md').read_text()+'\n\n'+(R/'STAIR-REVISION-67.md').read_text())
with zipfile.ZipFile(O/'staircase-only-package.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in O.iterdir():
  if p.suffix in ['.html','.svg','.glb','.json','.md','.png']:z.write(p,p.name)
print(json.dumps({'isolatedObjects':len(objs),'hollowTreadSupports':len(steel['treadSupports']),'anchorGroups':len(steel['anchorGroups']),'anchorBolts':steel['anchorCount'],'GLBbytes':(O/'staircase-only.glb').stat().st_size}))
