from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R=Path(__file__).parent
im=Image.new('RGB',(2100,1430),'#f7f8fa');d=ImageDraw.Draw(im)
def f(n):return ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',n)
def t(x,y,s,n=28,c='#253346'):d.text((x,y),s,font=f(n),fill=c)
def line(a,b,c='#596879',w=3):d.line([a,b],fill=c,width=w)
def dim(x1,x2,y,s):
 line((x1,y),(x2,y));line((x1,y-10),(x1,y+10));line((x2,y-10),(x2,y+10));bb=d.textbbox((0,0),s,font=f(26));tw=bb[2];d.rectangle(((x1+x2-tw)/2-8,y-20,(x1+x2+tw)/2+8,y+20),fill='white');t((x1+x2-tw)/2,y-18,s,26)
t(65,35,'LIFT SHIFTED WEST — P12 WITHIN ENCLOSURE',45)
t(65,100,'North ↑   East ←   West →   |   Compact lift product required; fit not yet confirmed',29)
t(65,148,'Shift west 450 mm and extend rear edge 230 mm south to enclose existing P12; east-facing entry retained.',27)
S=155;X=90;Y=550
entry=6.369;we=7.825
# Proposed landing 1200 slab depth. Existing projection below shown blue.
def p(x,z):return X+x*S,Y-z*S
a=p(0,1.2);b=p(entry,0);d.rectangle((a[0],a[1],b[0],b[1]),fill='#ffdeb0',outline='#c9842f',width=3)
a=p(0,1.067);b=p(5.919,0);d.rectangle((a[0],a[1],b[0],b[1]),fill='#cae0ec',outline='#42738d',width=3)
t(X+120,Y-110,'BALCONY + PROPOSED CONNECTION',26,'#42738d');t(X+120,Y-70,'East-facing entry opens onto this side',26,'#42738d')
# Room is entirely in former orange gap, 1456 across and1524north.
a=p(entry,1.294);b=p(we,-.230);d.rectangle((a[0],a[1],b[0],b[1]),fill='#e5c4d8',outline='#934d78',width=4)
t(a[0]+32,a[1]+60,'LIFT',29,'#733459');t(a[0]+15,a[1]+107,'1456 × 1524',23,'#733459');t(a[0]+20,a[1]+143,'reservation',23,'#733459')
# source entry illustration, product controls actual door size
za,zb=.05,.95;ex,ey=p(entry,.5);line(p(entry,za),p(entry,zb),'white',12);line(p(entry,za),p(entry,zb),'#158579',4);line((ex-60,ey),(ex+15,ey),'#158579',4)
d.polygon([(ex+15,ey),(ex,ey-9),(ex,ey+9)],fill='#158579');t(ex-250,ey+20,'Entry: east face',25,'#158579')
# P12 retained inside southwest corner. Three new support positions conceptual.
for cx,cz in [(entry+.07,-.16),(entry+.07,1.224),(we-.07,1.224)]:
 aa=p(cx-.055,cz+.055);bb=p(cx+.055,cz-.055);d.rectangle((aa[0],aa[1],bb[0],bb[1]),fill='#55515a')
# Existing P12 inside southwest shaft edge.
a=p(7.375,0);b=p(7.825,-.230);d.rectangle((a[0],a[1],b[0],b[1]),fill='#55515a');t(a[0]-10,b[1]+15,'P12 inside',25)
line(p(0,0),p(entry,0),'#586474',5)
dim(X,X+entry*S,Y+100,'6369 mm to entry (5919 mm outline + 450 mm connection)')
dim(X+entry*S,X+we*S,Y-1.88*S,'1456 mm envelope*')
# Two horizontal bands indicate current strip depth and new extension.
xx=X+we*S+85;y1=Y+.230*S;y2=Y-1.294*S
line((xx,y1),(xx,y2));line((xx-10,y1),(xx+10,y1));line((xx-10,y2),(xx+10,y2));t(xx+18,y2+35,'1524 mm',26);t(xx+18,y2+76,'north depth',24)
stripY=Y-1.2*S
for xx2 in range(int(X+entry*S),int(X+we*S),17):line((xx2,stripY),(xx2+9,stripY),'#c9842f',3)
t(1620,295,'94 mm north of the',26,'#a56622');t(1620,335,'1200 mm orange strip',26,'#a56622');t(1620,390,'Rear edge: 230 mm south',26,'#a56622')
t(65,735,'CHANGES AT EACH STOP',32)
rows=[('First floor','~789 mm connection from printed 5580 mm balcony end; widen the tapered landing.'),('Second floor','~824 mm connection from printed 5545 mm balcony end; coordinate end guard and landing.'),('Terrace','~450 mm beyond the 5919 mm projection below; create an actual terrace landing.')]
for i,(name,s) in enumerate(rows):
 y=800+i*82;d.rounded_rectangle((60,y-10,2040,y+61),radius=8,fill='white',outline='#d8dee7',width=2);t(82,y,name,28);t(355,y,s,26)
t(65,1080,'SUPPORT / FIT CONDITIONS',31)
t(65,1130,'Beams below balcony can support the proposed frame in principle; their load path and P12 capacity need design.',27)
t(65,1175,'P12 occupies 450 × 230 mm of the southwest corner; the usable lift envelope reduces at that corner.',27)
t(65,1220,'900 mm door in the earlier image was illustrative; the chosen compact lift controls door/cabin/pit/headroom.',27)
t(65,1265,'*1456 mm is the proposed overall width, derived from an approximate gap. CAD verification is required.',26,'#667487')
t(65,1310,'Northern shaft Vastu uncertainty remains pending owner approval. Current building model is unchanged.',26,'#6f627a')
t(65,1355,'Retain P12 + three new pillars and beams. No alteration to P12; lift equipment must clear the pillar.',26)
im.save(R/'lift-west-shift-p12-check.png');print(R/'lift-west-shift-p12-check.png')
