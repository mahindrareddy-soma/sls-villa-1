from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1];m=json.loads((root/'output/villa-002-model.json').read_text())
img=Image.new('RGB',(1800,1050),'#f5f3ee');d=ImageDraw.Draw(img)
font='/System/Library/Fonts/Supplemental/Arial.ttf'
f=ImageFont.truetype(font,19);h=ImageFont.truetype(font,32);small=ImageFont.truetype(font,16)
d.text((45,28),'REVISION 31  /  TERRACE GRILL',font=h,fill='#293e35')
d.text((45,76),'3 ft stainless-steel grill above remaining parapets • Open stairwell retained',font=f,fill='#58655c')
verts=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]]
faces=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]
# Orthographic drawing from northeast, generated directly from model box geometry.
cam=(.75,.70,.85);n=math.sqrt(sum(x*x for x in cam));cam=tuple(x/n for x in cam)
r=(cam[2],0,-cam[0]);n=math.sqrt(sum(x*x for x in r));r=tuple(x/n for x in r)
u=(cam[1]*r[2]-cam[2]*r[1],cam[2]*r[0]-cam[0]*r[2],cam[0]*r[1]-cam[1]*r[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
centre=(m['buildingOrigin'][0]+3.7,11.7,m['buildingOrigin'][1]+5.4)
def transform(o):
 if 'vertices' in o:return [tuple(p[i]-centre[i] for i in range(3)) for p in o['vertices']]
 out=[];q=o.get('quat')
 if q is None:q=[0,math.sin(o.get('rot',0)/2),0,math.cos(o.get('rot',0)/2)]
 x,y,z,w=q
 for v in verts:
  a,b,c=[v[i]*o['s'][i] for i in range(3)]
  vv=((1-2*y*y-2*z*z)*a+(2*x*y-2*z*w)*b+(2*x*z+2*y*w)*c,(2*x*y+2*z*w)*a+(1-2*x*x-2*z*z)*b+(2*y*z-2*x*w)*c,(2*x*z-2*y*w)*a+(2*y*z+2*x*w)*b+(1-2*x*x-2*y*y)*c)
  out.append(tuple(vv[i]+o['p'][i]-centre[i] for i in range(3)))
 return out
for panel,roof in enumerate([True,False]):
 cx=450+panel*900;cy=535;sc=53
 d.text((45+panel*900,118),'ROOFS ON' if roof else 'ROOFS HIDDEN — WALLS & ACCESS',font=f,fill='#293e35')
 polys=[];depth=np.full((800,880),-np.inf);pixels=np.full((800,880,3),(245,243,238),dtype=np.uint8)
 for o in m['objects']:
  if o['kind']=='pillar-marker':continue
  include_lower=o['floor']==2 and 'p' in o and o['p'][0]-m['buildingOrigin'][0]>7.6 and 3.74<o['p'][2]-m['buildingOrigin'][1]<6.10 and o['kind'] in ['structure','opening']
  if o['floor']!=3 and not include_lower and not (o['floor']==2 and o['kind']=='stairs'):continue
  if 'p' not in o and 'vertices' not in o:continue
  if not roof and o['kind']=='terrace-roof':continue
  vv=transform(o);color=m['materials'][o['mat']][:3]
  for face in o.get('faces',faces):
   pp=[vv[i] for i in face];aa=[pp[1][k]-pp[0][k] for k in range(3)];bb=[pp[2][k]-pp[0][k] for k in range(3)]
   normal=(aa[1]*bb[2]-aa[2]*bb[1],aa[2]*bb[0]-aa[0]*bb[2],aa[0]*bb[1]-aa[1]*bb[0]);nn=math.sqrt(dot(normal,normal))
   shade=.72+.24*abs(dot(normal,(.3,.85,.4)))/max(nn,1e-8)
   col=tuple(min(255,int(c*255*shade)) for c in color)
   points=[(440+dot(p,r)*sc,390-dot(p,u)*sc,dot(p,cam)) for p in pp]
   for ids in [(0,1,2),(0,2,3)]:
    a,b,c=[points[i] for i in ids]
    loX=max(0,int(min(a[0],b[0],c[0])));hiX=min(879,math.ceil(max(a[0],b[0],c[0])))
    loY=max(0,int(min(a[1],b[1],c[1])));hiY=min(799,math.ceil(max(a[1],b[1],c[1])))
    if hiX<loX or hiY<loY:continue
    denom=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
    if abs(denom)<1e-9:continue
    yy,xx=np.mgrid[loY:hiY+1,loX:hiX+1];xx=xx+.5;yy=yy+.5
    wa=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/denom
    wb=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/denom;wc=1-wa-wb
    zz=wa*a[2]+wb*b[2]+wc*c[2];dd=depth[loY:hiY+1,loX:hiX+1]
    mask=(wa>=-1e-7)&(wb>=-1e-7)&(wc>=-1e-7)&(zz>dd)
    dd[mask]=zz[mask];pixels[loY:hiY+1,loX:hiX+1][mask]=col
 img.paste(Image.fromarray(pixels),(10+panel*900,145))
 d.text((45+panel*900,895),'West enclosure is solid to the sloping canopy' if not roof else 'North-falling terracotta roofs retained',font=small,fill='#374c41')
 d.text((45+panel*900,925),'Two 1200 × 1200 mm west windows; slab-level beam' if not roof else 'P06–P07 slab-level beam: conceptual 300 × 300 mm',font=small,fill='#374c41')
d.line((900,125,900,960),fill='#d8d4cc',width=2)
d.text((45,998),'BOUNDARIES: South / west plot walls 10 ft • R25 west divider 1 ft above deck',font=f,fill='#293e35')
img.save(root/'output/terrace-revision-28-preview.png')
img.save(root/'output/terrace-revision-30-preview.png')

img.save(root/'output/terrace-revision-31-preview.png')
