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
begin('18-RISER STAIR / ONE STEP BETWEEN LANDINGS','3270 mm rise • 181.7 mm equal risers • 280 mm treads • two MS posts and two anchoring zones')
rect(35,120,1000,865);rect(1055,120,510,865)
def p(x,z,h):return (875-0.16*x-0.115*z,820+0.025*x-0.045*z-0.12*h)
def seg(a,b,c='#263e50',w=9):line(*p(*a),*p(*b),c,w)
def slab(x,z,h,dx,dz,col='#b9cad5'):
 poly([p(x,z,h),p(x+dx,z,h),p(x+dx,z+dz,h),p(x,z+dz,h)],col)
# beams are symbolic, not surveyed locations
seg((980,0,-152),(980,2280,-152),'#baa990',24)
seg((0,1780,-152),(2680,1780,-152),'#baa990',24)
# wall patch behind south landing
poly([p(1680,0,0),p(2850,0,0),p(2850,0,2300),p(1680,0,2300)],'#e2e7ec')
r=3270/18
# treads and platforms
for i in range(6):slab(i*280,0,(i+1)*r,280,1000)
slab(1680,0,7*r,1000,1000,'#87bdcd')
for i in range(1):slab(1680,1000+i*280,(8+i)*r,1000,280,'#d9edf1')
slab(1680,1280,9*r,1000,1000,'#87bdcd')
for i in range(8):slab(1680-(i+1)*280,1280,(10+i)*r,280,1000)
slab(-1100,1280,3270,540,1000,'#d5dde3')
# support spines
seg((140,500,r-120),(1820,500,7*r-120))
seg((1820,500,7*r-120),(2180,500,7*r-120))
seg((2180,500,7*r-120),(2180,1780,9*r-120),'#c97530',12)
seg((2180,1780,9*r-120),(-560,1780,3270-120))
# two posts only
seg((980,500,-152.4),(980,500,4*r-120),'#dc7138',17)
seg((2180,1780,-152.4),(2180,1780,9*r-120),'#dc7138',17)
# wall anchoring transfer under L1
seg((2180,0,7*r-120),(2180,500,7*r-120),'#7d51aa',11)
# guards conceptual outer edge
path=[(0,1000,r+1000),(1680,1000,7*r+1000),(1680,1280,9*r+1000),(-560,1280,3270+1000)]
for a,b in zip(path,path[1:]):seg(a,b,'#7b909e',3)
for x,z,h in path:seg((x,z,h-1000),(x,z,h),'#7b909e',2)
# callouts in fixed open zones
text(65,157,'01  SUPPORT AXONOMETRIC',22,weight='bold')
text(65,190,'Requested arrangement shown; fit conflicts remain (sheet 02).',17)
for label,pt,xy in [('C1 • post at tread 4',(980,500,450),(660,980)),('A1 • guest-wall anchoring',(2180,0,1024),(66,850)),('C2 • second platform post',(2180,1780,1300),(70,620)),('A2 • first-floor RC beam',(-560,1780,3270),(540,255))]:
 q=p(*pt);line(*q,*xy,'#8c9aa5',1.5);text(xy[0],xy[1]-9,label,18,weight='bold')
text(430,735,'L1 / rise 7',20,'#087f8c','bold');text(150,515,'L2 / rise 9',20,'#087f8c','bold')
text(755,899,'START',21,'#087f8c','bold');text(713,927,'First tread clear\nof floor',17)
text(65,1020,'READING THE PROPOSAL',21,weight='bold')
text(65,1055,'Ground → west flight → L1 → one rising tread → L2 → east return → first floor.',21)
text(65,1093,'L1 and L2 are at different heights. The orange connecting beam slopes upward; it is not a level landing beam.',18)
text(1080,162,'02  FOUR SUPPORT ZONES',23,weight='bold')
y=208
for h,b in [('C1  /  EAST PLINTH BEAM','MS post below tread 4 (tread 3 optional).\nLower spine cantilevers back to tread 1.\nExact post axis follows the beam survey.'),('A1  /  GUEST-BEDROOM SIDE','Anchor the first turning platform to a\nverified RC support / designed connection.\nDo not rely on the 100 mm masonry wall.'),('C2  /  NORTH PLINTH BEAM','MS post beneath the second platform.\nReceives the rising turn beam and\nthe start of the upper-flight spine.'),('A2  /  FIRST-FLOOR BEAM','Upper spine anchored to verified RC beam.\nConnection location and arrival landing\nmust be resolved with the slab opening.')]:
 text(1080,y,h,20,'#087f8c','bold');text(1080,y+32,b,18);y+=151
