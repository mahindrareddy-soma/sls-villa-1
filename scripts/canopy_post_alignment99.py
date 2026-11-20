from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent.parent;O=R/'output/balcony-grating-support-concept';D=json.loads((O/'canopy-post-survey-needed.json').read_text());font='/System/Library/Fonts/Supplemental/Arial.ttf'
im=Image.new('RGB',(1800,1250),'#f3f6f8');dr=ImageDraw.Draw(im)
def text(x,y,s,n=23,c='#243744'):dr.text((x,y),s,font=ImageFont.truetype(font,n),fill=c)
def p(x,z):return (105+(x+.4)*112,990-(z-10.8)*96)
text(55,35,'FIRST FLOOR — CANOPY POST / BALCONY BEAM ALIGNMENT',34)
text(55,95,'Existing model positions only; actual or future canopy-post locations need owner confirmation.',23)
dr.rounded_rectangle((45,170,1655,1030),18,fill='white',outline='#dae3e9',width=2)
# Balcony and candidate beam line.
dr.rectangle((*p(.52,12.337),*p(5.825,11.137)),fill='#e1e3e5',outline='#89939b',width=2)
a=p(.52,12.337);b=p(4.625,12.337);dr.line([a,b],fill='#d13d6d',width=10)
text(95,1045,'Pink: proposed B1 beam receiving A1–A5 at the balcony outer line (local Z12.337).',23,'#b13461')
for i,x in enumerate([.75,1.75,2.75,3.75,4.625]):
 a=p(x,11.137);b=p(x,12.337);dr.line([a,b],fill='#234c73',width=4);text(a[0]-10,a[1]-34,'A'+str(i+1),18)
for q in D['canopyPostsInCurrentModel']:
 x,z=q['localCentreXZ'];xx,yy=p(x,z);dr.rectangle((xx-10,yy-10,xx+10,yy+10),fill='#326b9b');text(xx+16,yy-14,q['id'],22)
 text(xx+16,yy+18,'top +'+str(round(q['modeledRoofPostTopMM']))+' mm',18)
 if q['id'] in ['CP1','CP5']:
  ya=p(x,12.337)[1]
  for y in range(int(yy+25),int(ya),18):dr.line((xx,y,xx,y+9),fill='#ba7364',width=2)
  text(xx+20,(yy+ya)/2,str(round(q['offsetNorthOfBalconyBeamMM']))+' mm offset',19,'#a34c39')
text(700,240,'North ↑',24)
text(650,540,'Canopy posts below balcony line:',22)
text(650,580,'none at the modeled A1–A5 outer support line.',22)
text(650,650,'Near posts CP1 / CP5 are about 4.9 / 5.5 m north.',22)
text(650,695,'Post tops are around +2.88 / +2.91 m.',22)
text(650,740,'First-floor grating surface is +3.870 m.',22)
text(650,805,'These dashed offsets are NOT proposed beams.',21,'#a34c39')
text(55,1100,'If your future posts are directly below B1, the A arms can be developed with a second support.',23)
text(55,1145,'If reusing these modeled posts, a separate transfer structure and height coordination are needed.',22)
text(55,1190,'No canopy / car positions or other-floor support diagrams changed.',22)
im.save(O/'first-floor-canopy-post-alignment.png')
