"""Separate coordination proposal. No member or connection capacity is asserted."""
from pathlib import Path
import json, math, copy, csv, zipfile, struct
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent.parent
O=R/'output/lift-steel-option-1';O.mkdir(exist_ok=True)
source90=R/'revisions/revision-90-before-steel-lift/lift-shaft-model.json'
src=json.loads((source90 if source90.exists() else R/'output/lift-shaft/lift-shaft-model.json').read_text())
bx,bz=src['buildingOrigin']; objects=[]
colors={'lift':[.12,.46,.72,1],'house':[.90,.42,.12,1], 'balconies':[.90,.42,.12,.8], 'ground':[.90,.42,.12,.8], 'adjustment':[1,.72,.12,1], 'connections':[.1,.65,.57,.7], 'slabs':[.9,.42,.12,.2], 'enclosure':[.6,.8,.85,.12], 'concrete':[.62,.63,.61,1], 'plates':[.32,.38,.45,1], 'bolts':[.78,.80,.83,1], 'welds':[.86,.22,.43,1], 'bracing':[.12,.46,.72,1]}
def box(n,x,y,z,w,h,d,role='lift',floor=0,note='Illustrative geometry only; engineer to design'):
 o={'name':n,'p':[bx+x,y,bz+z],'s':[w,h,d],'role':role,'mat':role,'floor':floor,'kind':'proposal','note':note};objects.append(o);return o
