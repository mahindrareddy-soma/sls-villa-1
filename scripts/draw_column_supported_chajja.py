"""Illustrate owner's column-supported RCC chajja proposal; no model mutation."""
import json, hashlib, math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'output/chajja-column-supported-concept';OUT.mkdir(exist_ok=True)
source=ROOT/'output/villa-002-model.json';model=json.loads(source.read_text());sha=hashlib.sha256(source.read_bytes()).hexdigest()
layout={p[0]:p[1:] for p in model['pillars']['layout']}
assert abs(layout['P10'][0]-layout['P04'][0]-.405)<1e-8
PDF=OUT/'P04-P10-Column-Supported-RCC-Chajja-Concept.pdf'
W,H=1190.55,841.89;c=canvas.Canvas(str(PDF),pagesize=(W,H));c.setTitle('P04-P10 - Column supported RCC chajja - Concept')
INK='#233A44';MUTED='#506773';BLUE='#087F9D';RED='#AD463A';PURPLE='#875695';GRAY='#C7CDD0';PALE='#E9EEF0';CLAY='#BD805C';STEEL='#C74F36'
def text(x,y,s,size=9,col=INK,bold=False):
 c.setFont('Helvetica-Bold' if bold else 'Helvetica',size);c.setFillColor(HexColor(col));c.drawString(x,y,str(s))
def para(x,y,s,width,size=9,lead=13,col=MUTED):
 for ln in simpleSplit(s,'Helvetica',size,width):text(x,y,ln,size,col);y-=lead
 return y

def ln(x1,y1,x2,y2,col=INK,width=.7,dash=None):
 c.setStrokeColor(HexColor(col));c.setLineWidth(width);c.setDash(dash or []);c.line(x1,y1,x2,y2);c.setDash()
def rect(x,y,w,h,fill,stroke=INK,lw=.7):
 c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke));c.setLineWidth(lw);c.rect(x,y,w,h,fill=1,stroke=1)
def dot(x,y,r=2.3,col=STEEL):
 c.setFillColor(HexColor(col));c.circle(x,y,r,fill=1,stroke=0)
def arrow(x1,y1,x2,y2,col=BLUE,width=1):
 ln(x1,y1,x2,y2,col,width);a=math.atan2(y2-y1,x2-x1);d=7
 for t in [-.4,.4]:ln(x2,y2,x2-d*math.cos(a+t),y2-d*math.sin(a+t),col,width)
def dim(x1,y1,x2,y2,label,vertical=False):
 ln(x1,y1,x2,y2,MUTED,.5)
 for x,y in [(x1,y1),(x2,y2)]:ln(x-3,y-3,x+3,y+3,MUTED,.6)
 if vertical:
  c.saveState();c.translate(x1-5,(y1+y2)/2);c.rotate(90);text(-c.stringWidth(label,'Helvetica',8.5)/2,0,label,8.5,MUTED);c.restoreState()
 else:text((x1+x2)/2-c.stringWidth(label,'Helvetica',8.5)/2,y1+6,label,8.5,MUTED)
def panel(x,y,w,h,title,sub):
 c.setStrokeColor(HexColor('#D1DADD'));c.setLineWidth(.6);c.roundRect(x,y,w,h,5,fill=0,stroke=1)
 text(x+14,y+h-23,title,12,INK,True);text(x+14,y+h-40,sub,8.5,MUTED)

rect(0,H-76,W,76,INK,INK)
text(28,H-31,'P04-P10 / COLUMN-SUPPORTED RCC CHAJJA',21,'#FFFFFF',True)
text(29,H-54,'Owner proposal: longitudinal RCC member at columns + perpendicular projecting chajja reinforcement',10,'#DFE9ED')
text(28,H-98,'CONCEPT ONLY - NOT FOR DRILLING, REBAR FIXING OR CASTING',12,RED,True)
text(W-240,H-98,'20 OCT 2026 | ALL SIZES IN mm',9,MUTED)
# Three coordinated views: plan, transverse section and longitudinal elevation.
panel(26,154,340,565,'1  PLAN / CONNECTION LOCATIONS','North up; east right. Column locations from current model.')
panel(382,380,782,339,'2  SECTION ACROSS CHAJJA','Diagrammatic, not to scale. Shows the proposed load path and steel level.')
panel(382,154,782,210,'3  LONGITUDINAL SUPPORT SCHEME','Column-supported beam concept; exact section, cage and joint restraint TBD.')
# Plan (known longitudinal geometry is proportional; beam envelope is illustrative).
sc=56;axis=205;base=220
z0=layout['P04'][1]
def pp(x,z):return axis-(x-layout['P04'][0])*sc,base+(z-z0)*sc
p4=pp(*layout['P04'][:2]);p8=pp(*layout['P08'][:2]);p10=pp(*layout['P10'][:2])
# Existing wall line and chajja envelope show owner's retained 600 projection.
root=axis+7;edge=root+600/1000*sc
rect(axis-9,base,18,(layout['P10'][1]-z0)*sc,PALE,BLUE)
rect(root,base,edge-root,(layout['P10'][1]-z0)*sc,'#E7F2F5',BLUE)
ln(axis,base-10,axis,p10[1]+15,MUTED,.5,[4,3])
# Plan bars: schematic projection, not a specified bar spacing/count.
for i in range(15):
 y=base+12+i*((p10[1]-base)-24)/14
 ln(axis-4,y,edge-3,y,STEEL,.8)
