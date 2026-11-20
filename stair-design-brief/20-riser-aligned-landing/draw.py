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
begin('20-RISER STAIR / ONE STEP BETWEEN LANDINGS','3270 mm rise • 163.5 mm equal risers • 280 mm treads • two MS posts and two anchoring zones')
rect(35,120,1000,865);rect(1055,120,510,865)
def p(x,z,h):return (875-0.16*x-0.115*z,820+0.025*x-0.045*z-0.12*h)
def seg(a,b,c='#263e50',w=9):line(*p(*a),*p(*b),c,w)
def slab(x,z,h,dx,dz,col='#b9cad5'):
 poly([p(x,z,h),p(x+dx,z,h),p(x+dx,z+dz,h),p(x,z+dz,h)],col)
# beams are symbolic, not surveyed locations
seg((980,0,-152),(980,2280,-152),'#baa990',24)
seg((0,1780,-152),(2594.4,1780,-152),'#baa990',24)
# wall patch behind south landing
poly([p(1680,0,0),p(2850,0,0),p(2850,0,2300),p(1680,0,2300)],'#e2e7ec')
r=3270/20
# treads and platforms
for i in range(6):slab(i*280,0,(i+1)*r,280,1000)
slab(1680,0,7*r,914.4,1000,'#87bdcd')
for i in range(1):slab(1680,1000+i*280,(8+i)*r,914.4,280,'#d9edf1')
slab(1680,1280,9*r,914.4,1000,'#87bdcd')
for i in range(10):slab(1680-(i+1)*280,1280,(10+i)*r,280,1000)
slab(-1500,1280,3270,380,1000,'#d5dde3')
# support spines
seg((140,500,r-120),(1820,500,7*r-120))
seg((1820,500,7*r-120),(2137.2,500,7*r-120))
seg((2137.2,500,7*r-120),(2137.2,1780,9*r-120),'#c97530',12)
seg((2137.2,1780,9*r-120),(-1120,1780,3270-120))
# two posts only
seg((980,500,-152.4),(980,500,4*r-120),'#dc7138',17)
seg((2137.2,1780,-152.4),(2137.2,1780,9*r-120),'#dc7138',17)
# wall anchoring transfer under L1
seg((2137.2,0,7*r-120),(2137.2,500,7*r-120),'#7d51aa',11)
# guards conceptual outer edge
path=[(0,1000,r+1000),(1680,1000,7*r+1000),(1680,1280,9*r+1000),(-1120,1280,3270+1000)]
for a,b in zip(path,path[1:]):seg(a,b,'#7b909e',3)
for x,z,h in path:seg((x,z,h-1000),(x,z,h),'#7b909e',2)
# callouts in fixed open zones
text(65,157,'01  SUPPORT AXONOMETRIC',22,weight='bold')
text(65,190,'Landing west edges now align to X=7375 (dashed orange on plan).',17)
for label,pt,xy in [('C1 • post at tread 4',(980,500,450),(660,980)),('A1 • guest-wall anchoring',(2137.2,0,1024),(66,850)),('C2 • second platform post',(2137.2,1780,1300),(70,620)),('A2 • first-floor RC beam',(-1120,1780,3270),(540,255))]:
 q=p(*pt);line(*q,*xy,'#8c9aa5',1.5);text(xy[0],xy[1]-9,label,18,weight='bold')
text(430,735,'L1 / rise 7',20,'#087f8c','bold');text(150,515,'L2 / rise 9',20,'#087f8c','bold')
text(755,899,'START',21,'#087f8c','bold');text(713,927,'First tread clear\nof floor',17)
text(65,1020,'READING THE PROPOSAL',21,weight='bold')
text(65,1055,'6 lower treads → L1 → one tread → L2 → 10 upper treads → first floor.',21)
text(65,1093,'L1 +1144.5 mm • connecting tread +1308 mm • L2 +1471.5 mm • first-floor arrival +3270 mm',18)
text(1080,162,'02  FOUR SUPPORT ZONES',23,weight='bold')
y=208
for h,b in [('C1  /  EAST PLINTH BEAM','MS post below tread 4 (tread 3 optional).\nLower spine cantilevers back to tread 1.\nExact post axis follows the beam survey.'),('A1  /  GUEST-BEDROOM SIDE','Anchor the first turning platform to a\nverified RC support / designed connection.\nDo not rely on the 100 mm masonry wall.'),('C2  /  NORTH PLINTH BEAM','MS post beneath the second platform.\nReceives the rising turn beam and\nthe start of the upper-flight spine.'),('A2  /  FIRST-FLOOR BEAM','Upper spine anchored to verified RC beam.\nConnection location and arrival landing\nmust be resolved with the slab opening.')]:
 text(1080,y,h,20,'#087f8c','bold');text(1080,y+32,b,18);y+=151
text(1080,831,'BURIED RC BEAMS',19,weight='bold');text(1080,863,'225 wide × 609.6 deep (owner data)\nTop −152.4 / bottom −762 below GF.\nTan paths show beam roles only;\ntheir plan positions are not surveyed.',17)
end('01-support-diagram')

