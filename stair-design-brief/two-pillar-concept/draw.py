from pathlib import Path
from html import escape
P=Path(__file__).parent
s=[]
def add(x):s.append(x)
def text(x,y,t,size=18,fill='#193047',weight='normal'):
 for i,l in enumerate(t.split('\n')):add(f'<text x="{x}" y="{y+i*size*1.35}" font-family="Arial,sans-serif" font-size="{size}" fill="{fill}" font-weight="{weight}">{escape(l)}</text>')
def line(x,y,X,Y,c='#193047',w=2,dash=''):
 add(f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')
def rect(x,y,w,h,fill='#fff',stroke='#ced8df',dash=''):
 add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-dasharray="{dash}"/>')
def poly(ps,fill,stroke='#53697a',w=1):
 add('<polygon points="'+' '.join(f'{x},{y}' for x,y in ps)+f'" fill="{fill}" stroke="{stroke}" stroke-width="{w}"/>')
def begin(title,sub):
 s.clear();add('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1200" viewBox="0 0 1600 1200">');rect(0,0,1600,1200,'#f4f7fa');text(45,56,title,32,weight='bold');text(45,91,sub,18);text(45,1170,'MOKILA, HYDERABAD  •  13 SEP 2026  |  Concept only — member sizes, connections and geometry require engineering.',16)
def end(name):add('</svg>');(P/(name+'.svg')).write_text('\n'.join(s))
# Isometric diagram uses deliberately expanded north connector, highlighted in companion fit drawing.
begin('U-SHAPED FLOATING STEEL STAIR','Your support arrangement • exactly two MS posts and two anchoring zones • no ground support beneath the first tread')
rect(35,120,1000,865);rect(1055,120,510,865)
def p(x,z,h):return (875-0.16*x-0.115*z,820+0.025*x-0.045*z-0.12*h)
def seg(a,b,c='#263e50',w=9):line(*p(*a),*p(*b),c,w)
def slab(x,z,h,dx,dz,col='#b9cad5'):
 poly([p(x,z,h),p(x+dx,z,h),p(x+dx,z+dz,h),p(x,z+dz,h)],col)
# beams are symbolic, not surveyed locations
seg((980,0,-152),(980,2750,-152),'#baa990',24)
seg((0,2250,-152),(2680,2250,-152),'#baa990',24)
# wall patch behind south landing
poly([p(1680,0,0),p(2850,0,0),p(2850,0,2300),p(1680,0,2300)],'#e2e7ec')
r=163.5
# treads and platforms
for i in range(6):slab(i*280,0,(i+1)*r,280,1000)
slab(1680,0,7*r,1000,1000,'#87bdcd')
for i in range(3):slab(1680,1000+i*250,(8+i)*r,1000,250,'#d9edf1')
slab(1680,1750,11*r,1000,1000,'#87bdcd')
for i in range(8):slab(1680-(i+1)*280,1750,(12+i)*r,280,1000)
slab(-1100,1750,3270,540,1000,'#d5dde3')
# support spines
seg((140,500,r-120),(1820,500,7*r-120))
seg((1820,500,7*r-120),(2180,500,7*r-120))
seg((2180,500,7*r-120),(2180,2250,11*r-120),'#c97530',12)
seg((2180,2250,11*r-120),(-560,2250,3270-120))
# two posts only
seg((980,500,-152.4),(980,500,4*r-120),'#dc7138',17)
seg((2180,2250,-152.4),(2180,2250,11*r-120),'#dc7138',17)
# wall anchoring transfer under L1
seg((2180,0,7*r-120),(2180,500,7*r-120),'#7d51aa',11)
# guards conceptual outer edge
path=[(0,1000,r+1000),(1680,1000,7*r+1000),(1680,1750,11*r+1000),(-560,1750,3270+1000)]
for a,b in zip(path,path[1:]):seg(a,b,'#7b909e',3)
for x,z,h in path:seg((x,z,h-1000),(x,z,h),'#7b909e',2)
# callouts in fixed open zones
text(65,157,'01  SUPPORT AXONOMETRIC',22,weight='bold')
text(65,190,'Schematic: expanded turn shown to explain your load path.',17)
for label,pt,xy in [('C1 • post at tread 4',(980,500,450),(660,980)),('A1 • guest-wall anchoring',(2180,0,1024),(66,850)),('C2 • second platform post',(2180,2250,1300),(70,620)),('A2 • first-floor RC beam',(-560,2250,3270),(540,255))]:
 q=p(*pt);line(*q,*xy,'#8c9aa5',1.5);text(xy[0],xy[1]-9,label,18,weight='bold')
text(430,735,'L1',20,'#087f8c','bold');text(150,515,'L2',20,'#087f8c','bold')
text(755,899,'START',21,'#087f8c','bold');text(713,927,'First tread clear\nof floor',17)
text(65,1020,'READING THE PROPOSAL',21,weight='bold')
text(65,1055,'Ground → west flight → L1 → three rising treads → L2 → east return → first floor.',21)
text(65,1093,'L1 and L2 are at different heights. The orange connecting beam slopes upward; it is not a level landing beam.',18)
text(1080,162,'02  FOUR SUPPORT ZONES',23,weight='bold')
y=208
for h,b in [('C1  /  EAST PLINTH BEAM','MS post below tread 4 (tread 3 optional).\nLower spine cantilevers back to tread 1.\nExact post axis follows the beam survey.'),('A1  /  GUEST-BEDROOM SIDE','Anchor the first turning platform to a\nverified RC support / designed connection.\nDo not rely on the 100 mm masonry wall.'),('C2  /  NORTH PLINTH BEAM','MS post beneath the second platform.\nReceives the rising turn beam and\nthe start of the upper-flight spine.'),('A2  /  FIRST-FLOOR BEAM','Upper spine anchored to verified RC beam.\nConnection location and arrival landing\nmust be resolved with the slab opening.')]:
 text(1080,y,h,20,'#087f8c','bold');text(1080,y+32,b,18);y+=151
text(1080,831,'BURIED RC BEAMS',19,weight='bold');text(1080,863,'225 wide × 609.6 deep (owner data)\nTop −152.4 / bottom −762 below GF.\nTan paths show beam roles only;\ntheir plan positions are not surveyed.',17)
end('01-support-diagram')
# actual model plan with retained geometry footprint
begin('MODEL POSITION & FIT CHECK','North up • west is LEFT (+X) • east is RIGHT (−X) • millimetres • current start retained')
rect(35,130,930,820);rect(990,130,575,820)
ox,oy=880,820;scale=.17
def q(x,z):return(ox-(x-3425)*scale,oy-(z-3745)*scale)
def box(x,z,w,h,fill,stroke='#738594',dash=''):
 a,b=q(x+w,z+h);rect(a,b,w*scale,h*scale,fill,stroke,dash)
text(65,169,'03  CURRENT MODEL REFERENCE PLAN',23,weight='bold')
box(3425,3745,3250,2350,'#eaf5fa','#1686ad','8 5')
box(6675,3745,1000,2252,'#fbe6dd','#cb755d')
box(4550,3645,3125,100,'#a6b3bd');box(3525,5997,4150,100,'#a6b3bd')
# lower old flight six modules
for i in range(6):box(4265+i*280,3745,280,1000,'#c8dce5')
for i in range(9):box(3285+i*280,4995,280,1000,'#c8dce5')
# turn envelope dashed (not redesign)
box(5945,3745,1680,2250,'none','#da723c','6 4')
for name,x,z,w,h in [('P05',3200,3580,450,230),('P06',7595,3360,230,450),('P07',7375,5882,450,230)]:
 box(x,z,w,h,'#344c60');a,b=q(x+w/2,z+h/2);text(a-18,b-30,name,16,weight='bold')
# arrows
for a,b in [((4500,4245),(5700,4245)),((6500,4250),(6500,5495)),((5700,5495),(4000,5495))]:
 x,y=q(*a);X,Y=q(*b);line(x,y,X,Y,'#087f8c',4);import math
 ang=math.atan2(Y-y,X-x);poly([(X,Y),(X-17*math.cos(ang-.4),Y-17*math.sin(ang-.4)),(X-17*math.cos(ang+.4),Y-17*math.sin(ang+.4))],'#087f8c','#087f8c')
text(402,602,'CLOCKWISE',19,'#087f8c','bold')
text(75,256,'N ↑',27,weight='bold');text(75,295,'W ← → E',19);text(470,388,'Living partition: south face Z=5997',17)
text(160,440,'P07 clashes with\nold turn envelope',16,'#ac492b')
text(660,880,'START X=4265\nZ=3745–4745',17,'#087f8c','bold')
a,b=q(4265,3745);line(a,b,690,847,'#087f8c',2)
text(596,930,'Guest doorway X=3650–4550',16)
text(125,915,'Guest-bedroom north wall\nA1 is on this side of the stair',17)
text(480,470,'Opening: 3250 E–W × 2350 N–S',17,'#1686ad')
text(1015,170,'04  WHAT DOES NOT YET FIT',23,weight='bold')
text(1015,214,'Two full platforms + three straight treads',19,'#ac492b','bold')
text(1015,247,'At 1000 mm platform depth and 250 going:\n1000 + 3 × 250 + 1000 = 2750 N–S.\nGround zone is only 2252 before deductions.\nShortfall = 498 mm, before rails / tolerances.\nThree winders would need a different turn\nand verified walking-line geometry.',18)
text(1015,429,'Slab headroom is unresolved',19,'#ac492b','bold')
text(1015,462,'Current turn reaches X=7625; opening\nstops at X=6675 (950 mm overlap).\nUsing the illustrative schedule below:\nsoffit 3070 − L1 1144.5 = 1925.5;\nsoffit 3070 − L2 1798.5 = 1271.5.\nThese are inadequate where slab remains.',18)
text(1015,644,'Anchoring and clearances',19,weight='bold')
text(1015,677,'“West bedroom wall” is interpreted as the\nguest wall beside the west turn. In the model\nthat is the guest bedroom’s NORTH wall.\nSurvey A1’s RC support, C1/C2 beam axes,\nguest door swing, rails, upper stair clearance\nand A2’s beam. No changes applied.',18)
text(65,994,'ILLUSTRATIVE LEVEL COUNT — FOR SUPPORT EXPLANATION ONLY',21,weight='bold')
text(65,1030,'20 rises × 163.5 = 3270. Six lower treads → L1 at rise 7 (+1144.5); three connector treads → L2 at rise 11 (+1798.5);',18)
text(65,1061,'eight upper treads → floor at rise 20 (+3270). This is 17 treads + 2 platforms + floor arrival, not a validated stair layout.',18)
text(65,1105,'BLUE DASH = slab opening  |  ORANGE = existing turn / slab conflict  |  GREY = retained structure  |  TEAL = ascent',17)
end('02-position-and-fit')