ln(axis-4,base+8,axis-4,p10[1]-8,STEEL,1)
ln(axis+3,base+8,axis+3,p10[1]-8,STEEL,1)
for tag,pos in [('P04',p4),('P08',p8),('P10',p10)]:
 x,z=layout[tag][:2];wx,wz=layout[tag][2:];cx,cy=pos
 rect(cx-wx*sc/2,cy-wz*sc/2,wx*sc,wz*sc,GRAY,INK,1)
 text(cx-60,cy-3,tag,11,INK,True)
# P10 is not assumed aligned: unresolved collector remains dashed.
ln(axis,p10[1]-4,p10[0]+layout['P10'][2]*sc/2,p10[1]-4,PURPLE,3,[4,3])
ln(axis,p10[1]+4,p10[0]+layout['P10'][2]*sc/2,p10[1]+4,PURPLE,1,[4,3])
ln(p10[0],p10[1]+13,p10[0],p10[1]+36,MUTED,.4);ln(axis,p10[1]+13,axis,p10[1]+36,MUTED,.4)
dim(p10[0],p10[1]+31,axis,p10[1]+31,'405 offset')
# Length reference and actual model bay centres.
for pos in [p4,p8,p10]:ln(92,pos[1],pos[0]-13,pos[1],MUTED,.4)
dim(91,p4[1],91,p8[1],'3817 c/c',True);dim(91,p8[1],91,p10[1],'3400 c/c',True)
dim(57,p4[1],57,p10[1],'7217 overall c/c',True)
ln(root,base-10,root,base-33,MUTED,.4);ln(edge,base-10,edge,base-33,MUTED,.4)
dim(root,base-26,edge,base-26,'600 projection')
text(248,base+63,'Perpendicular',8.5,BLUE);text(248,base+51,'top bars',8.5,BLUE);ln(edge-3,base+60,244,base+60,BLUE,.6)
text(248,base+170,'New RCC',8.5,BLUE);text(248,base+158,'edge member',8.5,BLUE);ln(axis+4,base+163,243,base+163,BLUE,.6)
para(43,174,'P10 offset return / collector connection unresolved. Column sizes and positions are model references, not a site survey.',303,8.5,11,PURPLE)
# Compass in plan corner.
cx,cy=320,645
arrow(cx,cy-15,cx,cy+15,INK,.8);ln(cx-15,cy,cx+15,cy,INK,.6)
for label,x,y in [('N',cx-3,cy+21),('S',cx-3,cy-27),('E',cx+21,cy-3),('W',cx-28,cy-3)]:text(x,y,label,8,INK,True)
# Transverse section: existing slab left, proposed beam over slab edge zone;
# new chajja top bars lie INSIDE concrete, near the top with cover on both faces.
sx=600;sy=488
rect(438,sy-23,202,23,GRAY,MUTED)
text(435,sy-44,'EXISTING SLAB',9,MUTED,True)
text(435,sy-58,'No slab bar anchorage proposed',8.5,MUTED)
# New supporting beam, illustrative outline only.
rect(sx,sy+12,72,83,'#D9EDF1',BLUE,1)
# Sloping chajja polygon.
path=c.beginPath();path.moveTo(sx+72,sy+64);path.lineTo(930,sy+58);path.lineTo(930,sy+20);path.lineTo(sx+72,sy+26);path.close()
c.setFillColor(HexColor('#D9EDF1'));c.setStrokeColor(HexColor(BLUE));c.drawPath(path,fill=1,stroke=1)
# Beam cage is symbolic, no engineering bar count implied.
c.setStrokeColor(HexColor(STEEL));c.setLineWidth(.8);c.roundRect(sx+9,sy+22,54,62,6,fill=0,stroke=1)
for x in [sx+17,sx+55]:
 for y in [sy+30,sy+76]:dot(x,y)
