"""Render actual R90 model geometry for review; no browser workaround."""
from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-shaft';D=json.loads((O/'lift-shaft-model.json').read_text());bx,bz=D['buildingOrigin']
font='/System/Library/Fonts/Supplemental/Arial.ttf';im=Image.new('RGB',(1700,1800),'#eef2f5');dr=ImageDraw.Draw(im)
def text(x,y,s,n=24,c='#243442'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
text(55,35,'R93 — STEEL LIFT / EXISTING RCC HOUSE BEAMS',37)
text(55,93,'1780 × 1500 mm finished-clear reference • 4 stops • Visible J1–J6 connection concepts',23)
text(55,143,'Architectural model approved. All sections, plates, bolts, welds and concrete sizes remain uncalculated.',21,'#b34435')
for i,(s,c) in enumerate([('BLUE  Four new steel columns, rings and braces','#1f75b8'),('ORANGE  House columns / single P11–P12 beam','#c35f1c'),('GREY  Hollow concrete pit / plinth base','#737570'),('TEAL  Added access slabs / landing edge beams','#288a7b'),('GOLD  First-floor widening | PINK  weld locations','#af7c13')]):text(55,207+i*37,s,22,c)
def project(p):
 x,y,z=p;x-=bx+7.075;z-=bz+12.1
 return (1020+77*(.78*x+.62*z),1440-77*y+77*(.24*x-.3*z))
faces=[]
for o in D['objects']:
 if o['role'] in ['enclosure','slabs']:continue
 if 'vertices' in o:v=o['vertices'];ff=o['faces']
 elif 'poly' in o:
  N=len(o['poly']);v=[(x,o['y'],z) for x,z in o['poly']]+[(x,o['y']+o['h'],z) for x,z in o['poly']];ff=[list(range(N)),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c=math.cos(a);s=math.sin(a)
  v=[(x+dx*c+dz*s,y+dy,z-dx*s+dz*c) for dx,dy,dz in [(-w/2,-h/2,-d/2),(w/2,-h/2,-d/2),(w/2,-h/2,d/2),(-w/2,-h/2,d/2),(-w/2,h/2,-d/2),(w/2,h/2,-d/2),(w/2,h/2,d/2),(-w/2,h/2,d/2)]];ff=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[0,3,2,1]]
 for i,f in enumerate(ff):
  pp=[v[j] for j in f];dep=sum(-.62*p[0]+.78*p[2]+.35*p[1] for p in pp)/len(pp);fac=[.76,.86,.90,.7,1.08,.6][i%6];col=tuple(min(255,int(t*255*fac)) for t in D['materials'][o['role']][:3]);faces.append((dep,[project(p) for p in pp],col))
for _,pp,c in sorted(faces,key=lambda t:t[0]):dr.polygon(pp,fill=c,outline=tuple(int(t*.7) for t in c))
for n,x,z in [('S1',5.925,11.287),('S2',5.925,13.367),('S3',7.725,13.367),('S4',7.725,11.287)]:
 X,Y=project((bx+x,14.9,bz+z));text(X,Y,n,19)
for n,y in [('Pit floor',-.726),('Ground',.624),('First',3.87),('Second',7.02),('Terrace',10.17),('Overhead underside',14.37)]:
 X,Y=project((bx+8.075,y,bz+13.717));dr.line((X+5,Y,1650,Y),fill='#a9b4bf',width=2);text(1410,Y-22,n,20);text(1410,Y+5,f'{y:+.3f} m',18)
text(55,455,'Included in main villa',27)
for i,s in enumerate(['4 independent steel columns; P12 retained','Existing P11–P12 RCC beams at all floors','West / north X bracing; east entrances clear','Base plates, bolts, nuts and washers','Steel end / splice / gusset joint concepts','Pink weld markers; weld sizes not specified','Grey RCC shell / base and plinth pedestals','1350 mm hollow pit below ground landing','4200 mm overhead above terrace stop','Old lift frame and doors removed','L-shaped nominal 1200 mm access extension','Parking roof notch resized around shaft']):text(55,507+i*37,s,21)
text(55,1040,'Required before fabrication',27)
for i,s in enumerate(['Confirm selected OTIS / KONE supplier','Obtain GA, reactions and rail-bracket positions','Reconcile 9546 mm travel vs quote 10500','Engineer complete steel / concrete load paths','Resolve P12 footing / pit-wall interface','Design deck support, guards and thresholds','Confirm fire enclosure and lifting equipment']):text(55,1090+i*37,s,21)
text(55,1640,'Main car 1 clashes with the enlarged landing; separate two-car east-bay study prepared.',22,'#b34435')
text(55,1680,'Structural geometry is illustrative. No fabrication sizes or accessible-route compliance are certified.',22)
text(55,1720,'Owner approved the enlarged northern shaft Vastu uncertainty; traditional guidance is not scientific validation.',21)
im.save(O/'lift-shaft-preview.png');print('Rendered actual main-model lift extraction.')