def seg(n,a,b,width,depth,role='lift',floor=0):
 # Rectangular member of arbitrary direction; cross-section normal to its axis.
 u=[b[i]-a[i] for i in range(3)];L=math.sqrt(sum(t*t for t in u));u=[t/L for t in u]
 v=[-u[2],0,u[0]];vl=math.sqrt(sum(t*t for t in v))
 if vl<1e-9:v=[1,0,0]
 else:v=[t/vl for t in v]
 q=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]]
 verts=[]
 for p in [a,b]:
  for sv,sq in [(-1,-1),(1,-1),(1,1),(-1,1)]:verts.append([bx+p[0]+sv*width/2*v[0]+sq*depth/2*q[0],p[1]+sv*width/2*v[1]+sq*depth/2*q[1],bz+p[2]+sv*width/2*v[2]+sq*depth/2*q[2]])
 objects.append({'name':n,'vertices':verts,'faces':[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'role':role,'mat':role,'floor':floor,'note':'Trial section envelope; hollow walls not resolved. Not fabrication dimensions.'})
def hexagon(n,x,y,z,rad,length,axis='y'):
 verts=[]
 for t in [-length/2,length/2]:
  for i in range(6):
   a=i*math.pi/3; p=[rad*math.cos(a),t,rad*math.sin(a)]
   if axis=='x':p=[t,rad*math.cos(a),rad*math.sin(a)]
   verts.append([bx+x+p[0],y+p[1],bz+z+p[2]])
 objects.append({'name':n,'vertices':verts,'faces':[[0,5,4,3,2,1],[6,7,8,9,10,11]]+[[i,(i+1)%6,(i+1)%6+6,i+6] for i in range(6)],'role':'bolts','mat':'bolts','floor':0,'note':'Example M20 bolt/nut visual. Diameter, grade, count and pretension TBD.'})
def fastener(n,x,y,z,axis='y'):
 if axis=='y':
  box(n+' rod',x,y-.1,z,.020,.24,.020,'bolts');box(n+' washer',x,y,z,.044,.004,.044,'bolts');hexagon(n+' hex nut',x,y+.015,z,.017,.017)
 else:
  box(n+' rod',x,y,z,.08,.020,.020,'bolts');box(n+' washer',x+.023,y,z,.004,.044,.044,'bolts');hexagon(n+' hex nut',x+.036,y,z,.017,.017,'x');hexagon(n+' bolt head',x-.035,y,z,.017,.013,'x')
# Existing RCC supports and original balconies only. Earlier added RCC beams are proposals,
# not evidence of as-built beams. Keep them out of the existing-house color.
def clip_x(poly,limit):
 out=[]
 for a,b in zip(poly,poly[1:]+poly[:1]):
  ia=a[0]<=limit;ib=b[0]<=limit
  if ia:out.append(a)
  if ia!=ib:
   t=(limit-a[0])/(b[0]-a[0]);out.append([limit,a[1]+t*(b[1]-a[1])])
 return out
for o in src['objects']:
 if (o['role']=='house' and o.get('kind')=='pillar') or o['role'] in ['balconies','ground','adjustment']:
  q=copy.deepcopy(o)
  if o['role'] in ['balconies','ground','adjustment']:
   q['sourceGeometry']=copy.deepcopy(o)
   # Proposed slab notch at the enlarged shaft; never cut the main-villa source.
   if 'poly' in q:q['poly']=clip_x(q['poly'],bx+5.825)
   elif 'p' in q:
    left=q['p'][0]-q['s'][0]/2;right=min(q['p'][0]+q['s'][0]/2,bx+5.825)
    if right<=left:continue
    q['p'][0]=(left+right)/2;q['s'][0]=right-left
   q['note']='Original balcony context, clipped at proposed shaft line; slab removal/support requires engineer.'
  objects.append(q)
# Four new columns north of P12, without using P12 as an assumed lift support.
# 50 mm coordination margin is NOT a manufacturer-approved rail/bracket allowance.
xe,xw,zs,zn=5.925,7.725,11.287,13.367
clear=(6.075,7.575,11.437,13.217)
levels=[.624,3.870,7.020,10.170]; top=14.670;pit=-.726
cols=[('S1',xe,zs),('S2',xe,zn),('S3',xw,zn),('S4',xw,zs)]
for name,x,z in cols:
 box(name+' trial SHS 200x200x8',x,(.624+top)/2,z,.2,top-.624,.2)
 box('J1 '+name+' example base plate 300x300x20',x,.614,z,.30,.020,.30,'plates')
 box('J1 '+name+' grout zone',x,.587,z,.30,.034,.30,'concrete')
 for dx in [-.125,.125]:
  for dz in [-.125,.125]:fastener('J1 '+name+' anchor',x+dx,.645,z+dz)
 for dx in [-.102,.102]:box('J1 '+name+' weld marker / size TBD',x+dx,.632,z,.008,.008,.20,'welds')
 # Collar markers, not an engineered SHS splice or cut position.
 y=7.55
 box('J3 '+name+' splice plate example',x-.112,y,z,.016,.40,.28,'plates')
 for dy in [-.125,.125]:
  for dz in [-.08,.08]:fastener('J3 '+name+' splice fastener',x-.112,y+dy,z+dz,'x')
for f,y in enumerate(levels+[top]):
 center=y-.15
 for n,a,b in [('south',(xe,center,zs),(xw,center,zs)),('north',(xe,center,zn),(xw,center,zn)),('west',(xw,center,zs),(xw,center,zn)),('east',(xe,center,zs),(xe,center,zn))]:
  seg('Ring '+n+' trial RHS 300x150x8',a,b,.15,.30,'lift',min(f,3))
 for name,x,z in cols:
  # Bolted beam-end joint symbol on outside east/west column face.
  px=x+(-.112 if x==xe else .112)
  box('J2 '+name+' beam end-plate / diaphragm concept',px,center,z,.016,.38,.28,'plates',min(f,3))
  for dy in [-.115,.115]:
   for dz in [-.075,.075]:fastener('J2 '+name+' beam bolt',px,center+dy,z+dz,'x')
  box('J2 '+name+' shop weld marker',px,center+.16,z,.008,.008,.28,'welds')
 # North/west bracing only, outside clear shaft; no bracing across east doors.
 if f<4:
  lo=y+.20;hi=(levels+[top])[f+1]-.50
  seg('West-plane X brace A', (xw,lo,zs),(xw,hi,zn),.075,.075,'bracing',f)
  seg('West-plane X brace B', (xw,hi,zs),(xw,lo,zn),.075,.075,'bracing',f)
  seg('North-plane X brace A', (xe,lo,zn),(xw,hi,zn),.075,.075,'bracing',f)
  seg('North-plane X brace B', (xe,hi,zn),(xw,lo,zn),.075,.075,'bracing',f)
  for x,z in [(xe,zn),(xw,zn),(xw,zs)]:
   box('J4 brace gusset example / engineer geometry',x,lo,z,.016,.25,.25,'plates',f)
   for dy in [-.07,.07]:fastener('J4 brace bolt symbol',x,lo+dy,z,'x')
# Hollow RCC pit; shell thickness is a display assumption, reinforcement and foundation TBD.
x0,x1,z0,z1=5.575,8.075,10.937,13.717
wall=.25;base=.30
box('RCC pit base / thickness TBD', (x0+x1)/2,pit-base/2,(z0+z1)/2,x1-x0,base,z1-z0,'concrete')
for name,x,z,w,d in [('east',x0+wall/2,(z0+z1)/2,wall,z1-z0),('west',x1-wall/2,(z0+z1)/2,wall,z1-z0),('south',(x0+x1)/2,z0+wall/2,x1-x0-2*wall,wall),('north',(x0+x1)/2,z1-wall/2,x1-x0-2*wall,wall)]:
 box('RCC '+name+' pit wall to plinth / reinforcement TBD',x,(pit+.550)/2,z,w,.550-pit,d,'concrete')
for name,x,z in cols:box('RCC '+name+' pedestal / design TBD',x,(pit+.570)/2,z,.3,.570-pit,.3,'concrete')
# Expanded access plate shown separately from the original drawing balconies.
for f,y in enumerate(levels):
 box('Proposed 1200 mm nominal access slab / deck system TBD', (4.625+5.825)/2,y-.075,(12.337+13.467)/2,1.2,.150,13.467-12.337,'connections',f)
 # Extend the access back toward the existing balcony connection at the south.
 box('Proposed threshold bridge / manufacturer coordination TBD',5.95,y-.025,12.327,.250,.050,.8,'connections',f)
 if f:
  seg('P11–P12 trial steel house-face beam', (3.36,y-.15,11.022),(7.825,y-.15,11.022),.15,.3,'connections',f)
  box('J5 existing RCC bracket concept / anchor design TBD',7.6,y-.18,11.153,.32,.40,.016,'plates',f)
  for x in [7.5,7.7]:
   for dy in [-.1,.1]:box('J5 existing RCC anchor symbol / no drilling layout',x,y-.18+dy,11.18,.020,.020,.06,'bolts',f)
 else:seg('Ground P11–P12 trial steel house-face beam',(3.36,.474,11.022),(7.825,.474,11.022),.15,.30,'connections')
 # Door reference plane, not an actual approved lift product.
 box('800x2100 centered east door reference',6.075,y+1.05,12.327,.025,2.1,.8,'enclosure',f)
 box('J6 landing deck edge / deck and threshold design TBD',5.62,y-.09,(11.137+13.467)/2,.08,.18,13.467-11.137,'connections',f)
box('1780x1500 finished-clear shaft reference',6.825,(.624+14.37)/2,12.327,1.5,14.37-.624,1.78,'enclosure')
data={'title':'Option 1 — steel lift proposal','buildingOrigin':[bx,bz],'objects':objects,'materials':colors,'units':'metres','status':'COORDINATION PROPOSAL — NOT FOR FABRICATION','clearShaftMM':[1780,1500],'outerSteelEnvelopeMM':[2280,2000],'floorLevels':levels,'pitFloor':pit,'minimumOverheadUnderside':14.37,'ringTop':top,'notes':['Independent four-column shaft concept; existing P12 is retained, not assigned lift load.','New steel frame moves north of P12; enlarged/taller shaft approved and applied in R90. Parking/access coordination remains.','All trial sections, plate sizes, bolts and weld graphics are illustrative and uncalculated.','Concrete shell leaves the lift pit hollow. Footing size, founding depth, reinforcement and waterproofing are not designed.']}
(O/'steel-model.json').write_text(json.dumps(data,separators=(',',':')))
template=(R/'scripts/lift-shaft-template.html').read_text()
template=template.replace('Lift shaft structure','Option 1 · Steel proposal').replace('1780 W × 1500 D mm<br>First-floor balcony even · gold addition','1780 × 1500 mm finished CLEAR<br>Trial frame · not for fabrication')
template=template.replace('Added lift columns & ring beams','Trial steel columns & ring beams').replace('Attached house structure / P12','Existing RCC house / P11 & P12').replace('Shaft enclosure & doors','Clear shaft & door references')
extra=''
for r,label,c in [('concrete','RCC pit / plinth base','#9e9f9b'),('plates','Joint plates / J1–J6','#526173'),('bolts','Bolt heads, nuts & washers','#c7ccd4'),('welds','Weld markers · size TBD','#db386e'),('bracing','West / north bracing','#1f75b8')]:
 extra+=f'<label><input type="checkbox" id="{r}" checked><span class="swatch" style="background:{c}"></span>{label}</label>'
template=template.replace('<label><input type="checkbox" id="labels"',extra+'<label><input type="checkbox" id="labels"')
template=template.replace("'slabs','enclosure']","'slabs','enclosure','concrete','plates','bolts','welds','bracing']")
template=template.replace('geom.setIndex(o.faces.flat())','geom.setIndex(o.faces.flatMap(f=>f.slice(1,-1).flatMap((_,i)=>[f[0],f[i+1],f[i+2]])))')
start=template.index('R89 ·');end=template.index('</div><script>',start)
template=template[:start]+'PRELIMINARY · All steel, plates, bolts, welds and RCC sizes need engineered design. Owner approved larger footprint / taller shaft; engineering pending.'+template[end:]
template=template.replace("let target=new THREE.Vector3(-1.15,6.5,-.7),radius=23","let target=new THREE.Vector3(-1.15,7,.0),radius=28").replace('target.set(-1.15,6.5,-.7)','target.set(-1.15,7,.0)').replace('r=23','r=28')
start=template.index("for(const [n,c]of Object.entries(");end=template.index('function animate()',start)
template=template[:start]+"for(const [n,x,z]of [['S1',5.925,11.287],['S2',5.925,13.367],['S3',7.725,13.367],['S4',7.725,11.287],['P12',7.6,11.022],['P11',3.585,11.022]])tag(n,x-7.075,n.startsWith('S')?14.9:10.4,z-11.797);for(const [n,y]of [['Pit floor',-.726],['Ground',.624],['First',3.87],['Second',7.02],['Terrace',10.17],['Overhead underside',14.37]])tag(n+' '+y.toFixed(3)+' m',1.65,y,1.6);"+template[end:]
template=template.replace("+' · original slab outline'","+' · proposal geometry'")
template=template.replace("el.textContent=o.name+", "el.textContent=(o.note||'')+' · '+o.name+")
template=template.replace('/*THREE*/',(R/'vendor/three.min.js').read_text()).replace('/*DATA*/',json.dumps(data,separators=(',',':')))
(O/'steel-viewer.html').write_text(template)
rows=[['Item','Trial modeling size','Required for construction'],['S1–S4 columns','SHS 200 × 200 × 8 mm','TBD by structural engineer; grade, buckling, deflection, reactions'],['Ring / P11–P12 beams','RHS 300 × 150 × 8 mm','TBD; spans, landing loads, rail reactions, moment/shear'],['West/north braces','SHS 75 × 75 × 5 mm','TBD; stability, seismic/wind, gussets'],['Base plate J1','300 × 300 × 20 mm','TBD; plate bending, stiffeners, foundation reaction'],['End / splice / gusset plates J2–J4','16 mm visual thickness','TBD; SHS local-wall strength, diaphragms, bolt groups'],['Bolts / nuts / washers','M20 visual examples','TBD diameter/count/grade/pretension; no torque specified'],['Welds','Pink markers only — no weld size','TBD weld throat/length/type, qualified welding and inspection'],['RCC pit walls / base','250 / 300 mm visual shells','TBD soil, water pressure, reactions, reinforcement, footings'],['RCC pedestal','300 mm square visual envelope','TBD bearing, anchor embedment, edge distance, footing overlap'],['Access decks / cantilevers J6','150 mm deck envelope','TBD complete support and guard/threshold design'],['RCC attachment J5','Bracket and anchor symbols','TBD surveyed RCC/rebar and engineered fixings']]
with (O/'trial-member-schedule.csv').open('w',newline='') as f:csv.writer(f).writerows(rows)
# Static review board and enlarged joint concepts, drawn directly from the model.
font='/System/Library/Fonts/Supplemental/Arial.ttf'
def F(n):return ImageFont.truetype(font,n)
im=Image.new('RGB',(1800,1850),'#eef2f5');dr=ImageDraw.Draw(im)
def txt(x,y,s,n=25,c='#243442'):dr.text((x,y),s,font=F(n),fill=c)
txt(60,38,'OPTION 1 — STEEL LIFT / RCC PIT + PLINTH BASE',40)
txt(60,100,'COORDINATION PROPOSAL • Trial sections and joints are not fabrication specifications',24,'#b34435')
for i,(s,c) in enumerate([('BLUE  New steel / bracing','#1f75b8'),('ORANGE  Existing RCC house / original balcony','#c35f1c'),('GREY  Hollow RCC pit and plinth base','#737570'),('SILVER / PINK  Plates, bolts and weld markers','#526173'),('GOLD  First-floor adjustment • TEAL  proposed access','#288a7b')]):txt(60,160+i*36,s,23,c)
def project(p):
 x,y,z=p;x-=bx+7.075;z-=bz+12.1
 return (1120+78*(.78*x+.62*z),1470-78*y+78*(.24*x-.3*z))
faces=[]
for o in objects:
 if o['role'] in ['enclosure','slabs']:continue
 if 'vertices' in o:verts=o['vertices'];ff=o['faces']
 elif 'poly' in o:
  N=len(o['poly']);verts=[(x,o['y'],z) for x,z in o['poly']]+[(x,o['y']+o['h'],z) for x,z in o['poly']];ff=[list(range(N)),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c=math.cos(a);s=math.sin(a)
  verts=[(x+dx*c+dz*s,y+dy,z-dx*s+dz*c) for dx,dy,dz in [(-w/2,-h/2,-d/2),(w/2,-h/2,-d/2),(w/2,-h/2,d/2),(-w/2,-h/2,d/2),(-w/2,h/2,-d/2),(w/2,h/2,-d/2),(w/2,h/2,d/2),(-w/2,h/2,d/2)]];ff=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[0,3,2,1]]
 for i,ids in enumerate(ff):
  pp=[verts[j] for j in ids];depth=sum(-.62*p[0]+.78*p[2]+.35*p[1] for p in pp)/len(pp);basec=colors[o['role']][:3];factor=[.76,.86,.90,.70,1.08,.60][i%6];color=tuple(min(255,int(v*255*factor)) for v in basec);faces.append((depth,[project(p) for p in pp],color))
for _,p,c in sorted(faces,key=lambda t:t[0]):dr.polygon(p,fill=c,outline=tuple(int(v*.7) for v in c))
for n,x,z in cols:
 X,Y=project((bx+x,14.9,bz+z));txt(X,Y,n,20)
for name,y in [('Pit floor',pit),('GF',.624),('First',3.87),('Second',7.02),('Terrace',10.17),('Overhead underside',14.37)]:
 X,Y=project((bx+8.075,y,bz+13.717));dr.line((X+10,Y,1710,Y),fill='#a9b4bf',width=2);txt(1480,Y-24,name,21);txt(1480,Y+4,f'{y:+.3f} m',19)
txt(60,390,'Quote / coordination dimensions',29)
for i,s in enumerate(['Finished clear: 1780 W × 1500 D mm','Four east-facing stops: 800 × 2100 doors','Pit clear depth: 1350 mm below GF','Overhead clear height: 4200 mm','Travel in villa: 9546 mm; quote: 10500 mm','Trial outer frame: 2280 W × 2000 D mm','Four independent new columns north of P12','No assumed lift load added to existing P12','Concrete base leaves the pit hollow']):txt(60,445+i*37,s,23)
txt(60,830,'Connection IDs',29)
for i,s in enumerate(['J1  Base plate + anchors + grout + weld','J2  Beam-end plate / SHS diaphragm concept','J3  Bolted module splice concept','J4  Bracing gussets / bolted ends','J5  Engineered brackets to existing RCC','J6  Landing beams / deck / threshold']):txt(60,880+i*38,s,22)
txt(60,1180,'Trial section envelopes ONLY',29)
for i,s in enumerate(['Columns: SHS 200 × 200 × 8','Beams: RHS 300 × 150 × 8','Braces: SHS 75 × 75 × 5','Example M20 nuts / bolts / washers','Required sizes, grades, welds and anchors: TBD']):txt(60,1230+i*37,s,22)
txt(60,1700,'Larger footprint / higher north shaft approved by owner; applied in main villa revision 90.',23)
txt(60,1740,'Manufacturer GA, reaction loads, pit/overhead details and engineer design required before purchasing steel.',23)
txt(60,1780,'Foundation clash with existing P12 footing, parking, balcony support, fire enclosure and erection remain unresolved.',22)
im.save(O/'steel-proposal.png')
# Readable enlarged joint diagrams, rather than pretending tiny bolts are fabrication detail.
im=Image.new('RGB',(1800,1260),'#f7f8fa');dr=ImageDraw.Draw(im)
txt(60,35,'STEEL CONNECTION CONCEPTS — NOT SHOP DRAWINGS',37)
txt(60,95,'Visible bolts have separate nut / washer / head graphics. Welds are pink; weld size is unassigned.',23)
for x,y,title in [(60,160,'J1 · Column base on RCC plinth'),(920,160,'J2 / J3 · Beam joint / module splice'),(60,710,'J4 · External bracing'),(920,710,'J5 / J6 · RCC / landing interface')]:
 dr.rounded_rectangle((x,y,x+790,y+480),radius=14,fill='white',outline='#ccd5de',width=2);txt(x+24,y+20,title,27)
# Base section.
dr.rectangle((310,320,500,475),fill='#1f75b8');dr.rectangle((260,475,550,494),fill='#526173');dr.rectangle((260,498,550,521),fill='#d9d6cb');dr.rectangle((215,523,595,620),fill='#9e9f9b')
for x in [285,525]:
 dr.rectangle((x-5,449,x+5,593),fill='#858f9c');dr.rectangle((x-17,464,x+17,475),fill='#c7ccd4');dr.rectangle((x-13,451,x+13,464),fill='#c7ccd4')
dr.line((310,473,500,473),fill='#db386e',width=7)
txt(85,235,'Steel → weld → plate → grout → reinforced concrete',21);txt(85,650,'Anchor embedment, edge distances and footing: engineer to design',20)
# Beam/end plate with outside bolt access, SHS diaphragm abstract.
dr.rectangle((1120,290,1260,530),fill='#1f75b8');dr.rectangle((1283,350,1610,470),fill='#1f75b8');dr.rectangle((1263,318,1281,505),fill='#526173')
for y in [336,487]:
 dr.rectangle((1240,y-5,1314,y+5),fill='#c7ccd4');dr.ellipse((1252,y-12,1276,y+12),fill='#c7ccd4',outline='#526173');dr.ellipse((1290,y-12,1314,y+12),fill='#c7ccd4',outline='#526173')
dr.line((1285,350,1285,470),fill='#db386e',width=7)
txt(947,555,'Hollow-column wall / diaphragm and bolt access need design.',21);txt(947,592,'No threaded bolt assumed to grip an unsupported tube wall.',21);txt(947,650,'Splice location and full force transfer are not calculated.',20)
# Brace gusset.
dr.rectangle((190,833,295,1080),fill='#1f75b8');dr.polygon([(300,965),(440,1060),(300,1060)],fill='#526173');dr.line((355,1025,635,858),fill='#1f75b8',width=45)
for x,y in [(350,1025),(390,1000)]:dr.ellipse((x-12,y-12,x+12,y+12),fill='#c7ccd4',outline='#526173')
txt(85,1110,'Bracing outside clear shaft, north and west faces only.',21);txt(85,1150,'Gusset, end weld/bolts and brace force: TBD.',21)
# Existing RCC bracket.
dr.rectangle((1070,850,1200,1080),fill='#e66b1f');dr.rectangle((1204,896,1221,1045),fill='#526173');dr.rectangle((1222,1000,1470,1022),fill='#526173');dr.rectangle((1260,936,1570,1000),fill='#1aa692')
for y in [921,1018]:dr.line((1120,y,1243,y),fill='#c7ccd4',width=8);dr.ellipse((1226,y-10,1246,y+10),fill='#c7ccd4')
txt(947,1110,'Scan existing RCC/rebar before designing fixings.',21);txt(947,1150,'Landing support, uplift/torsion, waterproof threshold: TBD.',21)
im.save(O/'joint-concepts.png')
readme='''# Option 1 — steel lift / concrete pit and plinth base

PRELIMINARY COORDINATION PROPOSAL. NOT FOR FABRICATION OR PROCUREMENT.

## Supplier document and dimensional correction

The supplied PDF is an OTIS Gen2 Prime offer, not a KONE offer. The document specifies four stops despite the filename saying three. Pages 3–4 require 1780 mm entrance-facing width × 1500 mm depth MINIMUM CLEAR AFTER PLASTERING, 1350 mm pit, 4200 mm overhead, 800 × 2100 mm doors and 10500 mm travel. The existing model incorrectly treats 1780 × 1500 as the exterior reservation. This proposal corrects the interpretation, not an approved supplier layout.

Villa stops retained at +624 / +3870 / +7020 / +10170 mm, travel 9546 mm. Supplier must reconcile travel. Pit finished floor is -726 mm relative to site datum; base thickness/founding depth are separate. Minimum overhead underside is +14370 mm; a 300 mm visual top beam reaches +14670 mm. Hook, lifting-beam, machine/support, rail brackets and roof/enclosure construction need the manufacturer's general arrangement and reactions. Nothing may reduce required finished clearances.

## Steel arrangement

Four independent new steel columns are placed north of existing P12; P12 is retained as existing RCC and has no assumed lift load. This avoids relying on unknown P12 capacity, but the new footing can clash with P12's existing footing: excavation and foundations require survey/design. Trial outer steel envelope is 2280 mm entrance width × 2000 mm depth, excluding plate projections, fire enclosure, external finishes and footing. A 50 mm coordination margin per clear face is an arbitrary study allowance, NOT an approved rail/bracket or lining clearance. These items could enlarge the footprint further. The east entrance remains.

Shop-welded components and site-bolted joints are shown as concepts. J1 is base plate/anchors/grout; J2 beam end plate with engineered hollow-column diaphragms; J3 module splice; J4 external north/west braces; J5 RCC bracket; J6 landing edge/threshold. No ordinary nut is assumed welded to make a structural threaded connection. Bolt grade, diameter, number, locking/pretension method, hole size, embedment, weld type/throat/length, splice location and corrosion/fire treatment require engineered specifications. Pink lines identify weld locations only.

The attached CSV distinguishes trial visual sizes from REQUIRED sizes, which remain TBD. Columns SHS 200×200×8, ring/house-face beams RHS 300×150×8, braces SHS 75×75×5, example M20 fasteners, 16 mm plates and a 300×300×20 base plate are UNCALCULATED example geometry, not recommendations or minimum sizes. The 4.465 m P11–P12 beams and widened access/deck are especially not verified for strength, deflection, torsion or cantilever support. The model does not assert a complete engineered load path. Prior added beams were conceptual; orange is limited to existing pillar context and original slabs, not proposed beams.

## Reinforced concrete base to plinth

Grey represents a hollow waterproof pit shell/base and column pedestals up to the ground/plinth interface. The ground landing stays +624 mm. The pit is not filled to plinth level. Wall/base thicknesses 250/300 mm and pedestal 300 mm square are visual envelopes only: engineer determines concrete grade, reinforcement, footing/pile choice, founding depth, water uplift, anchor reinforcement, joints and waterproofing. No reinforcement bars or unverified bar schedule have been invented. Clear finished pit floor and shaft must be coordinated with supplier; concrete geometry is deliberately separate from steel.

## Access, existing house and approvals

Original floor-specific balcony profiles and gold first-floor adjustment are retained as source metadata, but clipped at the proposed shaft line in this option to avoid slab intrusion into the new clear hoistway. That slab notch/removal needs engineering. Teal access extensions are 1200 mm nominal slab width, not verified clear walking width after guards/finishes. They change with the larger, north-shifted shaft and need detailed circulation/door-swing/guard coordination; no accessible-route compliance is claimed. R90 applies an enlarged parking roof notch; car1 clashes with the new ground landing and remains at its existing position. The owner requested a separate study moving bay1 east of the pedestrian gate. Check swept path, doors and occupied access; this parking study has not yet been applied.

Traditional Vastu review: the previously approved northwest lift position is retained broadly, but a larger north footprint and significantly taller shaft introduce new uncertainty about heavier northern construction. Owner explicitly approved that enlarged/taller northern-shaft uncertainty and the steel option has now been applied to main villa revision 90. Traditional guidance is not scientifically established structural guidance or universal Vastu certification. A separate east-car-bay study is pending northeast-parking exception approval.

## Information to request before structural design

Confirm whether the chosen supplier is OTIS or KONE; obtain that supplier's signed GA with finished hoistway/pit/overhead, actual four-stop levels, rail/bracket locations and loads, buffer/pit forces, machine/overhead/hoisting-hook reactions, electrical and ventilation requirements, approved shaft enclosure/fire specification and allowable shaft movements. Structural engineer then designs the complete shaft, widened balconies, P11/P12 retrofit interfaces and concrete foundation from an as-built RCC/rebar survey and soil data. The manufacturer must confirm clear shaft/car/door fit.

Reference: [Hilti steel-to-concrete engineering manuals](https://www.hilti.in/content/landing-page/local/technical-manual) and [SCI moment-resisting connection guidance](https://steelconstruction.info/topics/design/moment-resisting-connections). These support the need to design connections for forces; they do not validate any trial size in this proposal.

## Files

Open steel-viewer.html in a browser: orbit, zoom, pan, toggle concrete/plates/bolts/welds and click members. steel-proposal.png is the static overview; joint-concepts.png enlarges connection types; steel-model.json is editable geometry; trial-member-schedule.csv is for engineer review. Option 2 (RCC alternative) is not yet prepared; this delivery develops Option 1 as requested.
'''
(O/'README.md').write_text(readme)
# Portable GLB of the same isolated proposal, with per-member names and notes.
g={'asset':{'version':'2.0','generator':'Villa steel proposal — not for fabrication'},'scene':0,'scenes':[{'nodes':[]}],'nodes':[],'meshes':[],'materials':[],'bufferViews':[],'accessors':[],'buffers':[{}],'extras':{'status':data['status'],'notes':data['notes']}}
roles=list(colors);binary=bytearray()
for r in roles:g['materials'].append({'name':r,'pbrMetallicRoughness':{'baseColorFactor':colors[r],'metallicFactor':.4 if r in ['lift','plates','bolts','bracing'] else 0,'roughnessFactor':.65},'doubleSided':True,'alphaMode':'BLEND' if colors[r][3]<1 else 'OPAQUE'})
def acc(values):
 binary.extend(b'\0'*((-len(binary))%4));off=len(binary);binary.extend(struct.pack('<'+'f'*len(values),*values));view=len(g['bufferViews']);g['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(values)*4,'target':34962});index=len(g['accessors']);g['accessors'].append({'bufferView':view,'componentType':5126,'count':len(values)//3,'type':'VEC3','min':[min(values[i::3]) for i in range(3)],'max':[max(values[i::3]) for i in range(3)]});return index
for o in objects:
 if 'vertices' in o:verts=o['vertices'];ff=o['faces']
 elif 'poly' in o:
  N=len(o['poly']);verts=[(x,o['y'],z) for x,z in o['poly']]+[(x,o['y']+o['h'],z) for x,z in o['poly']];ff=[list(range(N)),list(range(N,2*N))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
 else:
  x,y,z=o['p'];w,h,d=o['s'];a=o.get('rot',0);c=math.cos(a);s=math.sin(a)
  verts=[(x+dx*c+dz*s,y+dy,z-dx*s+dz*c) for dx,dy,dz in [(-w/2,-h/2,-d/2),(w/2,-h/2,-d/2),(w/2,-h/2,d/2),(-w/2,-h/2,d/2),(-w/2,h/2,-d/2),(w/2,h/2,-d/2),(w/2,h/2,d/2),(-w/2,h/2,d/2)]];ff=[[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[0,3,2,1]]
 pos=[];norm=[]
 for face in ff:
  for j in range(1,len(face)-1):
   t=[verts[face[0]],verts[face[j]],verts[face[j+1]]];u=[t[1][i]-t[0][i] for i in range(3)];v=[t[2][i]-t[0][i] for i in range(3)];n=[u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]];L=math.sqrt(sum(k*k for k in n)) or 1
   for p in t:pos.extend(p);norm.extend(k/L for k in n)
 mesh=len(g['meshes']);g['meshes'].append({'primitives':[{'attributes':{'POSITION':acc(pos),'NORMAL':acc(norm)},'material':roles.index(o['role'])}]});g['scenes'][0]['nodes'].append(len(g['nodes']));g['nodes'].append({'mesh':mesh,'name':o['name'],'extras':{'role':o['role'],'note':o.get('note','Coordination only')}})
g['buffers'][0]['byteLength']=len(binary);j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);binary.extend(b'\0'*((-len(binary))%4))
(O/'steel-option-1.glb').write_bytes(struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary)
with zipfile.ZipFile(O/'steel-option-1-package.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in O.iterdir():
  if p.suffix!='.zip':z.write(p,p.name)
assert clear[1]-clear[0]==1.5
assert abs(clear[3]-clear[2]-1.78)<1e-8
assert abs(.624-pit-1.35)<1e-8
assert abs(14.37-10.17-4.2)<1e-8
assert all(o['role'] in colors for o in objects)
print(json.dumps({'objects':len(objects),'output':str(O),'mainVillaUnchanged':True}))
