"""Inside north elevation of the shared first/second-floor balcony entrance."""
from pathlib import Path
import json
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parents[1];m=json.loads((R/'output/villa-002-model.json').read_text());r=m['northSitoutBalconyEntrances']
im=Image.new('RGB',(1650,1300),'#f6f4ef');d=ImageDraw.Draw(im);font='/System/Library/Fonts/Supplemental/Arial.ttf';f=lambda s:ImageFont.truetype(font,s)
ink='#233d3b';blue='#377e88';gray='#c5c8c4';cream='#e2dbce';S=300
pt=lambda x,y:(170+(3.525-x)*S,225+(2.95-y)*S)
def box(xa,xb,lo,hi,fill,outline=ink,width=2):d.rectangle([pt(xb,hi),pt(xa,lo)],fill=fill,outline=outline,width=width)
def label(t,x,y,size=24,color=ink):d.multiline_text(pt(x,y),t,fill=color,font=f(size),anchor='mm',align='center',spacing=6)
def hdim(a,b,y,t):
 p,q=pt(a,y),pt(b,y);d.line([p,q],fill=blue,width=2)
 for x in [a,b]:d.line([pt(x,y-.035),pt(x,y+.035)],fill=blue,width=2)
 label(t,(a+b)/2,y-.10,22,blue)
def vdim(x,a,b,t):
 d.line([pt(x,a),pt(x,b)],fill=blue,width=2)
 for y in [a,b]:d.line([pt(x-.035,y),pt(x+.035,y)],fill=blue,width=2)
 label(t,x+.10,(a+b)/2,23,blue)
d.text((65,38),'NORTH SIT-OUT / BALCONY ENTRANCE',fill=ink,font=f(37))
d.text((65,92),'Same arrangement on FIRST and SECOND floors  ·  17 November 2026',fill=blue,font=f(24))
d.text((65,137),'Inside looking NORTH  ·  WEST LEFT / EAST RIGHT  ·  Door shown closed for elevation',fill=ink,font=f(21))
row=r['floors'][0];win=row['window'];door=row['door']
a,joint,b=win['start'],win['end'],door['end']
win_mid,door_mid=(a+joint)/2,(joint+b)/2
box(.52,3.525,2.75,2.95,cream)
box(.52,.745,0,2.75,gray)
box(3.36,3.525,0,2.75,gray)
box(.745,a,0,2.75,cream)
box(b,3.36,0,2.75,cream)
box(a,joint,0,.88,cream)
box(a-.02,joint,.88,.90,'#454b49')
box(a-.02,a,.90,2.75,'#454b49')
box(a-.02,joint,2.75,2.77,'#454b49')
box(a,joint,.9,2.75,'#a6ccd0')
box(a,a+.045,.9,2.75,'#455856')
box(win_mid-.0225,win_mid+.0225,.9,2.75,'#455856')
box(a,joint,.9,.945,'#455856')
box(joint,b,0,2.75,'#b5d2d4')
box(joint-.025,joint+.025,0,2.75,'#455856')
box(b-.05,b,0,2.75,'#455856')
box(a,b,2.70,2.75,'#455856')
box(joint,b,2.375,2.425,'#455856')
box(joint+.04,b-.06,.015,2.365,'#97c2c7','#455856',5)
label('BALCONY DOOR\nOpens inward',door_mid,1.42,23)
label('FIXED TRANSOM',door_mid,2.56,17)
label(f"FIXED WINDOW\n{win['width']*1000:.1f} × 1850",win_mid,1.90,25)
label('900 mm wall / sill',win_mid,.44,23)
hdim(joint,b,-.13,f"{door['width']*1000:.1f} door bay")
hdim(a,joint,-.13,f"{win['width']*1000:.1f} window")
vdim(.30,0,.9,'900')
vdim(.01,0,2.75,'2750')
d.text((1240,250),'DOOR DIMENSIONS',fill=blue,font=f(23))
for i,t in enumerate([f"{door['width']*1000:.1f} × 2750 overall bay",'2400 door module head','350 fixed transom module',f"{door['frameClearWidth']*1000:.1f} frame-clear width",f"{door['modeledClearWidthAt90']*1000:.1f} with leaf at 90°"]):
 d.text((1240,295+i*43),t,fill=ink,font=f(20))
d.text((1240,620),'WALL RETURNS',fill=blue,font=f(23))
for i,t in enumerate(['P10: 152.4 mm (6 in)','P11: 228.6 mm (9 in)','Shared aluminium mullion']):
 d.text((1240,665+i*39),t,fill=ink,font=f(20))
d.rectangle((0,1260,1650,1300),fill='#e7eae3')
# Extend canvas to keep explanatory footer independent of the geometry.
out=Image.new('RGB',(1650,1390),'#f6f4ef');out.paste(im,(0,0));dd=ImageDraw.Draw(out)
dd.rectangle((0,1270,1650,1390),fill='#e7eae3')
dd.text((65,1295),'Profile, safety glazing, masonry support, hinges, locks and threshold weathering require final detailing.',font=f(21),fill=ink)
dd.text((65,1335),'The fixed window has 20 mm granite at the masonry reveals. The door and window share an aluminium mullion.',font=f(21),fill=ink)
out.save(R/'output/north-sitout-balcony-doors-elevation.png')
