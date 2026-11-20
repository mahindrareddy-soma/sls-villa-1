from pathlib import Path
import json,math
from PIL import Image,ImageDraw,ImageFont
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());q=m['northParkingRevision27'];p=m['plot'];px,pz=m['buildingOrigin'];hn=pz+m['depth']+.0532;hw=px+m['width']+.0532
im=Image.new('RGB',(1450,1130),'#f6f3ec');d=ImageDraw.Draw(im)
def f(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
def pt(x,z):return 60+x*51,890-(z-10)*51
def poly(v,fill,outline='#5e6a61',width=2):d.polygon([pt(*a) for a in v],fill=fill);d.line([pt(*a) for a in v+[v[0]]],fill=outline,width=width)
def rect(v,fill,outline='#5e6a61'):
 xa,zs,xb,zn=v;poly([(xa,zs),(xb,zs),(xb,zn),(xa,zn)],fill,outline)
d.text((50,30),'Villa · north parking and gates',font=f(33),fill='#25352d');d.text((50,80),'NORTH ↑   EAST ←   WEST →     Three compact cars at the plot edge',font=f(20),fill='#5b665e')
front=lambda x:p[3][1]+(p[2][1]-p[3][1])*x/p[2][0]
poly([(0,10),(14.49,10),p[2],p[3]],'#d0dabe')
poly([p[3],p[2],(p[2][0],p[2][1]+1.0),(0,p[3][1]+1.0)],'#aeb3ae')
for o in m['objects']:
 if o['name']=='R26 Main entrance steps outside deck':
  x,y,z=o['p'];w,h,dep=o['s'];rect([x-w/2,z-dep/2,x+w/2,z+dep/2],'#abab9c')
 if o['name']=='R26 Solid main entrance landing':poly(o['poly'],'#b18b5f')
 if o['name'].startswith(('R27','R25 Northeast','R25 East planting','R25 North planting')) and 'poly' in o:
  c=tuple(int(a*255) for a in m['materials'][o['mat']][:3]);poly(o['poly'],c)
rect([px,10,hw,hn],'#e6e1d5')
d.text(pt(px+1.8,hn-.6),'HOUSE · north facade',font=f(23),fill='#38473d')
# Canopy footprint dashed segments; no opaque roof hides the parking plan.
a,b=q['canopy']['xInterval'];rp=[(a,hn),(b,hn),(b,front(b)-.01),(a,front(a)-.01)]
for v,w in zip(rp,rp[1:]+rp[:1]):
 A=pt(*v);B=pt(*w);length=math.dist(A,B);n=max(1,int(length/10))
 for i in range(0,n,2):
  t=i/n;u=min((i+1)/n,1);d.line((A[0]+(B[0]-A[0])*t,A[1]+(B[1]-A[1])*t,A[0]+(B[0]-A[0])*u,A[1]+(B[1]-A[1])*u),fill='#4d6b77',width=3)
for bay in q['bays']:
 xa,zs,xb,zn=bay['bounds'];rect(bay['bounds'],'#b9b8ae','#fffdf5');cx=(xa+xb)/2;cz=(zs+zn)/2
 rect([cx-.875,cz-2.1,cx+.875,cz+2.1],['#d7dad7','#496879','#9c6150'][bay['number']-1],'#34483c')
 rect([cx-.68,cz-1.0,cx+.68,cz+1.1],'#859c9f')
 d.text(pt(cx-.22,cz+.18),str(bay['number']),font=f(25),fill='#ffffff')
# Solid wall and distinct timber gates along original north line.
pa,pb=q['pedestrianGate']['xInterval'];va,vb=q['vehicleGate']['xInterval']
for a,b in [(0,pa),(pb,va),(vb,p[2][0])]:d.line([pt(a,front(a)),pt(b,front(b))],fill='#4e5d50',width=8)
for a,b in [(pa,pb),(va,vb)]:d.line([pt(a,front(a)),pt(b,front(b))],fill='#915f3e',width=8)
for i in range(7):
 x=va+(vb-va)*i/6;xx,yy=pt(x,front(x));d.ellipse((xx-3,yy-3,xx+3,yy+3),fill='#ead9bd')
# Main entrance centreline ends at pedestrian gate.
c=q['pedestrianGate']['centreX'];d.line([pt(c,hn),pt(c,front(c))],fill='#526b4b',width=2)
d.text(pt(c-.9,front(c)+.65),'1.2 m gate',font=f(18),fill='#25352d')
d.text(pt(10.0,front(10.0)+.8),'8.1 m vehicle gate',font=f(20),fill='#25352d')
d.text(pt(11.65,15.5),'EV / cycles',font=f(18),fill='#25352d');d.text(pt(11.65,15.07),'reserved area',font=f(16),fill='#25352d')
d.text(pt(7.03,16.12),'Shoes',font=f(15),fill='#25352d')
# Tight strip annotated outside illustration.
x0=950;y=165
for text,size,gap in [('PARKING',25,48),('3 bays: 2.66 × 4.50 m',21,36),('Illustrated cars: 1.75 × 4.20 m',18,65),('GATES',25,48),('Pedestrian: 1.20 m clear',20,35),('Exactly aligned to main door',18,40),('Vehicles: 8.10 m clear',20,35),('Folding leaves shown closed',18,65),('UTILITY SPACE',25,48),('Reserved behind parking',20,35),('and beyond northwest corner',18,40),('Middle-bay rear gap: 646 mm',18,35),('No continuous storage strip',18,65),('CANOPY',25,48),('Dashed blue outline',20,35),('Attached to house north wall',18,35),('Covers the vehicle gate',18,35),('Northeast deck stays open',18,45)]:
 d.text((x0,y),text,font=f(size),fill='#25352d');y+=gap
# Crop irrelevant southern model while retaining context.
d.text((50,1035),'North boundary wall: 600 mm high · Vehicle turning, folding-gate travel and canopy structure require detailed design.',font=f(18),fill='#59665e')
d.text((50,1070),'Utility areas are provisions; charger, shoe rack and cycle equipment are not installed in this revision.',font=f(18),fill='#59665e')
im.save(r/'output/north-parking-revision-27-plan.png')
