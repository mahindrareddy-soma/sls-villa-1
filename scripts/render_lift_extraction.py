from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-shaft';D=json.loads((O/'lift-shaft-model.json').read_text());im=Image.new('RGB',(1500,1500),'#eef2f5');dr=ImageDraw.Draw(im)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def f(n):return ImageFont.truetype(font,n)
def text(x,y,s,size=24,fill='#243442'):dr.text((x,y),s,font=f(size),fill=fill)
text(65,45,'LIFT SHAFT — P11–P12 BEAMS / ALL FLOORS',38);text(65,101,'1780 mm entrance width × 1500 mm depth | four stops | frame exposed',23)
text(65,152,'BLUE  Added lift columns and ring beams',23,'#1f75b8');text(65,190,'ORANGE  Attached house columns and original balcony profiles',23,'#c35f1c');text(65,228,'TEAL  Added lift-access connections | GOLD  First-floor widening',23,'#288a7b')
bx,bz=D['buildingOrigin'];faces=[]
def project(p):
 x,y,z=p;x-=bx+7.075;z-=bz+11.797
 return (970+68*(.78*x+.62*z),1250-68*y+68*(.24*x-.3*z))
for o in D['objects']:
 if o['role'] not in ['lift','house','balconies','connections','ground','adjustment']:continue
 if 'poly' in o:
  verts=[(x,o['y'],z) for x,z in o['poly']]+[(x,o['y']+o['h'],z) for x,z in o['poly']]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c=math.cos(a);s=math.sin(a)
  verts=[(x+dx*c+dz*s,y+dy,z-dx*s+dz*c) for dx,dy,dz in [(-w/2,-h/2,-d/2),(w/2,-h/2,-d/2),(w/2,-h/2,d/2),(-w/2,-h/2,d/2),(-w/2,h/2,-d/2),(w/2,h/2,-d/2),(w/2,h/2,d/2),(-w/2,h/2,d/2)]]
 for i,ids in enumerate([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[0,3,2,1]]):
  points=[verts[j] for j in ids];depth=sum(-.62*p[0]+.78*p[2]+.35*p[1] for p in points)/4
  base=(31,117,184) if o['role']=='lift' else ((255,184,31) if o['role']=='adjustment' else ((40,153,134) if o['role']=='connections' else (230,107,31)));factor=[.76,.86,.9,.7,1.08,.6][i];color=tuple(min(255,int(v*factor)) for v in base)
  faces.append((depth,[project(p) for p in points],color))
for _,p,c in sorted(faces,key=lambda t:t[0]):dr.polygon(p,fill=c,outline=tuple(int(v*.65) for v in c))
for n,c in {'L01':(6.44,11.022),'L02':(6.44,12.572),'L03':(7.71,12.572),'P12':(7.6,11.022),'P11':(3.585,11.022)}.items():
 y=13.25 if n!='P11' else 10.35;x,z=c;X,Y=project((bx+x,y,bz+z));dr.rectangle((X-9,Y-9,X+50,Y+24),fill='white');text(X,Y-5,n,20)
for beam_y in [.6,3.87,7.02,10.17]:
 X,Y=project((bx+5.0,beam_y-.35,bz+11.022));text(X-65,Y+15,'P11–P12 beam',19)
for n,y in [('Ground',.624),('First',3.87),('Second',7.02),('Terrace',10.17),('Overhead',13.02)]:
 _,Y=project((bx+7.825,y,bz+12.687));dr.line((1190,Y,1330,Y),fill='#a8b6c1',width=2);text(1200,Y-27,n,19);text(1200,Y+3,f'+{y:.3f} m',17)
text(65,320,'First-floor adjustment highlighted',25)
for i,s in enumerate(['• Three added columns: L01 / L02 / L03','• Shared existing P12 house column','• P12 extension to lift overhead','• Five levels of lift ring beams','• Existing P11 for house context','• Even first balcony / gold addition','• P11–P12 beams at all four floors','• Full ground balcony span shown']):text(65,373+i*39,s,21)
text(65,1390,'Conceptual framing only. Existing member sizes retained; equipment fit, P12 capacity, foundations',20);text(65,1426,'and connections require engineering. Balcony profiles corrected; lift and approved Vastu arrangement retained.',20)
im.save(O/'lift-shaft-preview.png')