begin('LANDINGS ALIGNED / ONE TREAD TRANSFERRED','20 equal risers • start moved clear of guest door • clockwise ascent • upper stairs clear per owner confirmation')
rect(35,130,930,820);rect(990,130,575,820)
ox,oy=880,820;scale=.17
def q(x,z):return(ox-(x-3425)*scale,oy-(z-3745)*scale)
def box(x,z,w,h,fill,stroke='#738594',dash=''):
 a,b=q(x+w,z+h);rect(a,b,w*scale,h*scale,fill,stroke,dash)
text(65,169,'03  PROPOSED PLAN / DIMENSIONS IN mm',23,weight='bold')
box(3425,3745,3950,2252,'#edf4f6')
box(4550,3645,3125,100,'#a6b3bd');box(3525,5997,4150,100,'#a6b3bd')
# Beam face indicative, NOT a surveyed alignment between offset pillar centres.
a,b=q(7375,3745);c,d=q(7375,5997);line(a,b,c,d,'#c97530',5,'8 4')
for i in range(6):
 box(4780.6+i*280,3745,280,1000,'#c8dce5')
 x,y=q(4780.6+i*280+140,4145);text(x-5,y,str(i+1),15)
for i in range(10):
 box(3660.6+i*280,5025,280,1000,'#c8dce5')
 x,y=q(3660.6+i*280+140,5535);text(x-8,y,str(19-i),15)
box(6460.6,3745,914.4,1000,'#87bdcd')
box(6460.6,4745,914.4,280,'#d9edf1')
box(6460.6,5025,914.4,1000,'#87bdcd')
box(3425,5025,235.6,1000,'none','#7d51aa','4 3')
box(3650,3745,900,1000,'#e5f4e8','#2e8b57','5 4')
text(698,712,'DOOR',17,'#2e8b57','bold');text(698,738,'APPROACH',17,'#2e8b57','bold')
for name,x,z,w,h in [('P05',3200,3580,450,230),('P06',7595,3360,230,450),('P07',7375,5882,450,230)]:
 box(x,z,w,h,'#344c60');a,b=q(x+w/2,z+h/2);text(a-18,b-30,name,16,weight='bold')
for a,b in [((4990,4295),(6250,4295)),((6918,4250),(6918,5495)),((6250,5395),(4000,5395))]:
 x,y=q(*a);X,Y=q(*b);line(x,y,X,Y,'#087f8c',4)
 import math
 ang=math.atan2(Y-y,X-x);poly([(X,Y),(X-17*math.cos(ang-.4),Y-17*math.sin(ang-.4)),(X-17*math.cos(ang+.4),Y-17*math.sin(ang+.4))],'#087f8c','#087f8c')
text(75,246,'N ↑',27,weight='bold');text(75,283,'W ← → E',19)
text(430,315,'Lower run: 6 × 280 = 1680',20,weight='bold')
text(430,345,'Upper run: 10 × 280 = 2800',20,weight='bold')
text(470,390,'Living wall face Z=5997',17)
text(65,490,'Landing touches',15,'#a45326');text(65,512,'dashed orange',15,'#a45326');text(65,534,'X=7375',15,'#a45326')
text(233,571,'L2 / 9',16,weight='bold');text(233,623,'Step 8',15,weight='bold');text(233,785,'L1 / 7',16,weight='bold')
text(220,862,'914.4 E–W',16,weight='bold')
text(490,880,'START X=4780.6',17,'#087f8c','bold')
text(125,923,'Guest door ends X=4550; first tread is 230.6 mm farther west.',17)
text(1015,170,'04  REQUESTED CHANGE APPLIED',23,weight='bold')
text(1015,213,'Exactly 3 ft = 914.4 mm E–W',21,'#087f8c','bold')
text(1015,251,'Landing west edge = dashed line X=7375.\nEast edge = 7375 − 914.4 = X=6460.6.\nStart = 6460.6 − 1680 = X=4780.6.\nDoor ends X=4550: edge gap 230.6 mm.\nTotal rise and tread depth unchanged.',18)
text(1015,411,'Flight width remains 1000 mm',21,weight='bold')
text(1015,450,'Only E–W landing dimension is reduced.\nN–S remains 1000 + 280 + 1000 = 2280.\nGround envelope 2252: 28 mm short.\nFirst-floor wall envelope 2202: 78 mm short.\nThis is NOT yet a full fit confirmation.',18)
text(1015,610,'Overhead / structure / arrival',21,weight='bold')
text(1015,649,'Upper stairs accepted clear per owner.\nDashed line is the owner-selected alignment;\nbeam contact / steel connection need detail.\nC1 / C2 bases must follow surveyed beams.\nPurple: 235.6 mm arrival connection to A2.\nDoor frame / swing and guards need detailing.',18)
text(1015,825,'3 ft is a geometric dimension, not a\nconfirmed clear width after guard fittings.',17,'#a45326')
text(65,994,'20 RISERS × 163.5 mm = 3270 mm',23,weight='bold')
text(65,1030,'6 lower treads + first landing (rise 7) + one tread (rise 8) + second landing (rise 9) + 10 upper treads + floor arrival (rise 20).',18)
text(65,1065,'17 separate treads + 2 platforms + first-floor arrival. Two MS posts and two anchoring zones retained schematically.',18)
text(65,1105,'TEAL = ascent  |  DASHED ORANGE = selected landing alignment  |  PURPLE = arrival connection  |  Model unchanged',17)
end('02-position-and-fit')
