from pathlib import Path
# Reuse only vector drawing utilities, not prior drawings or geometry.
source=Path('stair-design-brief/20-riser-3ft-landing-concept/draw.py').read_text()
exec(source.split('# Isometric')[0])
P=Path(__file__).parent
begin('CORRECTED BEAM FACE / CLEAR GUEST DOORWAY','18-riser revision for review • 3 ft landing dimension retained • 280 mm treads • clockwise west–north–east ascent')
rect(35,130,930,820);rect(990,130,575,820)
ox,oy=880,790;scale=.17
def q(x,z):return(ox-(x-3425)*scale,oy-(z-3745)*scale)
def box(x,z,w,h,fill,stroke='#738594',dash=''):
 a,b=q(x+w,z+h);rect(a,b,w*scale,h*scale,fill,stroke,dash)
text(65,169,'01  REVISED PLAN / DIMENSIONS IN mm',23,weight='bold')
box(3425,3745,3950,2252,'#edf4f6')
box(4550,3645,3125,100,'#a6b3bd');box(3525,5997,4150,100,'#a6b3bd')
# Corrected beam: 450 mm east of the previously dashed outer face.
box(6925,3745,450,2252,'#f6d4b4','#bc7334')
a,b=q(7375,3745);c,d=q(7375,5997);line(a,b,c,d,'#c97530',4,'8 4')
a,b=q(6925,3745);c,d=q(6925,5997);line(a,b,c,d,'#a34b16',4)
for i in range(5):
 box(4575+i*280,3745,280,1000,'#c8dce5')
 x,y=q(4575+i*280+140,4145);text(x-5,y,str(i+1),15)
for i in range(9):
 box(3455+i*280,5025,280,1000,'#c8dce5')
 x,y=q(3455+i*280+140,5535);text(x-8,y,str(17-i),15)
box(5975,3745,914.4,1000,'#87bdcd')
box(5975,4745,914.4,280,'#d9edf1')
box(5975,5025,914.4,1000,'#87bdcd')
box(3425,5025,30,1000,'none','#7d51aa','4 3')
# Keep doorway and rectangular approach zone free; door swing not invented.
box(3650,3645,900,100,'#d6f0dc','#2e8b57')
box(3650,3745,900,1000,'#e4f5e8','#2e8b57','5 4')
for name,x,z,w,h in [('P05',3200,3580,450,230),('P06',7595,3360,230,450),('P07',7375,5882,450,230)]:
 box(x,z,w,h,'#344c60');a,b=q(x+w/2,z+h/2);text(a-18,b-30,name,16,weight='bold')
for a,b in [((4800,4295),(5760,4295)),((6432,4250),(6432,5495)),((5760,5395),(3700,5395))]:
 x,y=q(*a);X,Y=q(*b);line(x,y,X,Y,'#087f8c',4)
 import math
 ang=math.atan2(Y-y,X-x);poly([(X,Y),(X-17*math.cos(ang-.4),Y-17*math.sin(ang-.4)),(X-17*math.cos(ang+.4),Y-17*math.sin(ang+.4))],'#087f8c','#087f8c')
text(75,246,'N ↑',27,weight='bold');text(75,283,'W ← → E',19)
text(440,286,'Lower run: 5 × 280 = 1400',20,weight='bold')
text(440,318,'Upper run: 9 × 280 = 2520',20,weight='bold')
text(430,361,'Living wall face Z=5997',17)
text(72,461,'OUTER',16,'#a45326','bold');text(72,483,'X=7375',16,'#a45326')
text(72,547,'INNER',16,'#a45326','bold');text(72,569,'X=6925',16,'#a45326')
text(301,545,'L2 / 8',16,weight='bold');text(301,601,'Step 7',15,weight='bold');text(301,755,'L1 / 6',16,weight='bold')
text(690,659,'DOOR',17,'#2e8b57','bold');text(690,684,'APPROACH',17,'#2e8b57','bold');text(690,714,'900 wide',16,'#2e8b57')
text(250,837,'914.4 E–W',16,weight='bold')
text(480,864,'NEW START X=4575',17,'#087f8c','bold')
a,b=q(4575,3745);line(a,b,610,842,'#087f8c',1.5)
text(410,902,'Door ends X=4550 → 25 mm to first tread',17,'#2e8b57')
text(1015,170,'02  WHAT CHANGED',23,weight='bold')
text(1015,213,'Beam face corrected',21,'#a45326','bold')
text(1015,249,'Dashed outer face: X=7375.\n450 mm beam extends EAST to X=6925.\nNew landing west edge: X=6889.4.\nNominal gap to inner face: 35.6 mm.\nBeam path is based on owner clarification.',18)
text(1015,407,'First tread clears door opening',21,'#2e8b57','bold')
text(1015,445,'Door opening X=3650–4550 is kept clear.\nStart moves from X=4265 to X=4575: +310.\nNo tread or post in green approach zone.\n25 mm is an edge gap, not aisle width.\nDoor frame / leaf swing need final detailing.',18)
text(1015,601,'Step count changes: 20 → 18',21,weight='bold')
text(1015,639,'Two lower treads removed to clear beam.\n18 × 181.666… = 3270 total rise.\nL1 +1090; step +1271.7; L2 +1453.3.\nOne step still connects the two landings.\nUpper-stair clearance accepted per owner.',18)
text(1015,793,'Full fit remains unresolved',20,'#a45326','bold')
text(1015,829,'1000 + 280 + 1000 = 2280 N–S: still\n28 / 78 mm beyond ground / upper wall.\nRails and 35.6 mm beam gap need checking.',17)
text(65,994,'COUNT: 5 LOWER TREADS + L1 + ONE TREAD + L2 + 9 UPPER TREADS + FLOOR ARRIVAL = 18 RISES',20,weight='bold')
text(65,1034,'Two MS posts and two anchoring zones retained as a support concept. C1/C2 bases must follow surveyed plinth beams.',18)
text(65,1069,'First-floor arrival X=3455 leaves a 30 mm nominal connection to X=3425; A2 structure / finish detail remains to be designed.',18)
text(65,1105,'ORANGE = corrected beam footprint overhead  |  GREEN = clear doorway approach  |  TEAL = clockwise ascent  |  Villa model unchanged',16)
end('01-corrected-plan')