# Perpendicular main top bar in new concrete, extending into new beam.
ln(sx+20,sy+54,922,sy+48,STEEL,2)
ln(sx+20,sy+54,sx+20,sy+39,STEEL,2) # symbolic root, not a prescribed hook.
# Longitudinal distribution bar shown in section as one symbolic point.
dot(803,sy+50,2.8)
# Brickwork only over new beam/root line.
for row in range(3):
 y=sy+95+row*18
 rect(sx+8,y,56,18,'#E7C8B6',CLAY,.6)
 ln(sx+8+(28 if row%2==0 else 17),y,sx+8+(28 if row%2==0 else 17),y+18,CLAY,.5)
text(434,648,'Brick wall above the supporting beam line',10,INK,True)
ln(626,sy+140,626,642,INK,.5);ln(626,642,577,642,INK,.5)
text(775,648,'No brick wall on the projecting edge',10,RED,True)
text(775,631,'unless explicitly included in structural design',8.5,RED)
ln(854,sy+54,854,603,STEEL,.6);text(773,610,'Main cantilever bars near TOP',10,STEEL,True)
text(773,595,'Concrete cover above AND below steel',8.5,STEEL)
ln(sx+16,sy+78,536,578,STEEL,.5);text(408,580,'Beam cage is symbolic:',8.5,STEEL)
text(408,567,'top/bottom steel + links TBD',8.5,STEEL)
# Cover and waterproofing indication, not a numerical design detail.
arrow(741,sy+78,892,sy+75,BLUE,.8);text(724,sy+87,'Outward fall + waterproofing / drip detail',8.5,BLUE)
ln(922,sy+20,922,sy+14,BLUE,.8);ln(922,sy+14,926,sy+14,BLUE,.8)
text(746,sy-12,'Chajja thickness / cover / bar sizes TBD',9,BLUE,True)
# Existing-slab interface shown as unresolved, not a load-free gap specification.
ln(sx,sy+6,sx+72,sy+6,PURPLE,1,[3,2])
ln(sx+36,sy+6,690,413,PURPLE,.6)
para(694,422,'Slab bearing or separation detail TBD. If new RCC bears on the existing slab, slab loading must be checked.',436,9,12,PURPLE)
text(411,392,'Section is through the beam between columns; column anchorage is in the longitudinal direction.',9,MUTED)
# Elevation: actual bay lengths compressed proportionally; vertical sizes illustrative.
ex0,ex1,ex2=445,783,1084;ey=232
for x,label in [(ex0,'P04'),(ex1,'P08'),(ex2,'P10*')]:
 rect(x-15,178,30,104,GRAY,INK,.8);text(x-12,163,label,9,INK,True)
rect(ex0,ey,ex2-ex0,32,'#D9EDF1',BLUE,1)
for y in [ey+8,ey+24]:ln(ex0-7,y,ex2+7,y,STEEL,1)
for x in range(int(ex0+20),int(ex2-10),28):
 ln(x,ey+5,x,ey+27,STEEL,.55)
for x in [ex0,ex1,ex2]:
 c.setStrokeColor(HexColor(PURPLE));c.setDash(3,2);c.rect(x-23,ey-5,46,42,fill=0,stroke=1);c.setDash()
text(483,286,'New RCC edge beam: depth, width, cage and restraint all require design',9,BLUE,True)
text(486,202,'Column connection zones: scan existing reinforcement; anchorage / joint capacity TBD',9,PURPLE)
text(486,187,'* P10 is offset in plan. No straight, verified end support is implied here.',8.5,PURPLE)
# Bottom explanation band and status.
text(28,126,'LOAD PATH: projecting chajja -> new RCC edge member -> designed column joints -> columns / foundations',11,INK,True)
para(28,106,'Bricks add gravity load; they do not replace reinforcement anchorage. The new beam must resist bending, shear and chajja-induced torsion. Do not select drilling positions, embedment, bar diameter/spacing, concrete thickness or construction sequence from this schematic.',1130,9,13)
para(28,65,'Retained concept references: 600 mm projection and P04-P10 length 7217 mm. Vertical arrangement, beam/chajja sections, support bearing, waterproofing and all reinforcement are schematic. Engineer to verify actual column bays, existing RCC/foundations and the P10 offset before detailing. No 3D model change.',1130,8.5,12)
ln(28,26,W-28,26,'#BCCAD0',.5)
text(28,12,'COLUMN-SUPPORTED ALTERNATIVE STUDY | NOT A STRUCTURAL DESIGN OR SITE EXECUTION DRAWING',8,RED,True)
text(W-143,12,'A3 LANDSCAPE | NTS',8,MUTED)
c.save()
(OUT/'concept-validation.json').write_text(json.dumps(dict(status='generated',sourceSHA256=sha,sourceModelUnchanged=hashlib.sha256(source.read_bytes()).hexdigest()==sha,planColumns=['P04','P08','P10'],P10WestOffsetMM=405,bayCentresMM=[3817,3400],overallCentresMM=7217,projectionReferenceMM=600,allStructuralSizesAndConnectionsTBD=True),indent=2))
print(PDF)