text(1080,831,'BURIED RC BEAMS',19,weight='bold');text(1080,863,'225 wide × 609.6 deep (owner data)\nTop −152.4 / bottom −762 below GF.\nTan paths show beam roles only;\ntheir plan positions are not surveyed.',17)
end('01-support-diagram')
# actual model plan with retained geometry footprint
begin('18-RISER PROPOSAL / POSITION & FIT','North up • west is LEFT (+X) • east is RIGHT (−X) • millimetres • current start retained')
rect(35,130,930,820);rect(990,130,575,820)
ox,oy=880,820;scale=.17
def q(x,z):return(ox-(x-3425)*scale,oy-(z-3745)*scale)
def box(x,z,w,h,fill,stroke='#738594',dash=''):
 a,b=q(x+w,z+h);rect(a,b,w*scale,h*scale,fill,stroke,dash)
text(65,169,'03  PROPOSED PLAN OVER MODEL LIMITS',23,weight='bold')
box(3425,3745,3250,2350,'#eaf5fa','#1686ad','8 5')
box(6675,3745,1000,2252,'#fbe6dd','#cb755d')
box(4550,3645,3125,100,'#a6b3bd');box(3525,5997,4150,100,'#a6b3bd')
# lower old flight six modules
for i in range(6):box(4265+i*280,3745,280,1000,'#c8dce5')
for i in range(8):box(3705+i*280,5025,280,1000,'#c8dce5')
box(5945,3745,1000,1000,'#87bdcd')
box(5945,4745,1000,280,'#d9edf1')
box(5945,5025,1000,1000,'#87bdcd')
box(3425,5025,280,1000,'none','#7d51aa','4 3')
# turn envelope dashed (not redesign)
box(5945,3745,1000,2280,'none','#da723c','6 4')
for name,x,z,w,h in [('P05',3200,3580,450,230),('P06',7595,3360,230,450),('P07',7375,5882,450,230)]:
 box(x,z,w,h,'#344c60');a,b=q(x+w/2,z+h/2);text(a-18,b-30,name,16,weight='bold')
# arrows
for a,b in [((4500,4245),(5700,4245)),((6500,4250),(6500,5495)),((5700,5495),(4000,5495))]:
 x,y=q(*a);X,Y=q(*b);line(x,y,X,Y,'#087f8c',4);import math
 ang=math.atan2(Y-y,X-x);poly([(X,Y),(X-17*math.cos(ang-.4),Y-17*math.sin(ang-.4)),(X-17*math.cos(ang+.4),Y-17*math.sin(ang+.4))],'#087f8c','#087f8c')
text(402,602,'CLOCKWISE',19,'#087f8c','bold')
text(75,256,'N ↑',27,weight='bold');text(75,295,'W ← → E',19);text(470,388,'Living partition: south face Z=5997',17)
text(160,440,'P07 retained; new turn\n430 mm east of its face',16,'#ac492b')
text(660,880,'START X=4265\nZ=3745–4745',17,'#087f8c','bold')
a,b=q(4265,3745);line(a,b,690,847,'#087f8c',2)
text(596,930,'Guest doorway X=3650–4550',16)
text(125,915,'Guest-bedroom north wall\nA1 is on this side of the stair',17)
text(480,470,'Opening: 3250 E–W × 2350 N–S',17,'#1686ad')
text(1015,170,'04  WHAT DOES NOT YET FIT',23,weight='bold')
text(1015,214,'Two full platforms + ONE straight tread',19,'#ac492b','bold')
text(1015,247,'1000 + 280 + 1000 = 2280 mm N–S.\nGround available 2252: short by 28 mm.\nFirst-floor wall envelope 2202: short by 78.\nThese exclude rails / supports / tolerances.\nDo not move the wall or narrow the stair\nwithout a revised, checked proposal.',18)
text(1015,429,'Slab headroom is unresolved',19,'#ac492b','bold')
text(1015,462,'New turn west edge X=6945; opening\nstops at X=6675: 270 mm slab overlap.\nAt the slab-covered platform edges:\nL1 headroom = 3070 − 1271.7 = 1798.3;\nL2 headroom = 3070 − 1635 = 1435.\nBoth remain inadequate.',18)
text(1015,644,'Anchoring and clearances',19,weight='bold')
text(1015,677,'Purple dashed strip: 280 mm arrival gap\nbetween top riser X=3705 and opening\nedge X=3425. A2 / arrival needs design.\nGuest door swing and upper stair remain\nunverified. C1/C2 bases need beam survey.\nExisting model and structures unchanged.',18)
text(65,994,'ILLUSTRATIVE LEVEL COUNT — FOR SUPPORT EXPLANATION ONLY',21,weight='bold')
text(65,1030,'18 rises × 181.666… = 3270. Six lower treads → L1 at rise 7 (+1271.7); ONE tread at rise 8 (+1453.3) → L2 at rise 9 (+1635);',18)
text(65,1061,'eight upper treads → floor at rise 18 (+3270). Total: 15 separate treads + 2 platforms + floor arrival. Fit is not yet resolved.',18)
text(65,1105,'BLUE DASH = slab opening  |  ORANGE = proposed turn / slab conflict  |  GREY = retained structure  |  TEAL = ascent',17)
end('02-position-and-fit')
