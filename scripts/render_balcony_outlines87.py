from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-shaft';m=json.loads((R/'output/villa-002-model.json').read_text());r=m['balconyOutlineRevision87'];r88=m.get('firstBalconyRevision88');im=Image.new('RGB',(1800,1600),'#eef2f5');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf'
def f(n):return ImageFont.truetype(font,n)
def text(x,y,t,n=24,col='#243442'):d.text((x,y),t,font=f(n),fill=col)
text(65,38,'RESTORED BALCONY OUTLINES / LIFT CONNECTIONS',36);text(65,96,'North up · East left · West right | Original profiles orange · added access teal · first-floor widening gold',23)
text(65,140,'Printed clear sizes and blue approximate outer dimensions are different measurements.',22)
S=190;D=11.137
for idx,(fl,title) in enumerate([(3,'TERRACE — top crop'),(2,'SECOND FLOOR — middle crop'),(1,'FIRST FLOOR — bottom crop')]):
 top=215+idx*410;d.rounded_rectangle((45,top,1755,top+385),radius=14,fill='white',outline='#d4dce3',width=2);text(70,top+20,title,28)
 def pt(x,z):return (170+x*S,top+290-(z-D)*S)
 # Previous assumed full 1200 strip, dashed grey reference only.
 for a,b in [((0,D),(6.325,D)),((0,D+1.2),(6.325,D+1.2)),((0,D),(0,D+1.2))]:
  ax,ay=pt(*a);bx,by=pt(*b)
  import math
  L=math.hypot(bx-ax,by-ay)
  for i in range(0,int(L),16):
   q=min(i+7,L);d.line((ax+(bx-ax)*i/L,ay+(by-ay)*i/L,ax+(bx-ax)*q/L,ay+(by-ay)*q/L),fill='#c1cbd3',width=2)
 for p in r['sourcePolygonsLocal'][str(fl)]:d.polygon([pt(x,z) for x,z in p],fill='#f8d8b4',outline='#b86524',width=3)
 if fl==1 and r88:
  d.polygon([pt(x,z) for x,z in r88['additionPolygonLocal']],fill='#ffd56a',outline='#bf8a11',width=3)
 be=next((q for q in m.get('houseBeamRevision89',{}).get('beams',[])if q['floor']==fl),r88['P11P12Beam'] if fl==1 else None)
 if be:
  a=pt(be['localX'][0],be['localZ']+.115);b=pt(be['localX'][1],be['localZ']-.115);d.rectangle((*a,*b),fill='#ce7835',outline='#8f451b',width=2)
  text(a[0]+50,b[1]-29,f"P11–P12 beam at +{be['top']:.3f} m",20,'#ffffff')
 for p in r['addedConnectionPolygonsLocal'][str(fl)]:d.polygon([pt(x,z) for x,z in p],fill='#b4e3dc',outline='#288a7b',width=3)
 # Lift footprint unchanged.
 a=pt(6.325,12.687);b=pt(7.825,10.907);d.rectangle((*a,*b),fill='#dae8f3',outline='#246ba0',width=3)
 x,y=pt(6.325,11.397);X,Y=pt(6.325,12.197);d.line((x,y,X,Y),fill='#ffffff',width=7);text(a[0]+37,a[1]+40,'LIFT',23,'#246ba0');text(a[0]+22,a[1]+77,'1780 × 1500',20,'#246ba0')
 # Column P12 shared; actual footprint.
 aa=pt(7.375,11.137);bb=pt(7.825,10.907);d.rectangle((*aa,*bb),fill='#d27831');text(aa[0]-5,bb[1]+8,'P12',20)
 if fl==1:
  text(70,top+350,'Now even at 1200 mm: gold adds ~139 mm east /590 mm west. Straight edge meets lift-entry landing.',21)
 elif fl==2:
  text(70,top+350,'Main outer depth ~1097 mm; west recess ~637 × 610 mm. Printed clear label: 5545 × 915 mm.',21)
 else:text(70,top+350,'Outer length ~5919 mm; depth ~1070 / 1067 mm. Owner assigns this crop to the terrace balcony.',21)
text(65,1470,'Gold: requested first-floor widening. Orange rear beam: P11–P12. Teal: retained local1200 mm lift connections.',22)
text(65,1510,'Other floor profiles retained. Crop alignment is approximate; slab, beam, guarding and occupied access require detailed design.',21)
im.save(O/'balcony-outlines-check.png')
