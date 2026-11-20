from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1];R=root/'output/east-canopy-revision-53-proposal';m=json.loads((R/'villa-002-model.json').read_text());r=m['eastCanopyProposal53'];px,pz=m['buildingOrigin'];xe,zs,xw,zn=r['footprintSite'];im=Image.new('RGB',(2000,1410),'#f7f8fa');d=ImageDraw.Draw(im)
def f(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
def t(x,y,s,n=27,c='#293845'):d.text((x,y),s,font=f(n),fill=c)
def line(a,b,c='#596879',w=3):d.line([a,b],fill=c,width=w)
def rect(a,b,fill,outline='#6b7785'):d.rectangle((a[0],a[1],b[0],b[1]),fill=fill,outline=outline,width=2)
t(55,35,'EAST DECK / PARKING-STYLE CANOPY — APPROVAL PREVIEW',39)
t(55,100,'Deck extension applied. Canopy is shown only in a separate review model; approval pending.',27)
rect((45,165),(890,1130),'white','#d6dee6');t(70,190,'PLAN · NORTH UP / EAST LEFT',29)
S=80;X=140;Y=1000
P=lambda x,z:(X+(x-xe)*S,Y-(z-zs)*S)
# extended deck / canopy rectangle
rect(P(xe,zn),P(xw,zs),'#e8d8c9','#987761')
oldstart=pz+5.8588;rect(P(xe,oldstart),P(xw,zs),'#fce2ac','#b89143')
# Roof beyond old deck highlighted (same roof pattern throughout).
for i in range(6):
 xx=xe+(xw-xe)*i/5;line(P(xx,zs),P(xx,zn),'#b27658',2)
# guard and retained garden strip outside roof
rect((X-72,P(xe,zn)[1]),(X-7,P(xe,zs)[1]),'#e3ebd4','#8ca06e')
t(X-100,1050,'3 ft planting retained',24,'#677e52')
# Pillar-line markers and labels
for name,x,z in [('P04',.115,3.805),('P08',.115,7.622),('P10',.520,11.022)]:
 yy=P(xw,pz+z)[1];xx=P(px+x,pz+z)[0];rect((xx-10,yy-10),(xx+10,yy+10),'#6c6560');t(500,yy-16,name,28)
for zz in [zs,pz+7.622,pz+11.022]:
 xx,yy=P(xe+.06,zz);rect((xx-5,yy-5),(xx+5,yy+5),'#434d55')
line(P(xw,zs),P(xw,zn),'#353d47',5)
t(500,475,'HOUSE EAST WALL',25)
t(410,790,'Canopy: ~7.39 × 2.35 m',25)
t(410,845,'Extended deck: +2.054 m south',25)
t(410,900,'North deck beyond P10',25);t(410,938,'remains open to sky',25)
t(105,530,'TERRACOTTA',21,'#835d47');t(105,568,'ON WATERPROOF',21,'#835d47');t(105,606,'SUBSTRATE',21,'#835d47')
# Section: east left, wall right. clear chajja.
rect((920,165),(1955,1130),'white','#d6dee6');t(945,190,'SECTION · CANOPY UNDER CHAJJA',29)
SX=180;XX=1060;YY=1010
Q=lambda x,y:(XX+(x-xe)*SX,YY-(y-.624)*SX)
rect(Q(xe,.624),Q(xw,0),'#c4bcb0','#87847c')
wallLeft=Q(xw,.6)[0];rect((wallLeft,Q(xw,3.7)[1]),(wallLeft+70,YY),'#dedfdf','#91989e')
# Chajja sloping 1:50, thickness75
under=m['chajjaRevision52']['undersideAtWall'];cs=[Q(xw-.6,under-.012),Q(xw,under),Q(xw,under+.075),Q(xw-.6,under+.063)];d.polygon(cs,fill='#7e8c9b')
# Roof highest terracotta layer at3.45; outward slope7%
pnts=[Q(xe,r['lowRoofTop']),Q(xw,r['highRoofTop']),Q(xw,r['highRoofTop']-.06),Q(xe,r['lowRoofTop']-.06)];d.polygon(pnts,fill='#bd7650')
# beam underside/profile
line(Q(xe+.06,r['lowestIndicativeBeamUnderside']+.12),Q(xw-.06,3.15+.12),'#485865',22)
line(Q(xe+.06,.624),Q(xe+.06,r['lowestIndicativeBeamUnderside']+.12),'#485865',15)
t(970,330,'Chajja underside at wall: +3.5225 m',25)
t(970,377,'Canopy high roof surface: +3.450 m',25)
t(970,416,'Conservative clearance: ≥60 mm',25,'#3c817b')
t(970,265,'Fall outward EAST, matching parking pitch (~4°).',25)
t(970,790,'Clear height beneath outer beam:',24);t(970,840,f'~{r["minimumIndicativeHeadroomAboveDeck"]:.2f} m above deck',27,'#3c817b')
t(970,1080,'Section exaggerates member thickness for readability.',23,'#6e7b87')
rect((45,1160),(1955,1375),'white','#d6dee6')
t(70,1185,'APPROVAL REQUIRED BEFORE CANOPY IMPLEMENTATION',29,'#935d46')
t(70,1234,'Covering part of the east/northeast deck changes the previously approved open-to-sky treatment.',26)
t(70,1276,'Traditional Vastu uncertainty needs explicit approval under AGENTS.md; these beliefs are not scientific effects.',25)
t(70,1318,'Steel/post sizes, P04/P08/P10 connections, roof loads, chajja flashing and drainage need engineered design.',25,'#6e7b87')
im.save(R/'east-deck-canopy-check.png');print(R/'east-deck-canopy-check.png')
