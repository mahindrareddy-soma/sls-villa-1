"""Static technical axonometric from exact isolated mesh geometry, no browser."""
from pathlib import Path
import json,math,html,sys
metric76="--metric" in sys.argv
R=Path(__file__).resolve().parent.parent;O=R/'output/staircase-only';d=json.loads((O/'staircase-model.json').read_text());s=['<svg xmlns="http://www.w3.org/2000/svg" width="1700" height="1100" viewBox="0 0 1700 1100"><rect width="1700" height="1100" fill="#f4f7f9"/>']
def txt(x,y,t,n=19,color='#263f50'):
 s.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="Arial,sans-serif" font-size="{n}">{html.escape(t)}</text>')
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return [x-y for x,y in zip(a,b)]
def norm(a):q=math.sqrt(dot(a,a));return [x/q for x in a]
def cross(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
target=[2,1.30,1];eye=norm([-6,4,-7]);right=norm(cross([0,1,0],eye));up=cross(eye,right)
def project(v):v=sub(v,target);return [600+dot(v,right)*165,610-dot(v,up)*165]
def rotate(v,q):
 x,y,z,w=q;a=cross([x,y,z],v);b=cross([x,y,z],a);return [v[i]+2*(w*a[i]+b[i]) for i in range(3)]
boxv=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]];boxf=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]
polys=[]
for o in d['objects']:
 if metric76 and o.get('role')=='landing-frame':continue
 if not metric76 and o.get('defaultVisible') is False:continue
 if 'vertices' in o:v=o['vertices'];fs=o['faces']
 else:
  v=[]
  for a in boxv:
   p=[a[i]*o['s'][i] for i in range(3)]
   if o.get('quat'):p=rotate(p,o['quat'])
   v.append([p[i]+o['p'][i] for i in range(3)])
  fs=boxf
 color=d['materials'][o['mat']];alpha=.16 if o.get('role')=='concrete' else (.18 if o['kind']=='beam-reference' else 1)
 for f in fs:
  vv=[v[i] for i in f];n=cross(sub(vv[1],vv[0]),sub(vv[2],vv[0]));mag=math.sqrt(dot(n,n))
  if mag<1e-12:continue
  n=[x/mag for x in n];shade=.68+.32*abs(dot(n,norm([-2,6,-3])));c='#'+''.join(f'{max(0,min(255,int(q*shade*255))):02x}' for q in color[:3]);depth=sum(dot(sub(p,target),eye) for p in vv)/len(vv)
  polys.append((depth,vv,c,alpha))
for depth,v,c,a in sorted(polys,key=lambda p:p[0]):
 points=' '.join(f'{x:.2f},{y:.2f}' for x,y in [project(p) for p in v]);s.append(f'<polygon points="{points}" fill="{c}" fill-opacity="{a}" stroke="#405768" stroke-opacity="{.22 if a<1 else .32}" stroke-width=".5"/>')
txt(40,48,'STEEL STAIR · VILLA 01 PLINTH-ALIGNED POSTS',29);txt(40,85,'125 × 125 × 6 SHS main members · 100 × 150 × 4 RHS tread supports · steel only',20)
def callout(name,v,x,y):
 a,b=project(v);s.append(f'<path d="M{a:.2f},{b:.2f} L{x},{y+8}" stroke="#aa723d" stroke-width="1.5" fill="none"/>');txt(x,y,name,17)
callout('P06 face plate / 4 anchors',[7.710-3.425,d['steel']['beamCentreGF'],.121],75,825)
callout('P07 end plate / 4 anchors',[d['steel']['beamLineLocalX']-3.425,d['steel']['beamCentreGF'],2.187],925,275)
callout('C1 base / 4 anchors',[d['steel']['C1PostXZ'][0]-3.425,-.1464,.550],65,920)
callout('CP base / 4 anchors',[d['steel']['centralPostXZ'][0]-3.425,-.1464,1.151],830,935)
callout('Upper RC beam + bolted / welded plate',[.121,3.070,1.689],75,190)
for i,t in enumerate(['OWNER STEEL SIZES','Beam / stringers / two posts:','125 ×125 mm SHS, 6 mm wall','Tread supports:','100 ×150 mm RHS, 4 mm wall;','Step frames: 20 × 40 × 3 mm','CUTS & CONNECTIONS','150 mm side follows stringer','Bottom cut follows slope','Two middle rails per step','90° landing branches',('Landing: 20 × 40 × 3 mm' if metric76 else 'Landing: 50 ×100 mm RHS / 3 mm'),'','SHOWN FOR REVIEW','P06 / P07 concrete pillars','Upper concrete anchor beam','Landing fits P06 NE / P07 south','Two posts: C1 + CP','','NO WALKING FINISHES','Open steel frames, no deck','','ENGINEERING PENDING','Plate / bolts / weld design','RC / plinth beam capacities']):txt(1230,155+i*31,t,19 if i in [0,6,13,19,22] else 17)
txt(40,1050,'Transparent concrete is context. Member sizes follow owner intent; plates, anchors, welds and RC envelopes are illustrative.',17);s.append('</svg>');(O/('steel-assembly-metric.svg' if metric76 else 'steel-assembly.svg')).write_text('\n'.join(s))
