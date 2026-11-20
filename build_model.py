"""Villa 002 reconstructed from visible Autodesk drawings, on Villa 001's plot.
All geometric coordinates are metres; +Y is up, +Z is the entrance / north side.
"""
import math, json, struct, base64, copy, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'output'
if '--east-canopy-proposal' in sys.argv:OUT=OUT/'east-canopy-revision-53-proposal'
OUT.mkdir(exist_ok=True)
W,D=7.825,11.137
s=-.217/W
rx=13.142/math.sqrt(1+s*s); rz=s*rx
rear_z=4.763+s*3.392
left_front=23.286
r,R=16.116,21.075
d=math.hypot(rx,rz-left_front); a=(r*r-R*R+d*d)/(2*d); h=math.sqrt(r*r-a*a)
fx=a*rx/d-h*(rz-left_front)/d
fz=left_front+a*(rz-left_front)/d+h*rx/d
PX,PZ=3.390,rear_z
plot=[[0,0],[rx,rz],[fx,fz],[0,left_front]]
materials={
 'oak':[.72,.55,.34,1], 'pillar':[.50,.30,.13,1], 'wall':[.88,.86,.81,1], 'slab':[.69,.69,.65,1], 'trim':[.16,.19,.20,1],
 'glass':[.37,.64,.69,.28], 'floor':[.77,.73,.65,1], 'wood':[.39,.24,.14,1],
 'lawn':[.30,.43,.29,1], 'paving':[.61,.61,.56,1], 'road':[.23,.26,.27,1],
 'white':[.91,.91,.86,1], 'fabric':[.41,.48,.47,1], 'bed':[.84,.83,.76,1],
 'water':[.30,.56,.60,1], 'reserve':[.54,.69,.71,.10], 'line':[.91,.69,.30,1]}
objects=[]; rooms=[]
def box(name,x,y,z,w,ht,dep,mat='wall',floor=-1,kind='structure',rot=0):
 if min(w,ht,dep)<=0: return
 objects.append(dict(name=name,p=[x,y,z],s=[w,ht,dep],mat=mat,floor=floor,kind=kind,rot=rot))
def local(name,x,y,z,w,ht,dep,mat='wall',floor=0,kind='structure'):
 box(name,PX+x,y,PZ+z,w,ht,dep,mat,floor,kind)
def prism(name,poly,y,h,mat,floor=-1,kind='site'):
 objects.append(dict(name=name,poly=poly,y=y,h=h,mat=mat,floor=floor,kind=kind))
def seg(name,a,b,y,h,t,mat='wall',floor=-1,kind='structure'):
 dx,dz=b[0]-a[0],b[1]-a[1]
 box(name,(a[0]+b[0])/2,y+h/2,(a[1]+b[1])/2,math.hypot(dx,dz),h,t,mat,floor,kind,-math.atan2(dz,dx))
def room(name,x,z,w,dep,f):
 rooms.append(dict(name=name,x=PX+x+w/2,z=PZ+z+dep/2,floor=f,dimensions=f'{w:.3f} × {dep:.3f} m'))
 local(name+' flooring',x+w/2,.6+f*3.15+.012,z+dep/2,w,.024,dep,'floor',f,'floor')
# Site uses all four measured edge lengths and the rear slope implied by the setbacks.
prism('Villa 001 plot • 16.116 / 13.142 / 23.286 / 21.075 m',plot,-.20,.20,'lawn')
prism('North road',[[0,left_front],[fx,fz],[fx+1,fz+5],[-1,left_front+5]],-.16,.12,'road')
for i in range(3): seg('Plot boundary',plot[i],plot[i+1],0,3.048 if i in [0,1] else .6,.15,'paving')
A=plot[3]; B=plot[2]
def front_at(x): return left_front+(fz-left_front)*x/fx
for xa,xb in [(0,1),(6.7,fx)]: seg('Front compound wall',(xa,front_at(xa)),(xb,front_at(xb)),0,.6,.15,'paving')
for x in [1,6.7]: box('Entrance gate pier',x,.65,front_at(x),.28,1.3,.28,'trim')
seg('Entrance sliding gate',(1,front_at(1)),(6.7,front_at(6.7)),0,1.05,.045,'trim')
for k in range(34):
 x=1.05+k*.167; box('Gate vertical',x,.53,front_at(x)-.025,.025,1,.035,'paving')
prism('Driveway and portico approach',[[1,front_at(1)],[6.65,front_at(6.65)],[PX+3.425,PZ+D],[1,PZ+D]],.005,.035,'paving')
# ground plinth / storey slabs, with the stairwell kept open above ground
local('Ground plinth • +0.600 m',W/2,.30,D/2,W,.60,D,'slab',0,'slab')
for f in [1,2,3]:
 y=.6+f*3.15
 for x,z,w,dp in [(0,0,W,3.745),(0,3.745,3.425,2.35),(6.675,3.745,1.15,2.35),(0,6.095,W,D-6.095)]:
  local('Level slab with stair opening',x+w/2,y-.10,z+dp/2,w,.20,dp,'slab',f,'slab')
 if f<3:
  local('Front balcony slab • 5.546 × 0.915 m',2.773,y-.10,D+.4575,5.546,.20,.915,'slab',f,'slab')
# Wall with rectangular holes. Opening tuple: distance along wall, width, sill, height, label.
EXTERIOR_WALL_THICKNESS=.2032  # 8 inches, inside faces fixed
STAIR_BACK_WALL_THICKNESS=.1016  # 4 inches, ground west bay only
STAIR_BACK_Z=(3.810,5.882)  # P06 north face to P07 south face
EXTERIOR_WALL_NAMES={'Rear wall','Left side wall','Lift entrance wall','Right side wall','Entrance wall','Front glazed facade','West stair-back wall P06–P07','West exterior south of stair bay','West exterior north of stair bay'}
def wall(name,axis,fixed,start,end,y,height,openings,f,th=.15):
 # Owner revision: ordinary windows use 900 mm; kitchen windows use 1100 mm above FFL.
 # Stair openings, ventilators, doors and floor-level glazing retain their levels.
 openings=[(a,w,.9144 if label=='Entrance east window' else 1.1 if label in ['KW','Kitchen south window'] else .9 if ('window' in label.lower() and 'stair' not in label.lower()) or label in ['KW','R45 Entry casement'] else si,ht,label) for a,w,si,ht,label in openings]
 if name=='Right side wall' and f==0:
  for title,a,b in [('West exterior south of stair bay',start,STAIR_BACK_Z[0]),('West stair-back wall P06–P07',*STAIR_BACK_Z),('West exterior north of stair bay',STAIR_BACK_Z[1],end)]:
   bay_openings=[o for o in openings if o[0]>=a-1e-8 and o[0]+o[1]<=b+1e-8]
   wall(title,axis,fixed,a,b,y,height,bay_openings,f)
  return
 if name in EXTERIOR_WALL_NAMES:
  th=STAIR_BACK_WALL_THICKNESS if name=='West stair-back wall P06–P07' else EXTERIOR_WALL_THICKNESS
  # Original exterior masonry is 150 mm; preserve its room-side face.
  sign=-1 if name in ['Rear wall','Left side wall','Lift entrance wall'] else 1
  fixed+=sign*(th-.15)/2
  # Close exterior corners without moving inside corners or opening intervals.
  extra=EXTERIOR_WALL_THICKNESS-.15
  if axis=='x':
   if start==0:start-=extra
   if end==W:end+=extra
  elif end==D:end+=extra
 edges=sorted(set([start,end]+[max(start,min(end,v)) for o in openings for v in [o[0],o[0]+o[1]]]))
 for a,b in zip(edges,edges[1:]):
  mid=(a+b)/2; holes=sorted([(o[2],min(height,o[2]+o[3])) for o in openings if o[0]<=mid<=o[0]+o[1]])
  levels=[]; last=0
  for lo,hi in holes:
   if lo>last:levels.append((last,lo))
   last=max(last,hi)
  if last<height:levels.append((last,height))
  for lo,hi in levels:
   if axis=='x':local(name,mid,y+(lo+hi)/2,fixed,b-a,hi-lo,th,'wall',f)
   else:local(name,fixed,y+(lo+hi)/2,mid,th,hi-lo,b-a,'wall',f)
 for p,w,si,ht,label in openings:
  door=label in ['MD','D1','D2','Living garden door']; material='wood' if door else 'glass'
  cx,cz=(p+w/2,fixed) if axis=='x' else (fixed,p+w/2)
  local(label+' • '+f'{w:.3f} × {ht:.3f} m',cx,y+si+ht/2,cz,w if axis=='x' else .04,ht,.04 if axis=='x' else w,material,f,'opening')
  # frames and central mullion
  for off in ([-w/2+.02,w/2-.02,0] if label=='Master south window' else [-w/2,w/2]+([] if door else [0])):
   local(label+' frame',cx+off if axis=='x' else cx,y+si+ht/2,cz if axis=='x' else cz+off,.04 if axis=='x' else .09,ht,.09 if axis=='x' else .04,'trim',f,'opening')
  for off in [0,ht]:
   local(label+' frame',cx,y+si+off,cz,w if axis=='x' else .09,.045,.09 if axis=='x' else w,'trim',f,'opening')
def partition(name,axis,fixed,start,end,f,doors=[],th=.10):wall(name,axis,fixed,start,end,.6+f*3.15,2.95,doors,f,th)
# Drawing window centered in clear masonry between P08 and pooja south screen.
drawing_window_width=1.2192
drawing_window_height=1.524
drawing_window_sill=.6096
pooja_outer_rear=D-.230-1.2192-.100
drawing_window_near_pooja=(7.622+.225+pooja_outer_rear+drawing_window_width)/2
drawing_window_start=drawing_window_near_pooja-drawing_window_width
# Upper sit-outs: Lounge 1 reference plus 2 ft width; grow north, clear of P08.
lounge_window_width,lounge_window_height,lounge_window_sill=1.5,1.2,.9
sitout_window_width=lounge_window_width+.6096
sitout_window_height=lounge_window_height
sitout_window_sill=lounge_window_sill
sitout_window_start=drawing_window_start
# Opening setting-out uses finished aperture edges. Local X increases west.
main_door_width45=1.2192
main_door_height45=2.7432
main_door_end=3.360-.2286
main_door_start45=main_door_end-main_door_width45
entrance_window_width=.6096
entrance_window_gap=.2286
entrance_window_start=main_door_start45-entrance_window_gap-entrance_window_width
entrance_window_sill=.9144
entrance_window_head=2.286
guest_south_width=4.465-.1524-3.650
guest_south_start=3.525
master_south_width=4.465-.2286-3.050
master_west_width=3.360-.2286-1.645
kitchen_east_start=3.580-.2286-1.200
guest_bath_door_start=3.360-.2286-.762
guest_bath_door_shift=guest_bath_door_start-2.548
guest_west_width=.812
guest_west_start=guest_bath_door_start-.2286-guest_west_width
guest_cupboard_west_end=guest_west_start-.050
living_garden_door_start=6.112+.2286
living_garden_shift=living_garden_door_start-6.250
rear_entry_start=3.200-.2286-.900
dressing_cupboard_end=rear_entry_start-.050
bedroom1_entry_end=7.287-.1524
bedroom1_entry_start=bedroom1_entry_end-.8382
bedroom1_vestibule_cupboard_depth=bedroom1_entry_start-.040-6.047
lounge_east_start=5.877
lounge_east_width=7.397-.2286-lounge_east_start
bedroom1_north_start=3.810+.2286
bedroom1_west_start=10.907-.2286-.9144
dining_end_pin=.2286
utility_door_start = 2.175-.3048  # 1 ft east of original; model X increases west.
kitchen_south_window_start = utility_door_start-.2286-.9144
kitchen_south_window_width = .9144
# Rear, side walls and windows traced from Villa 002 plans; scheduled opening sizes.
for f in range(3):
 y=.6+f*3.15
 wall('Rear wall','x',.075,0,W,y,2.95,([(utility_door_start,.75,0,2.1,'D2'),(kitchen_south_window_start,kitchen_south_window_width,1.2,.9144,'Kitchen south window')] if f==0 else [])+([(guest_south_start,guest_south_width,.9,1.5,'Guest south window')] if f==0 else ([(3.05,master_south_width,.9,1.2,'Master south window')] if f in [1,2] else [(4.725,1.2,.9,1.2,'W2')])),f)
 left=[(kitchen_east_start,1.2,1.1,1,'KW'),(drawing_window_start,drawing_window_width,drawing_window_sill,drawing_window_height,'Drawing window')] if f==0 else [(.65,.6,1.5,.9,'V1'),(4.45,1.5,.9,1.2,'W1')]
 if f==0:
  wall('Left side wall','z',.075,.15,4.3348,y,2.95,[left[0]],f)
  wall('Lift entrance wall','z',.075,4.3348,5.8588,y,2.95,[(4.6468,.9,0,2.1,'D1')],f)
  # Replace the generic wood door with the lift landing door below.
  objects[:]=[o for o in objects if not (o['floor']==0 and o['kind']=='opening' and o['name'].startswith('D1') and abs(o['p'][0]-(PX+.15-EXTERIOR_WALL_THICKNESS/2))<1e-8 and 4.3348<o['p'][2]-PZ<5.8588)]
  wall('Left side wall','z',.075,7.397,D,y,2.95,[left[1],(9.8974,.8,2.45,.35,'Pooja east vent')],f)
  # Vent is an open louvred opening, not a glazed window.
  objects[:]=[o for o in objects if not (o['name'].startswith('Pooja east vent •') and o['mat']=='glass')]
  for vy in [3.10,3.18,3.26,3.34]:local('Pooja east vent louvre',.075,vy,10.2974,.12,.018,.76,'trim',0,'opening')
 elif f in [1,2]:
  wall('Left side wall','z',.075,.15,D,y,2.95,[(.65,.6,1.5,.9,'V1'),(4.6468,.9,0,2.1,'D1'),(lounge_east_start,lounge_east_width,lounge_window_sill,lounge_window_height,f'Lounge {f} east window'),(sitout_window_start,sitout_window_width,sitout_window_sill,sitout_window_height,'Sit-out east window')],f)
  objects[:]=[o for o in objects if not (o['floor']==f and o['kind']=='opening' and o['name'].startswith('D1') and abs(o['p'][0]-(PX+.15-EXTERIOR_WALL_THICKNESS/2))<1e-8)]
  for z in [4.8718,5.3218]:local(f'Lounge {f} lift landing door',.075,y+1.05,z,.04,2.1,.446,'trim',f,'opening')
  for z in [4.6218,5.5718]:local(f'Lounge {f} lift jamb',.075,y+1.05,z,.15,2.1,.05,'trim',f,'opening')
  local(f'Lounge {f} lift header',.075,y+2.125,5.0968,.15,.05,1.,'trim',f,'opening')
  local(f'Lounge {f} lift call panel',.163,y+1.15,5.65,.025,.20,.085,'trim',f,'opening')
 else:wall('Left side wall','z',.075,.15,D,y,2.95,left+[(sitout_window_start,sitout_window_width,sitout_window_sill,sitout_window_height,'Sit-out east window')],f)
 right=[(guest_bath_door_start,.762,0,2.1,'D1'),(guest_west_start,guest_west_width,.9,1.5,'Guest west window'),(living_garden_door_start,.94,0,2.1,'Living garden door'),(7.50+living_garden_shift,2.8774,1.0,1.5,'Living west window')]
 if f: right=([(1.645,master_west_width,.9,1.2,'Master west window')] if f in [1,2] else [(1.1,1.5,.9,1.2,'W1')])+[(4.25,1.2,.9,1.2,'W2')]+ ([(6.4,.6,1.5,.9,'V1')] if f==1 else []) +[(7.8,1.8,.9,1.2,'W3'),(9.8,1.0,.9,1.2,'W3 partial bay')]
 if f in [1,2]:
  right=[o for o in right if o[0]<7.5]+([(bedroom1_west_start,.9144,.9,1.524,'Bedroom 1 west window')] if f==1 else [(sitout_window_start,sitout_window_width,sitout_window_sill,sitout_window_height,'Home theatre west window')])
 if f==2:
  right=[o for o in right if not (o[0]==4.25 and o[4]=='W2')]+[(4.246,1.2,1.55,1.2,'R30 Lower west stair window')]
 wall('Right side wall','z',W-.075,.15,D,y,2.95,right,f)
 if f==0: wall('Entrance wall','x',D-.075,0,W,y,2.95,[(main_door_start45,main_door_width45,0,main_door_height45,'MD'),(entrance_window_start,entrance_window_width,entrance_window_sill,entrance_window_head-entrance_window_sill,'Entrance east window')],f)
 else:
  front_openings=[(.52,3.525-.52,0,2.75,'FW1'),(bedroom1_north_start,1.524 if f==1 else 1.2192,.9,1.524,'Bedroom 1 north window' if f==1 else 'Home theatre north window')] if f in [1,2] else [(.52,6.678,0,2.95,'FW2')]
  wall('Front glazed facade','x',D-.075,0,W,y,2.95,front_openings,f)

  # dark architectural surround and 900 mm glass guard to balcony
  fw=6.650 if f==1 else 6.678; x=.52
  local('Front elevation dark frame',x+fw/2,y+3.02,D+.11,fw+.35,.26,.32,'trim',f,'facade')
  for xx in [x-.13,x+fw+.13]: local('Front elevation dark frame',xx,y+1.48,D+.11,.26,2.96,.32,'trim',f,'facade')
  local('Balcony glass guard • 900 mm',2.773,y+.45,D+.915,5.546,.9,.035,'glass',f,'railing')
  local('Balcony handrail',2.773,y+.91,D+.915,5.546,.04,.045,'trim',f,'railing')
  for xx in [0,5.546]:local('Balcony side guard',xx,y+.45,D+.4575,.035,.9,.915,'glass',f,'railing')
partition('Living south stair partition','x',6.047,3.525,7.675,0)
# Revised ground floor: open kitchen / dining, rear-right guest bedroom.
# Bedroom-side wall face x=3.650 is flush with P05's bedroom-side edge.
# Door remains on the front wall beside the stairs, immediately beyond the pillar.
partition('Kitchen / guest bedroom separation','z',3.600,.15,3.645,0)
partition('Guest bedroom front wall','x',3.695,3.550,7.675,0,[(3.650,.9,0,2.1,'D1')])
for name,x,z,w,dp in [('Kitchen',.15,.15,3.400,3.495),('Dining',.15,3.746,3.275,3.666),('Drawing',.15,7.462,3.275,3.525),('Guest bedroom',3.650,.15,4.025,3.495),('Living room',3.525,6.097,4.150,4.890)]:room(name,x,z,w,dp,0)
# North-east pooja room: 4 ft clear internally; inset front lining clears the pillar.
pooja_size=1.2192
pooja_front=D-.230
pooja_rear=pooja_front-pooja_size
pooja_east=.15
pooja_west=pooja_east+pooja_size
# Open light-oak south screen: 30 mm slats with approximately 68 mm gaps.
for x in [pooja_east+.025,pooja_west+.075]:local('Pooja south screen end post',x,2.075,pooja_rear-.05,.05,2.95,.10,'oak',0,'partition')
for y in [.625,3.525]:local('Pooja south screen rail',(.15+pooja_west+.1)/2,y,pooja_rear-.05,pooja_west+.1-.15,.05,.10,'oak',0,'partition')
for i in range(12):local('Pooja south visibility slat',.24+i*(pooja_west-.30)/11,2.075,pooja_rear-.05,.03,2.85,.06,'oak',0,'partition')
# Recess the north jamb behind the new window's inner granite reveal.
pooja_door_front=pooja_front-.0816
pooja_door_span=pooja_door_front-pooja_rear
# Paired leaves remain on the existing west-side pooja doorway plane.
for z in [pooja_rear+.02,pooja_door_front-.02]:local('Pooja west double-door jamb',pooja_west+.05,2.075,z,.10,2.95,.04,'oak',0,'partition')
local('Pooja west double-door head',pooja_west+.05,3.525,(pooja_rear+pooja_door_front)/2,.10,.05,pooja_door_span,'oak',0,'partition')
pooja_leaf=(pooja_door_span-.08-.006)/2
for hinge,direction in [(pooja_rear+.04,1),(pooja_door_front-.04,-1)]:
 a=(PX+pooja_west+.05,PZ+hinge)
 b=(a[0]+pooja_leaf*math.sin(math.radians(70)),a[1]+direction*pooja_leaf*math.cos(math.radians(70)))
 seg('Pooja west hinged door leaf • open 70 degrees',a,b,.62,2.86,.035,'oak',0,'partition')
 for y in [.74,1.15,2.85,3.35]:seg('Pooja double-door inlay',a,b,y,.014,.041,'line',0,'partition')
 local('Pooja double-door handle',b[0]-PX,1.65,b[1]-PZ,.035,.22,.035,'trim',0,'partition')
partition('Pooja front lining','x',pooja_front+.04,pooja_east,pooja_west+.1,0,th=.08)
# The lining follows the window's finished aperture and four granite rebates.
from scripts.granite_opening_linings import bounds as opening_box_bounds, subtract as subtract_opening_box, mesh_boxes
pooja_lining=objects[-1]
lining_cutter=[[PX+entrance_window_start-.02,PX+entrance_window_start+entrance_window_width+.02],
               [.6+entrance_window_sill-.02,.6+entrance_window_head+.02],
               [PZ+D-.30,PZ+D+.15]]
mesh_boxes(pooja_lining,subtract_opening_box(opening_box_bounds(pooja_lining),lining_cutter))
room('Pooja room (4 × 4 ft)',pooja_east,pooja_rear,pooja_size,pooja_size,0)
# Compact floating pooja cabinet attached to east wall, directly below vent.
local('Pooja east cabinet',.325,1.125,10.2974,.35,.65,.90,'oak',0,'furniture')
local('Pooja cabinet stone top',.33,1.465,10.2974,.36,.03,.92,'white',0,'furniture')
for z in [10.0699,10.5249]:local('Pooja cabinet shutter',.505,1.125,z,.02,.61,.435,'oak',0,'furniture')
for z in [10.2524,10.3424]:local('Pooja cabinet brass-tone pull',.523,1.16,z,.018,.10,.014,'line',0,'furniture')
# Drawing / dining slatted screen: 1220 mm clear from P08 west face.
for x in [1.475,3.335]:local('Drawing dining screen end post',x,1.8,7.622,.05,2.4,.08,'oak',0,'partition')
for y in [.625,2.975]:local('Drawing dining screen rail',2.405,y,7.622,1.91,.05,.08,'oak',0,'partition')
for i in range(16):local('Drawing dining oak slat',1.56+i*(3.25-1.56)/15,1.8,7.622,.035,2.3,.06,'oak',0,'partition')
# Slim horizontal accents give the open divider a restrained framed rhythm.
for y in [1.30,2.30]:local('Drawing dining screen accent',2.405,y,7.622,1.81,.018,.035,'line',0,'partition')
# external utility - ground only
local('Utility slab',1.8,.56,-.6625,3.6,.08,1.325,'floor',0,'slab');room('Utility',0,-1.325,3.6,1.325,0)
# First and second floor partitions
for f in [1,2]:
 partition('Rear bedroom entrance','x',3.695,.15,7.675,f,[(rear_entry_start,.9,0,2.1,'D1')])
 partition('Rear bathroom front','x',1.925,.15,3.0,f,[(1.25,.75,0,2.1,'D2')])
 partition('Rear bathroom side','z',3.0,.15,1.975,f)
 room('Master bedroom' if f==1 else 'Bedroom 2',3.05,.15,4.625,3.495,f)
 room('Rear toilet',.15,.15,2.8,1.725,f);room('Walk-in wardrobe',.15,1.975,2.125,1.67,f)
 room('Lounge '+str(f),.15,3.745,3.275,3.775,f)
 # R40: Lounge 2 is open to the sit-out, matching Lounge 1.
 partition('Sit-out room separation','z',3.475,7.562,10.987,f,[] if f==1 else [(8.45,1.8,0,2.1,'SD1')])
 room('Sit-out',.15,7.662,3.325,3.225,f)
 if f==1:
  # R35: open vestibule into bedroom; bathroom north wall backs cupboards.
  partition('Bedroom 1 south wall','x',7.512,4.5044,7.675,f)
  partition('Bedroom 1 east entrance','z',3.475,5.997,7.287,f,[(bedroom1_entry_start,.8382,0,2.1,'D1')])
  objects[:]=[o for o in objects if not (o['floor']==1 and o['name'].startswith('D1 •') and abs(o['p'][0]-PX-3.475)<1e-7)]
  seg('Bedroom 1 entrance door | west jamb, open 80 degrees',(PX+3.475,PZ+bedroom1_entry_end),(PX+3.475+.8382*math.sin(math.radians(80)),PZ+bedroom1_entry_end-.8382*math.cos(math.radians(80))),3.75,2.1,.035,'wood',1,'opening')
  partition('Bedroom 1 toilet','z',4.825,6.047,7.462,f,[(7.462-.2286-.75,.75,0,2.1,'D2')])
  partition('Toilet rear wall','x',5.997,3.425,7.675,f)
  room('Bedroom 1 vestibule',3.525,6.095,1.25,1.467,f)
  room('Bedroom 1',3.525,7.562,4.15,3.425,f);room('Bedroom 1 toilet',4.875,6.047,2.8,1.415,f)
 else:
  partition('Home theatre rear','x',6.047,3.475,7.675,f)
  partition('Home theatre entrance','z',3.475,6.097,7.562,f,[(6.55,.9,0,2.1,'D1')])
  room('Home theatre',3.525,6.097,4.15,4.89,f)
# Q01 quotation geometry. Finished surfaces use GF FFL +0.600 m.
# Upper stair shapes are retained; upper storeys shift +120 mm in revision 19 below.
for f in [1,2]:
 y=.6+f*3.15
 for n in range(9):
  local('Stair lower flight',3.425+(n+.5)*.28,y+(n+1)*.175/2,4.245,.28,(n+1)*.175,1,'paving',f,'stairs')
 local('Stair half landing',6.25,y+1.575-.10,4.87,.85,.20,2.25,'paving',f,'stairs')
 for n in range(9):
  local('Stair return flight',5.805-(n+.5)*.28,y+1.575+(n+1)*.175-.09,5.495,.28,.18,1,'paving',f,'stairs')
 local('Stair centre handrail',4.80,y+2.2,4.92,2.7,.04,.04,'trim',f,'railing')
materials.update(qsteel=[.18,.26,.32,1],qanchor=[.55,.27,.72,.65],qwarn=[.95,.29,.07,.45])
q01_surfaces=[]
def qsurface(mark,rise,x,z,w,d):
 top=.6+rise*globals().get("q_riser",.1635)
 local('Q01 '+mark+' | rise '+str(rise)+' | conceptual finish',x+w/2,top-.023,z+d/2,w,.046,d,'oak',0,'q01')
 q01_surfaces.append(dict(mark=mark,rise=rise,finishedLevel=round(top-.6,4),x=[x,x+w],z=[z,z+d]))
for n in range(6): qsurface('Lower tread '+str(n+1),n+1,4.7806+n*.28,3.745,.28,1)
qsurface('L1 landing 914.4 x 1000 mm',7,6.4606,3.745,.9144,1)
qsurface('Connector tread',8,6.4606,4.745,.9144,.28)
qsurface('L2 landing 914.4 x 1000 mm',9,6.4606,5.025,.9144,1)
for n in range(10): qsurface('Upper tread '+str(n+1),10+n,6.4606-(n+1)*.28,5.025,.28,1)
qsurface('Arrival connection 235.6 mm | engineering required',20,3.425,5.025,.2356,1)
# Sloped steel envelopes use explicit quaternions shared by viewer and GLB export.
def qmember(name,a,b,w=.15,h=.25):
 dx,dy,dz=[b[i]-a[i] for i in range(3)];length=math.sqrt(dx*dx+dy*dy+dz*dz)
 local('Q01 '+name+' | conceptual steel pending survey / engineer', (a[0]+b[0])/2,.6+(a[1]+b[1])/2,(a[2]+b[2])/2,length,h,w,'qsteel',0,'q01')
 # Quaternion rotating the local X axis to the member direction.
 u=[dx/length,dy/length,dz/length];qw=math.sqrt((1+u[0])/2)
 objects[-1]['quat']=[0,-u[2]/(2*qw),u[1]/(2*qw),qw] if qw>1e-8 else [0,1,0,0]
qmember('N1 shallow floating nose allowance',(4.9206,.08,4.245),(5.6206,.43,4.245),.15,.07)
qmember('S1 RHS 250 x 150 x 8 pricing envelope',(5.6206,.43,4.245),(6.9178,.93,4.245))
qmember('S3 rising turn spine',(6.9178,.93,4.245),(6.9178,1.25,5.525))
qmember('S2 RHS 250 x 150 x 8 pricing envelope',(3.6606,3.05,5.525),(6.9178,1.25,5.525))
for name,x,z,top in [('C1',5.7606,4.245,.43),('C2',6.9178,5.525,1.25)]:
 bottom=-.1524
 local('Q01 '+name+' MS post SHS 150 x 150 x 8 | conceptual / base unverified',x,.6+(top+bottom)/2,z,.15,top-bottom,.15,'qsteel',0,'q01')
for name,x,z,level in [('A1 guest-side RC anchoring — not masonry',6.9178,3.745,1.0245),('A2 first-floor RC anchoring / arrival',3.425,5.525,3.15)]:
 local('Q01 '+name+' | conceptual zone, anchors not designed',x,.6+level,z,.3,.3,.3,'qanchor',0,'q01')
for z,level in [(3.745,1.1445),(5.025,1.4715)]:
 for x in [6.4981,7.3375]:local('Q01 landing frame RHS 150 x 75 x 6 | conceptual',x,.6+level-.121,z+.5,.075,.15,1,'qsteel',0,'q01')
 for zz in [z+.0375,z+.9625]:local('Q01 landing tie | conceptual',6.9178,.6+level-.121,zz,.7644,.15,.075,'qsteel',0,'q01')
# Complete the conceptual arrival onto the existing first-floor slab footprint.
qmember('A2 arrival transfer support',(3.425,3.05,5.525),(3.6606,3.05,5.525))
local('Q01 first-floor receiving surface | +3270 mm above GF / conceptual',2.925,3.86,5.525,1,.02,1,'oak',0,'q01')
# Pillar symbols traced from Villa 002 architectural floor plans.
# Cross-sections approximate drawn symbol proportions; not a structural schedule.
pillar_layout=[
 ('P01',.115,.225,.23,.45),('P02',4.690,.115,.45,.23),('P03',7.710,.225,.23,.45),
 ('P04',.115,3.805,.23,.45),('P05',3.425,3.695,.45,.23),('P06',7.710,3.585,.23,.45),
 ('P07',7.600,5.997,.45,.23),('P08',.115,7.622,.23,.45),('P09',3.475,7.512,.23,.45),
 ('P10',.520,11.022,.45,.23),('P11',3.585,11.022,.45,.23),('P12',7.600,11.022,.45,.23)]
for f in range(3):
 for ident,x,z,w,dp in pillar_layout:
  local(ident+' • traced pillar location',x,.6+f*3.15+1.575,z,w,3.15,dp,'pillar',f,'pillar')
  local(ident+' • cutaway pillar marker',x,.6+f*3.15+1.215,z,w,.01,dp,'pillar',f,'pillar-cap')
# Ground portico symbol outside the main footprint; no implied upper-floor column.
# Revision 25: P13 removed at owner request; structural removal is not certified.
# Terrace markers show projected positions, not invented column extensions.
for ident,x,z,w,dp in pillar_layout:
 local(ident+' • terrace projection marker',x,10.06,z,w,.02,dp,'pillar',3,'pillar-marker')
# Terrace parapet, open stairwell guard. No invented rooftop room.
for a,b in [((0,0),(W,0)),((0,0),(0,D)),((W,0),(W,D)),((0,D),(W,D))]:
 # Keep the existing parapet inside face; extend thickness only outward.
 dx,dz=b[0]-a[0],b[1]-a[1]
 ox=(-.0016 if a[0]==0 else .0016) if dx==0 else 0
 oz=(-.0016 if a[1]==0 else .0016) if dz==0 else 0
 seg('Terrace parapet • 600 mm high / 8 inch thick', (PX+a[0]+ox,PZ+a[1]+oz),(PX+b[0]+ox,PZ+b[1]+oz),10.05,.6,EXTERIOR_WALL_THICKNESS,'wall',3)
for a,b in [((3.425,3.745),(6.675,3.745)),((6.675,3.745),(6.675,6.095)),((3.425,6.095),(6.675,6.095))]:
 seg('Terrace stairwell guard',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),10.05,.9,.04,'trim',3,'railing')
# Approved external east lift: overall envelope is capped at 5 x 5 ft.
# Shaft shown through occupied storeys; upper landing openings remain unassigned.
lift_south,lift_north=4.3348,5.8588
for f in range(3):
 y=.6+f*3.15
 for z in [lift_south+.04,lift_north-.04]:
  local('Lift shaft glazed side • 5 ft envelope',-.762,y+1.575,z,1.524,3.15,.08,'glass',f,'lift')
 local('Lift shaft east glazing',-1.484,y+1.575,5.0968,.08,3.15,1.364,'glass',f,'lift')
 for x in [-1.484,-.04]:
  for z in [lift_south+.04,lift_north-.04]:
   local('Lift shaft corner post',x,y+1.575,z,.08,3.15,.08,'trim',f,'lift')
 for z in [lift_south+.04,lift_north-.04]:
  local('Lift shaft level beam',-.762,y+3.10,z,1.524,.1,.08,'trim',f,'lift')
local('Lift base • 1524 x 1524 mm',-.762,.30,5.0968,1.524,.6,1.524,'slab',0,'slab')
local('Lift cabin floor • indicative',-.762,.62,5.0968,1.30,.04,1.30,'floor',0,'lift')
local('Lift shaft roof • indicative height',-.762,10.10,5.0968,1.524,.10,1.524,'trim',2,'lift')
# Landing door shown closed; independent of the hinged garden glass doors.
for z in [4.8718,5.3218]:local('Lift landing door • 900 mm opening',.075,1.65,z,.04,2.1,.446,'trim',0,'opening')
for z in [4.6218,5.5718]:local('Lift landing jamb',.075,1.65,z,.15,2.1,.05,'trim',0,'opening')
local('Lift landing header',.075,2.725,5.0968,.15,.05,1.0,'trim',0,'opening')
local('Lift call panel',.163,1.75,5.65,.025,.20,.085,'trim',0,'opening')
# Full-height east glazing between lift and P08; two outward-hinged leaves.
glass_start,glass_end=5.8588,7.397
door_south,door_north=5.9279-dining_end_pin,7.3279-dining_end_pin
for z in [(glass_start+door_south)/2,(door_north+glass_end)/2]:
 local('Dining glass door jamb',.075,2.075,z,.10,2.95,.0691,'trim',0,'opening')
local('Dining fixed glass transom',.075,3.1375,6.6279,.025,.825,1.4,'glass',0,'opening')
for y in [2.725,3.525]:local('Dining glazing header',.075,y,6.6279,.10,.05,1.5382,'trim',0,'opening')
for hinge,direction in [(door_south,1),(door_north,-1)]:
 # Open 80 degrees toward exterior (-X); remaining 10 degrees clear jambs.
 end=(.075-.695*math.sin(math.radians(80)),hinge+direction*.695*math.cos(math.radians(80)))
 a=(PX+.075,PZ+hinge); b=(PX+end[0],PZ+end[1])
 seg('Dining hinged glass door • outward 80 degrees',a,b,.62,2.05,.025,'glass',0,'opening')
 for y in [.62,2.65]:seg('Hinged glass leaf rail',a,b,y,.025,.035,'trim',0,'opening')
 for x,z in [(.075,hinge),end]:local('Hinged glass leaf stile',x,1.65,z,.035,2.075,.035,'trim',0,'opening')
 local('Glass door handle',end[0],1.65,end[1],.045,.25,.045,'trim',0,'opening')
local('Dining exterior landing',-.70,.30,6.6279,1.40,.60,1.5382,'paving',0,'slab')
# Three 150 mm drops from the 600 mm landing down to the site.
for i in range(3):local('Dining garden step',-1.55-.30*i,(.45-.15*i)/2,6.6279,.30,.45-.15*i,1.5382,'paving',0,'stairs')
# Entrance steps rise 600 mm; positioned from main door into retained forecourt.
for k in range(4):local('Entrance step',2.75,(k+1)*.15/2,D+(4-k)*.30,1.5,(k+1)*.15,.30,'paving',0,'stairs')
# Simple furniture establishes scale without prescribing an interior design.
def bed(x,z,f):
 y=.6+f*3.15
 local('Bed base',x,y+.20,z,1.8,.4,2.0,'wood',f,'furniture');local('Mattress',x,y+.49,z,1.76,.18,1.96,'bed',f,'furniture')
 local('Headboard',x,y+.65,z-1,1.9,1.3,.09,'wood',f,'furniture')
 for dx in [-.45,.45]:local('Pillow',x+dx,y+.63,z-.63,.67,.13,.40,'white',f,'furniture')
def sofa(x,z,w,f):
 y=.6+f*3.15
 local('Sofa',x,y+.30,z,w,.6,.8,'fabric',f,'furniture');local('Sofa back',x,y+.70,z-.32,w,.5,.17,'fabric',f,'furniture')
 local('Coffee table',x,y+.37,z+1,w*.6,.07,.6,'wood',f,'furniture')
bed(5.6,1.85,2)
# R37 approved layout: head south; 2 ft west storage and 1.5 ft clear aisle.
b36_front=7.675-.6096
b36_west=b36_front-.4572
b36_x=b36_west-.9
b36_z=7.562+.09+1.
local('Bedroom 1 bed base',b36_x,3.95,b36_z,1.8,.4,2.,'wood',1,'furniture')
local('Bedroom 1 mattress',b36_x,4.24,b36_z,1.76,.18,1.96,'bed',1,'furniture')
local('Bedroom 1 south headboard',b36_x,4.4,7.607,1.8,1.3,.09,'wood',1,'furniture')
for dx in [-.45,.45]:local('Bedroom 1 pillow',b36_x+dx,4.38,b36_z-.63,.67,.13,.40,'white',1,'furniture')
b36_c0,b36_c1=7.562,9.8226
local('Bedroom 1 west cupboard',(7.675+b36_front)/2,4.95,(b36_c0+b36_c1)/2,.6096,2.4,b36_c1-b36_c0,'wood',1,'furniture')
for i in range(4):
 z=b36_c0+(i+.5)*(b36_c1-b36_c0)/4
 local('Bedroom 1 cupboard sliding front',b36_front+.008,4.95,z,.016,2.34,(b36_c1-b36_c0)/4-.008,'white',1,'furniture')
 # Recessed finger pulls stay within the specified 457.2 mm aisle.
 local('Bedroom 1 cupboard recessed pull',b36_front+.003,4.9,z+.18,.004,.18,.018,'trim',1,'furniture')
# Both chairs face north; northwest desk against north wall just east of P12.
for name,x,z,width,depth,chairz in [('north',4.4596,10.737,1.2192,.5,10.137),('west',6.855,10.762,1.,.45,10.337)]:
 prefix='Bedroom 1 '+name+' study '
 local(prefix+'desktop',x,4.48,z,width,.04,depth,'oak',1,'furniture')
 for dx in [-width/2+.04,width/2-.04]:
  for dz in [-depth/2+.04,depth/2-.04]:local(prefix+'leg',x+dx,4.105,z+dz,.035,.71,.035,'trim',1,'furniture')
 local(prefix+'chair seat',x,4.18,chairz,.44,.07,.44,'fabric',1,'furniture')
 local(prefix+'chair back',x,4.39,chairz-.205,.44,.45,.04,'fabric',1,'furniture')
 for dx in [-.17,.17]:
  for dz in [-.17,.17]:local(prefix+'chair leg',x+dx,3.96,chairz+dz,.03,.42,.03,'wood',1,'furniture')
 local(prefix+'notebook',x+.12,4.507,z,.22,.014,.28,'white',1,'furniture')
# R38: shallow south-vestibule cupboards, below the full entrance opening.
local('Bedroom 1 entry south cupboard',4.15,4.95,6.047+bedroom1_vestibule_cupboard_depth/2,1.25,2.4,bedroom1_vestibule_cupboard_depth,'wood',1,'furniture')
for i in range(2):
 x=3.525+(i+.5)*.625
 local('Bedroom 1 entry cupboard sliding front',x,4.95,6.047+bedroom1_vestibule_cupboard_depth-.008,.617,2.34,.016,'white',1,'furniture')
 local('Bedroom 1 entry cupboard recessed pull',x+.21,4.9,6.047+bedroom1_vestibule_cupboard_depth-.003,.018,.18,.004,'trim',1,'furniture')
# Master bedroom revision 24. Original levels here; upper stack shifts +120 mm below.
master_ff=.6+3.15
master_bed_x=4.465+.9
master_cupboard_start=4.465+1.8+.4572
local('Master bed base',master_bed_x,master_ff+.20,1.32,1.8,.4,2.,'wood',1,'furniture')
local('Master mattress',master_bed_x,master_ff+.49,1.32,1.76,.18,1.96,'bed',1,'furniture')
local('Master south-wall headboard',5.59,master_ff+.65,.235,1.35,1.3,.17,'wood',1,'furniture')
local('Master headboard recess around P02',4.69,master_ff+.65,.275,.45,1.3,.09,'wood',1,'furniture')
for x in [master_bed_x-.45,master_bed_x+.45]:
 local('Master pillow',x,master_ff+.63,.69,.67,.13,.40,'white',1,'furniture')
local('Master cupboard south run',(master_cupboard_start+7.595)/2,master_ff+1.2,.45,7.595-master_cupboard_start,2.4,.6,'wood',1,'furniture')
local('Master cupboard corner around P03',7.635,master_ff+1.2,.60,.08,2.4,.3,'wood',1,'furniture')
local('Master cupboard west return',7.375,master_ff+1.2,1.1775,.6,2.4,.855,'wood',1,'furniture')
local('Master cupboard south sliding face',(master_cupboard_start+7.075)/2,master_ff+1.2,.742,7.075-master_cupboard_start-.016,2.34,.016,'white',1,'furniture')
for z in [.96375,1.39125]:
 local('Master cupboard west sliding face',7.083,master_ff+1.2,z,.016,2.34,.4115,'white',1,'furniture')
 local('Master cupboard west handle',7.058,master_ff+1.25,z+.12,.025,.18,.025,'trim',1,'furniture')
# R39: approved dressing alcove, 609.6 mm clear between opposing fronts.
for name,xa,xb,za,zb,count in [('north',.230,dressing_cupboard_end,3.0354,3.645,4),('east beside bathroom',.230,1.200,1.975,2.4258,2)]:
 prefix='Master dressing '+name+' cupboard '
 local(prefix+'body',(xa+xb)/2,master_ff+1.2,(za+zb)/2,xb-xa,2.4,zb-za,'wood',1,'furniture')
 front=za if name=='north' else zb
 sign=1 if name=='north' else -1
 for i in range(count):
  x=xa+(i+.5)*(xb-xa)/count
  local(prefix+'sliding front',x,master_ff+1.2,front+sign*.009,(xb-xa)/count-.008,2.34,.018,'white',1,'furniture')
  local(prefix+'recessed pull',x+.075,master_ff+1.15,front+sign*.003,.018,.16,.004,'trim',1,'furniture')
local('Master dressing makeup desktop',2.5,master_ff+.73,2.200,.9,.04,.450,'oak',1,'furniture')
for x in [2.075,2.925]:local('Master dressing makeup desk side',x,master_ff+.355,2.2,.05,.710,.450,'wood',1,'furniture')
local('Master dressing makeup drawer',2.5,master_ff+.645,2.2,.8,.13,.410,'white',1,'furniture')
local('Master dressing makeup drawer recessed pull',2.5,master_ff+.65,2.403,.16,.015,.004,'trim',1,'furniture')
local('Master dressing mirror frame',2.5,master_ff+1.375,1.995,.69,.89,.04,'wood',1,'furniture')
local('Master dressing makeup mirror',2.5,master_ff+1.375,2.018,.65,.85,.006,'glass',1,'furniture')
local('Master dressing tucked stool seat',2.5,master_ff+.43,2.21,.36,.06,.36,'fabric',1,'furniture')
for x in [2.36,2.64]:
 for z in [2.07,2.35]:local('Master dressing stool leg',x,master_ff+.20,z,.035,.4,.035,'wood',1,'furniture')
# Master-bedroom north TV and adjoining storage: Vastu exceptions explicitly approved.
MASTER_TV_APPROVED=True
if MASTER_TV_APPROVED:
 local('Master TV wall mount',master_bed_x,master_ff+1.4,3.625,.3,.25,.04,'trim',1,'furniture')
 local('Master TV frame',master_bed_x,master_ff+1.4,3.59,1.2,.7,.06,'trim',1,'furniture')
 local('Master TV screen facing bed',master_bed_x,master_ff+1.4,3.557,1.15,.65,.006,'road',1,'furniture')
 local('Master TV console',master_bed_x,master_ff+.42,3.495,1.6,.4,.3,'wood',1,'furniture')
 local('Master TV console top',master_bed_x,master_ff+.635,3.495,1.6,.03,.3,'paving',1,'furniture')
 for x in [master_bed_x-.4,master_bed_x+.4]:
  local('Master TV console drawer',x,master_ff+.42,3.337,.77,.34,.016,'white',1,'furniture')
  local('Master TV console pull',x,master_ff+.475,3.322,.18,.02,.014,'trim',1,'furniture')
 local('Master north cupboard body',6.88,master_ff+1.2,3.495,1.43,2.4,.3,'wood',1,'furniture')
 for x in [6.403333,6.88,7.356667]:
  local('Master north cupboard sliding face',x,master_ff+1.2,3.353,.46,2.34,.016,'white',1,'furniture')
# Guest bed east edge aligns to P02 centre x=4.690, extending west.
# Headboard is recessed around the retained pillar projection, with its main back on the south wall.
local('Guest bed base',5.59,.80,1.32,1.8,.4,2.0,'wood',0,'furniture')
local('Guest mattress',5.59,1.09,1.32,1.76,.18,1.96,'bed',0,'furniture')
local('Guest headboard against south wall',5.7025,1.25,.235,1.575,1.3,.17,'wood',0,'furniture')
local('Guest headboard recess around P02',4.8025,1.25,.275,.225,1.3,.09,'wood',0,'furniture')
for x in [5.14,6.04]:local('Guest pillow',x,1.23,.69,.67,.13,.40,'white',0,'furniture')
# Southwest L-shaped cupboard: 1 ft reserved between bed and south run.
# Three non-overlapping bodies wrap around the retained P03 projection.
local('Guest cupboard south run',7.1949,1.8,.45,.8002,2.4,.60,'wood',0,'furniture')
local('Guest cupboard corner infill beyond P03',7.635,1.8,.60,.08,2.4,.30,'wood',0,'furniture')
local('Guest cupboard west return',7.375,1.8,(.75+guest_cupboard_west_end)/2,.60,2.4,guest_cupboard_west_end-.75,'wood',0,'furniture')
# Sliding faces stay inside cupboard footprint to preserve the reserved space.
local('Guest cupboard south sliding face',6.9349,1.8,.742,.2802,2.34,.016,'white',0,'furniture')
guest_cupboard_leaf=(guest_cupboard_west_end-.75-.016)/2
for z in [.754+guest_cupboard_leaf/2,.762+guest_cupboard_leaf*1.5]:
 local('Guest cupboard west sliding face',7.083,1.8,z,.016,2.34,guest_cupboard_leaf,'white',0,'furniture')
# North-wall TV faces south toward the bed; Vastu exception explicitly approved.
local('Guest TV wall mount',5.59,2.00,3.625,.30,.25,.04,'trim',0,'furniture')
local('Guest TV frame',5.59,2.00,3.59,1.20,.70,.06,'trim',0,'furniture')
local('Guest TV screen facing bed',5.59,2.00,3.557,1.15,.65,.006,'road',0,'furniture')
local('Guest TV console',5.59,1.02,3.495,1.60,.40,.30,'wood',0,'furniture')
local('Guest TV console top',5.59,1.235,3.495,1.60,.03,.30,'paving',0,'furniture')
for x in [5.19,5.99]:
 local('Guest TV console drawer',x,1.02,3.337,.77,.34,.016,'white',0,'furniture')
 local('Guest TV console drawer pull',x,1.075,3.322,.18,.02,.014,'trim',0,'furniture')

# North-west cupboards fill the north wall from TV console to retained P06.
local('Guest north cupboard body',6.9925,1.8,3.495,1.205,2.4,.30,'wood',0,'furniture')
for x in [6.69125,7.29375]:
 local('Guest north cupboard sliding door',x,1.8,3.353,.5945,2.34,.016,'white',0,'furniture')

sofa(1.4,5.35,2.15,2)
# Revision 21: facing single armchairs, east back flush with the wall.
# Keep both chairs wholly north of the stair void's z=6.095 slab edge.
lounge_chair_z=6.545
lounge_east_x=.55
lounge_west_x=2.9588
lounge_table_x=(lounge_east_x+lounge_west_x)/2
for side,x,facing in [('east',lounge_east_x,1),('west',lounge_west_x,-1)]:
 prefix='Lounge 1 '+side+' single armchair '
 local(prefix+'base',x,3.75+.225,lounge_chair_z,.8,.25,.9,'wood',1,'furniture')
 local(prefix+'seat cushion',x+facing*.045,3.75+.40,lounge_chair_z,.63,.15,.68,'fabric',1,'furniture')
 local(prefix+'back',x-facing*.33,3.75+.55,lounge_chair_z,.14,.60,.9,'fabric',1,'furniture')
 for z in [lounge_chair_z-.395,lounge_chair_z+.395]:
  local(prefix+'arm',x,3.75+.51,z,.8,.20,.11,'fabric',1,'furniture')
 for dx in [-.30,.30]:
  for dz in [-.34,.34]:
   local(prefix+'leg',x+dx,3.75+.05,lounge_chair_z+dz,.06,.10,.06,'wood',1,'furniture')
local('Lounge 1 central coffee table top',lounge_table_x,3.75+.40,lounge_chair_z,.8,.04,.6,'wood',1,'furniture')
for dx in [-.32,.32]:
 for dz in [-.22,.22]:
  local('Lounge 1 central coffee table leg',lounge_table_x+dx,3.75+.19,lounge_chair_z+dz,.045,.38,.045,'wood',1,'furniture')
# Living: north TV, south/west L sofa, clear passage along south wall.
local('Living sofa south base',5.600,.81,6.572,2.35,.30,.90,'wood',0,'furniture')
local('Living sofa south back',5.600,1.19,6.197,2.35,.64,.15,'fabric',0,'furniture')
for x in [4.81,5.58,6.35]:local('Living sofa south cushion',x,1.025,6.62,.74,.19,.70,'fabric',0,'furniture')
local('Living sofa west return base',6.325,.81,7.672,.90,.30,1.30,'wood',0,'furniture')
local('Living sofa west return back',6.700,1.19,7.672,.15,.64,1.30,'fabric',0,'furniture')
for z in [7.347,7.997]:local('Living sofa west cushion',6.25,1.025,z,.70,.19,.62,'fabric',0,'furniture')
local('Living sofa east arm',4.50,1.09,6.61,.15,.44,.82,'fabric',0,'furniture')
local('Living sofa return end arm',6.325,1.09,8.247,.90,.44,.15,'fabric',0,'furniture')
# User correction: return against west wall; south route clears full garden doorway.
for o in objects:
 if o['name'].startswith('Living sofa'):
  o['p'][0]+=.9
  o['p'][2]+=1.125+living_garden_shift
local('Living coffee table',5.75,.99,8.775,1.0,.10,.65,'oak',0,'furniture')
for x in [5.37,6.13]:local('Living coffee table leg',x,.78,8.775,.06,.32,.50,'trim',0,'furniture')
local('Living north TV console',5.6,.97,10.767,2.4,.50,.40,'oak',0,'furniture')
local('Living north TV console top',5.6,1.235,10.767,2.44,.03,.42,'wood',0,'furniture')
for x in [4.8,5.6,6.4]:local('Living TV cabinet door',x,.97,10.556,.77,.44,.02,'white',0,'furniture')
local('Living TV frame facing south',5.6,2.03,10.917,1.45,.84,.06,'trim',0,'furniture')
local('Living TV screen facing south',5.6,2.03,10.884,1.39,.78,.006,'road',0,'furniture')
# Garden door shown open outward: 940 mm rough opening, 900 mm between jambs.
objects[:]=[o for o in objects if not o['name'].startswith('Living garden door •')]
local('Living garden door outward-open leaf',8.185,1.65,6.27,.90,2.06,.04,'wood',0,'opening')
local('Living garden door handle',8.535,1.60,6.305,.10,.03,.04,'trim',0,'opening')
local('Living garden landing',8.325,.30,6.74+living_garden_shift,1.0,.60,1.20,'paving',0,'slab')
for i in range(3):
 height=.45-i*.15
 local('Living garden access step '+str(i+1),8.975+i*.30,height/2,6.74+living_garden_shift,.30,height,1.20,'paving',0,'slab')
# Drawing seating and coffee table removed by user request.
for f in [0,1,2]:
 y=.6+f*3.15
 toilets=[(6.8,6.65)] if f==1 else []
 toilets +=[(1.05,.85)] if f else []
 for x,z in toilets:
  local('WC',x,y+.22,z,.4,.44,.65,'white',f,'furniture');local('Vanity',x+.65,y+.8,z,.55,.15,.5,'white',f,'furniture')
# Kitchen revision 08: east cooking run, west storage, northeast breakfast return.
rear_counter_start, rear_counter_end = .75, utility_door_start-.05
rear_counter_width = rear_counter_end-rear_counter_start
rear_counter_center = (rear_counter_start+rear_counter_end)/2
local('Kitchen rear counter',rear_counter_center,1.025,.45,rear_counter_width,.85,.60,'white',0,'furniture')
local('Kitchen rear worktop',rear_counter_center,1.475,.45,rear_counter_width,.05,.60,'paving',0,'furniture')
local('Kitchen east base cupboards',.45,1.025,1.865,.60,.85,3.43,'white',0,'furniture')
local('Kitchen continuous east worktop',.45,1.475,1.865,.60,.05,3.43,'paving',0,'furniture')
for z in [.45,1.05,1.65,2.25,2.85,3.30]:
 local('Kitchen base cupboard front',.758,1.025,z,.016,.78,.43 if z==3.30 else .56,'wood',0,'furniture')
local('Refrigerator',3.125,1.55,3.105,.85,1.9,.85,'trim',0,'furniture')
local('Refrigerator east-facing door',2.694,1.55,3.105,.012,1.84,.81,'paving',0,'furniture')
local('Refrigerator door handle',2.668,1.58,3.40,.04,.48,.025,'trim',0,'furniture')
local('Refrigerator freezer division',2.684,1.99,3.105,.012,.012,.81,'trim',0,'furniture')
for n in range(4):
 z=.15+(n+.5)*.62
 local('Kitchen west full-height cupboard '+str(n+1),3.25,1.8,z,.6,2.4,.616,'white',0,'furniture')
 for level,h in [(1.52,1.76),(2.71,.54)]:
  local('Kitchen west cupboard door',2.942,level,z,.016,h,.596,'wood',0,'furniture')
 local('Kitchen west cupboard handle',2.916,1.65,z+.23,.036,.36,.025,'trim',0,'furniture')
# Four-burner hob at the former east window, with an indicative wall hood.
local('Kitchen stove glass hob',.45,1.515,1.25,.50,.03,.75,'trim',0,'furniture')
for x in [.33,.57]:
 for z in [1.04,1.46]:
  local('Kitchen stove burner',x,1.54,z,.14,.02,.14,'paving',0,'furniture')
  local('Kitchen stove burner centre',x,1.553,z,.065,.008,.065,'trim',0,'furniture')
for z in [1.02,1.17,1.32,1.47]:local('Kitchen stove control',.66,1.539,z,.025,.016,.025,'white',0,'furniture')
local('Kitchen chimney hood',.435,2.35,1.25,.57,.12,.90,'trim',0,'furniture')
local('Kitchen chimney flue',.31,2.98,1.25,.28,1.14,.32,'paving',0,'furniture')
# Open underside preserves visual openness at the northeast corner (user approved).
local('Kitchen breakfast counter attached to P04',1.055,1.475,3.905,1.65,.05,.65,'paving',0,'furniture')
for z in [3.68,4.13]:local('Kitchen breakfast counter slender leg',1.79,1.025,z,.045,.85,.045,'trim',0,'furniture')
local('Dining table • rotated 90 degrees',2.4,1.36,5.7,1.0,.10,1.85,'wood',0,'furniture')
for xx in [1.62,3.18]:
 for zz in [5.05,5.70,6.35]:local('Dining chair',xx,.85,zz,.45,.5,.44,'fabric',0,'furniture')
for xx in [4.15,5.0,5.85,6.7]:
 local('Theatre seat',xx,7.25,9.4,.7,.7,.85,'fabric',2,'furniture');local('Theatre seat back',xx,7.6,9.73,.7,.9,.13,'fabric',2,'furniture')
local('Theatre screen',5.6,8.6,6.15,2.65,1.5,.06,'trim',2,'furniture')
# Revision 20: first-floor south-wall media unit, clear of P04 and master door.
local('Lounge 1 TV console',(.365+dressing_cupboard_end)/2,4.17,3.945,dressing_cupboard_end-.365,.6,.4,'wood',1,'furniture')
local('Lounge 1 TV frame',1.265,5.25,3.805,1.4,.8,.06,'trim',1,'furniture')
local('Lounge 1 TV screen',1.265,5.25,3.839,1.34,.74,.006,'road',1,'furniture')
# Approved Lounge 1 swing, placed below the P08-P09 beam line.
# Dimensions refer to platform footprint and top; 2 ft is from P08 west face.
swing_x0=.230+.6096
swing_x1=swing_x0+1.8288
swing_x=(swing_x0+swing_x1)/2
beam_z=lambda x:7.622+(x-.115)*(7.512-7.622)/(3.475-.115)
swing_z=beam_z(swing_x)
swing_top=3.75+.9144
local('Lounge 1 swing platform | 6 x 3 ft | top 3 ft above FFL',swing_x,swing_top-.06,swing_z,1.8288,.12,.9144,'oak',1,'furniture')
# Open slatted back faces north; the swing seat looks south toward the TV.
for x in [swing_x0+.045,swing_x1-.045]:
 local('Lounge 1 swing arm',x,swing_top+.30,swing_z,.09,.07,.9144,'wood',1,'furniture')
 for z in [swing_z-.38,swing_z+.38]:
  local('Lounge 1 swing arm post',x,swing_top+.15,z,.045,.30,.045,'wood',1,'furniture')
for i in range(12):
 x=swing_x0+.09+i*(1.8288-.18)/11
 local('Lounge 1 swing back slat',x,swing_top+.28,swing_z+.4172,.055,.56,.045,'oak',1,'furniture')
local('Lounge 1 swing back rail',swing_x,swing_top+.56,swing_z+.4172,1.8288,.065,.07,'wood',1,'furniture')
# Indicative beam envelope only: dimensions and anchors require engineering.
seg('Lounge 1 P08-P09 beam | indicative support envelope',(PX+.115,PZ+7.622),(PX+3.475,PZ+7.512),6.45,.30,.23,'slab',1,'structure')
def swing_rod(name,a,b,width):
 dx,dy,dz=[b[i]-a[i] for i in range(3)]
 length=math.sqrt(dx*dx+dy*dy+dz*dz)
 local(name,(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2,width,length,width,'trim',1,'furniture')
 # Quaternion maps local vertical axis to the suspension direction.
 q=[dz/length,0,-dx/length,1+dy/length]
 n=math.sqrt(sum(v*v for v in q))
 objects[-1]['quat']=[v/n for v in q]
for x in [swing_x0+.07,swing_x1-.07]:
 local('Lounge 1 swing anchor | conceptual',x,6.435,beam_z(x),.12,.03,.12,'trim',1,'furniture')
 for z in [swing_z-.37,swing_z+.37]:
  swing_rod('Lounge 1 swing suspension | conceptual',(x,swing_top,z),(x,6.42,beam_z(x)),.018)
# R40: copy the approved master suite and lounge furnishing geometry to floor 2.
# Theater furniture/interior partitions, stairs, columns and slabs remain unchanged.
objects[:]=[o for o in objects if not (o['floor']==2 and o['name'] in
 ['Bed base','Mattress','Headboard','Pillow','Sofa','Sofa back','Coffee table'])]
copy40=[]
for source in list(objects):
 if source['floor']==1 and source['name'].startswith(('Master ', 'Lounge 1 ')) and source['kind'] in ['furniture','structure']:
  target=copy.deepcopy(source)
  target['floor']=2
  target['p'][1]+=3.15
  target['name']=target['name'].replace('Master ', 'Bedroom 2 ').replace('Lounge 1 ', 'Lounge 2 ')
  objects.append(target)
  copy40.append({'source':source['name'],'target':target['name']})
# Revision 19: confirmed GF-to-FF rise 3270 mm. Translate the upper stack
# by 120 mm so subsequent 3150 mm storeys and their existing stair flights stay coherent.
for o in objects:
 if o['floor']>=1:
  if 'p' in o:o['p'][1]+=.12
  else:o['y']+=.12
  # Room finishes share the specified FFL rather than sitting 24 mm above it.
  if o['kind']=='floor' and o['name'].endswith(' flooring'):o['p'][1]-=.024
 elif o['floor']==0 and 'p' in o:
  top=o['p'][1]+o['s'][1]/2
  # Close the storey-height increase above retained doors/windows; retain sill heights.
  full_wall=o['kind']=='structure' and o['mat']=='wall' and abs(top-3.55)<1e-7
  full_column=o['kind']=='pillar' and abs(top-3.75)<1e-7
  full_lift=o['kind']=='lift' and abs(top-3.75)<1e-7
  if full_wall or full_column or full_lift:
   o['p'][1]+=.06;o['s'][1]+=.12
# Revision 25 exterior decks; coordinates below use the site datum.
materials.update(deck25=[.64,.48,.32,1],terracotta25=[.65,.25,.13,1],soil25=[.24,.18,.12,1],leaf25=[.33,.48,.24,1])
FT=.3048; deck_top=.624
house_e=PX-.0532; house_w=PX+W+.0532; house_s=PZ-.0532; house_n=PZ+D+.0532
south_edge=house_s-5*FT; west_end=PZ+7.34
# Offset the existing sloping western plot wall inward by its half-thickness.
west_slope=(fx-rx)/(fz-rz)
west_wall_x=rx-.075
west_wall_start=s*west_wall_x+.08
def west_limit(z):return west_wall_x-.075
def deck_poly(name,poly):prism('R25 '+name,poly,0,deck_top,'deck25',0,'exterior-deck')
def edge25(name,a,b,height,thick=.10,mat='wall',base=deck_top):seg('R25 '+name,a,b,base,height,thick,mat,0,'exterior-edge')
# Keep the existing utility surface; fill only the remaining southern apron.
for xa,xb,za,zb in [(house_e,PX, south_edge,house_s),(PX,PX+3.6,south_edge,PZ-1.325),(PX+3.6,house_w,south_edge,house_s)]:
 deck_poly('South deck 5 ft',[[xa,za],[xb,za],[xb,zb],[xa,zb]])
deck_poly('West deck available plot width',[[house_w,south_edge],[west_limit(south_edge),south_edge],[west_limit(west_end),west_end],[house_w,west_end]])
objects[:]=[o for o in objects if not o['name'].startswith(('Living garden landing','Living garden access step'))]
# R26: continuous solid deck and matching house plinth fill the exposed wall offsets.
objects[:]=[o for o in objects if o['name']!='Entrance step']
prism('R26 House plinth outer masonry face infill',[[house_e,house_s],[house_w,house_s],[house_w,house_n],[house_e,house_n]],0,.60,'slab',0,'slab')
seg('R26 East plot boundary low solid wall',plot[0],plot[3],0,.60,.15,'paving',0,'exterior-edge')
# Open northeast deck with three-foot clear planted perimeter.
ne_e=.075+3*FT; ne_s=PZ+5.8588; ne_end=PX+2.0
front_slope=(fz-left_front)/fx
def ne_n(x):return front_at(x)-(.075+3*FT)*math.sqrt(1+front_slope**2)
# R33: extend only northward, stopping at the inner face of the plot wall.
def ne_border33(x):return front_at(x)-.075*math.sqrt(1+front_slope**2)
deck_poly('Northeast east wing open to sky',[[ne_e,ne_s],[house_e,ne_s],[house_e,house_n],[ne_e,house_n]])
deck_poly('Northeast north wing open to sky',[[ne_e,house_n],[ne_end,house_n],[ne_end,ne_border33(ne_end)],[ne_e,ne_border33(ne_e)]])
prism('R25 East planting strip 3 ft clear',[[.075,ne_s],[ne_e,ne_s],[ne_e,ne_n(ne_e)],[.075,ne_n(.075)]],.01,.10,'soil25',0,'landscape')
prism('R33 Retained east planting corner',[[.075,ne_n(.075)],[ne_e,ne_n(ne_e)],[ne_e,ne_border33(ne_e)],[.075,ne_border33(.075)]],.01,.10,'soil25',0,'landscape')
def light_guard(name,a,b):
 # Low solid edging with open vertical steel guard above; final guard design by architect.
 edge25(name+' low solid planter edging',a,b,.20,.10)
 edge25(name+' open guard top',a,b,.04,.04,'trim',deck_top+1.06)
 n=math.ceil(math.dist(a,b)/.11)
 for i in range(n+1):
  t=i/n;x=a[0]+(b[0]-a[0])*t;z=a[1]+(b[1]-a[1])*t
  box('R25 '+name+' open guard upright',x,deck_top+.64,z,.018,.88,.018,'trim',0,'exterior-edge')
light_guard('NE east',(ne_e+.05,ne_s),(ne_e+.05,ne_n(ne_e)-.05))
light_guard('NE east north extension',(ne_e+.05,ne_n(ne_e)-.05),(ne_e+.05,ne_border33(ne_e)-.05))
light_guard('NE north',(ne_e+.05,ne_border33(ne_e)-.05),(ne_end-.05,ne_border33(ne_end)-.05))
# Guards at remaining exposed ends; preserve a 1m approach from the entrance.
# R26: southward garden access beside the east face of the lift.
stair26_left=ne_e+.10; stair26_right=stair26_left+.75
light_guard('NE south end',(stair26_right+.045,ne_s+.05),(house_e-.05,ne_s+.05))
for i in range(1,4):
 h=deck_top-i*.156
 box('R26 Garden steps south of NE deck beside lift', (stair26_left+stair26_right)/2,h/2,ne_s-.30*(i-.5),.75,h,.30,'paving',0,'exterior-deck')
for x in [stair26_left-.0125,stair26_right+.0125]:
 for i in range(4):
  h=deck_top-i*.156; z=ne_s-.30*i
  box('R26 Garden stair guard upright',x,h+.45,z,.025,.90,.025,'trim',0,'exterior-edge')
light_guard('NE entrance edge',(ne_end-.05,house_n+1.1),(ne_end-.05,ne_border33(ne_end)-.05))
for i in range(1,4):
 h=.624-i*.156
 box('R25 Northeast access step',ne_end+.30*(i-.5),h/2,house_n+.55,.30,h,1.0,'paving',0,'exterior-deck')
for i in range(12):
 z=ne_s+.45+i*(ne_n(.50)-ne_s-.9)/11
 box('R25 Low east planting',.51,.26,z,.42,.30,.44,'leaf25',0,'landscape')
# R33: north planting removed; existing east planting retained.
# Five-foot south enclosure with the retained one-metre opening and steps.
gate_c=PX+2.55; gate_a=gate_c-.5;gate_b=gate_c+.5
for a,b in [(house_e,gate_a),(gate_b,west_limit(south_edge))]:edge25('South wall 5 ft high',(a,south_edge-.075),(b,south_edge-.075),5*FT,.15)
for i in range(1,4):
 h=.624-i*.156
 box('R25 Backyard access step aligned to utility door',gate_c,h/2,south_edge-.15-.30*(i-.5),1,h,.30,'paving',0,'exterior-deck')
# The north edge of the west deck retains an open garden route and guards.
# Owner correction: south-to-north wall parallel to east plot boundary.
edge25('West wall 1 ft above deck, parallel east boundary',(west_wall_x,west_wall_start),(west_wall_x,west_end),deck_top+FT,.15,base=0)
for i in range(1,4):
 h=.624-i*.156
 box('R25 West garden access step',house_w+.60,h/2,west_end+.30*(i-.5),1,h,.30,'paving',0,'exterior-deck')
light_guard('West deck north edge',(house_w+1.15,west_end-.05),(west_limit(west_end)-.05,west_end-.05))
# Conceptual MS canopy members and individually expressed terracotta tile courses.
def member25(name,a,b,w,h,mat='trim'):
 dx,dy,dz=[b[i]-a[i] for i in range(3)];length=math.sqrt(dx*dx+dy*dy+dz*dz)
 box('R25 '+name,*[(a[i]+b[i])/2 for i in range(3)],length,h,w,mat,0,'exterior-canopy')
 u=[dx/length,dy/length,dz/length];qw=math.sqrt((1+u[0])/2)
 objects[-1]['quat']=[0,-u[2]/(2*qw),u[1]/(2*qw),qw] if qw>1e-8 else [0,1,0,0]
def sy(z):return 3.50-.45*(house_s-z)/(house_s-south_edge)
for j in range(6):
 x=house_e+(house_w-house_e)*j/5
 member25('South MS rafter conceptual',(x,sy(south_edge)-.08,south_edge),(x,3.42,house_s),.07,.12)
 if abs(x-gate_c)>.6:box('R25 South MS post conceptual',x,(deck_top+2.97)/2,south_edge+.06,.08,2.97-deck_top,.08,'trim',0,'exterior-canopy')
for z in [south_edge+.06,house_s-.04]:member25('South MS longitudinal beam',(house_e,sy(z)-.12,z),(house_w,sy(z)-.12,z),.08,.14)
for j in range(6):
 za=south_edge+(house_s-south_edge)*j/6;zb=south_edge+(house_s-south_edge)*(j+1)/6
 for i in range(math.ceil((house_w-house_e)/.25)):
  xa=house_e+i*.25;xb=min(xa+.245,house_w)
  member25('South terracotta tile',( (xa+xb)/2,sy(za),za),((xa+xb)/2,sy(zb),zb),xb-xa,.035,'terracotta25')
west_roof_s=PZ+2.4464
west_roof_n=PZ+6.25
exterior25={'status':'Complete; owner corrected wall direction to south–north parallel to east boundary','southDeckDepth':1.524,'deckTop':deck_top,'northeastPlantingClearWidth':.9144,'northeastSolidEdgingHeight':.20,'northeastOpenGuardHeight':1.10,'southWallHeight':1.524,'backyardOpening':1.0,'westDeckWidthAtEnds':[west_limit(south_edge)-house_w,west_limit(west_end)-house_w],'wallDirection':'south to north, parallel to east plot boundary','westWallHeightAboveDeck':.3048,'westWallCentreX':west_wall_x,'westWallZInterval':[west_wall_start,west_end],'canopy':'Conceptual MS with terracotta tiles; south and west only','vastuApproval':'Owner approved lighter northeast treatment and south/west canopy exception','structuralStatus':'P13 removal, canopy members, junctions, foundations and guard design require engineering; not fabrication drawings'}

# Revision 26: approved west bathroom and powder room under the retained roof.
materials.update(wet26=[.76,.80,.77,1],panel26=[.89,.88,.82,1],bowl26=[.60,.68,.67,1])
panel26=.1016
bath_fixture_datum=PZ+2.548
bath_s=PZ+guest_bath_door_start
bath_n=bath_fixture_datum+8*.3048
powder_s=bath_n+panel26; powder_n=PZ+6.25-panel26
wet_e=house_w; wet_w=west_limit(bath_fixture_datum)-panel26; wet_width=wet_w-wet_e
# Match the structural roof slab over the ground floor (+3.870 m top).
wet_roof_top=.6+3.15+.12
wet_roof_thickness=.20
wet_top=wet_roof_top-wet_roof_thickness
# Use boxes with panel thickness exactly four inches; main house wall is retained.
def wetbox(name,x,y,z,w,h,d,mat='panel26',kind='structure'):
 box('R26 '+name,x,y,z,w,h,d,mat,0,kind)
def panel_x(name,xa,xb,zc,base=deck_top,top=wet_top):wetbox(name,(xa+xb)/2,(base+top)/2,zc,xb-xa,top-base,panel26)
def panel_z(name,xc,za,zb,base=deck_top,top=wet_top):wetbox(name,xc,(base+top)/2,(za+zb)/2,panel26,top-base,zb-za)
panel_x('Bathroom south 4 inch panel',wet_e,wet_w+panel26,bath_s-panel26/2)
panel_x('Bathroom powder shared 4 inch panel',wet_e,wet_w+panel26,bath_n+panel26/2)
# The raised roof frees the full 350 mm aperture above the 2286 mm house-FFL sill.
from scripts.high_vent_sills import SILL as HIGH_VENT_SILL
wet_vent_height=.35
wet_vent_base=.6+HIGH_VENT_SILL
# West panels incorporate actual high-level louvred ventilation openings.
for title,za,zb in [('Bathroom',bath_s-panel26,powder_s),('Powder room',powder_s,powder_n+panel26)]:
 vent_c=(za+zb)/2;v0=vent_c-.275;v1=vent_c+.275;vb=wet_vent_base;vt=vb+wet_vent_height
 panel_z(title+' west panel south of vent',wet_w+panel26/2,za,v0)
 panel_z(title+' west panel north of vent',wet_w+panel26/2,v1,zb)
 panel_z(title+' west panel below vent',wet_w+panel26/2,v0,v1,deck_top,vb)
 panel_z(title+' west panel above vent',wet_w+panel26/2,v0,v1,vt,wet_top)
 for k in range(6):wetbox(title+' high ventilation louvre',wet_w+panel26/2,vb+.025+k*.058,vent_c,panel26,.018,.55,'trim','opening')
# North entry: 700 mm clear sliding doorway beside living-room west entrance.
door26_a=wet_e+.2286;door26_b=door26_a+.70;door26_z=powder_n+panel26/2
panel_x('Powder north panel east jamb',wet_e,door26_a,door26_z)
panel_x('Powder north panel west jamb',door26_b,wet_w+panel26,door26_z)
panel_x('Powder north panel door header',door26_a,door26_b,door26_z,deck_top+2.10,wet_top)
wetbox('Powder north sliding door open',door26_b+.35,deck_top+1.04,PZ+6.25+.035,.74,2.08,.035,'wood','opening')
wetbox('Powder north sliding track',wet_e+.80,deck_top+2.14,PZ+6.25+.055,1.50,.035,.035,'trim','opening')
wetbox('Powder sliding door handle',door26_b+.06,deck_top+1.0,PZ+6.25+.062,.025,.20,.025,'trim','opening')
# Rehang living garden leaf at north jamb: clears powder entry approach.
for o in objects:
 if o['name']=='Living garden door outward-open leaf':o['p'][2]=PZ+7.17+living_garden_shift
 if o['name']=='Living garden door handle':o['p'][2]=PZ+7.135+living_garden_shift
# The wall panels close directly to the flat slab soffit. Existing steel
# support positions are extended, with the post at the guest vent shifted 350 mm.
west_roof_outer=wet_w+panel26
west_beam_top=wet_top
west_beam_y=west_beam_top-.07
for j in range(4):
 z=west_roof_s+(west_roof_n-west_roof_s)*j/3-(.350 if j==1 else 0)
 box('R25 West MS post conceptual',west_roof_outer-.0508,(deck_top+west_beam_y-.07)/2,z,.08,west_beam_y-.07-deck_top,.08,'trim',0,'exterior-canopy')
member25('West outer MS beam',(west_roof_outer-.0508,west_beam_y,west_roof_s),
         (west_roof_outer-.0508,west_beam_y,west_roof_n),.08,.14)
member25('West house-side MS beam',(house_w,west_beam_y,west_roof_s),
         (house_w,west_beam_y,west_roof_n),.08,.14)
for title,za,zb in [('Guest bathroom',bath_s,bath_n),('Powder room',powder_s,powder_n)]:
 wetbox(title+' waterproof floor',(wet_e+wet_w)/2,deck_top-.012,(za+zb)/2,wet_width,.024,zb-za,'wet26','floor')
 rooms.append(dict(name=title,x=(wet_e+wet_w)/2,z=(za+zb)/2,floor=0,dimensions=f'{wet_width:.3f} × {zb-za:.3f} m'))
# Bathroom: WC faces north, basin beyond guest doorway, shower at north end.
cx=wet_w-.30;cz=bath_fixture_datum+.38
wetbox('Bathroom WC north-facing base',cx,deck_top+.18,cz,.34,.36,.52,'white','furniture')
wetbox('Bathroom WC north-facing seat',cx,deck_top+.405,cz+.07,.40,.055,.55,'white','furniture')
wetbox('Bathroom WC bowl inset',cx,deck_top+.435,cz+.09,.25,.008,.34,'bowl26','furniture')
wetbox('Bathroom WC cistern',cx,deck_top+.57,bath_fixture_datum+.10,.40,.48,.17,'white','furniture')
wetbox('Bathroom east wall basin',wet_e+.19,deck_top+.80,bath_fixture_datum+1.24,.35,.14,.55,'white','furniture')
wetbox('Bathroom basin inset',wet_e+.19,deck_top+.875,bath_fixture_datum+1.24,.25,.01,.37,'bowl26','furniture')
wetbox('Bathroom basin mirror',wet_e+.025,deck_top+1.40,bath_fixture_datum+1.24,.025,.70,.55,'glass','furniture')
shower_s=bath_n-.90
wetbox('Bathroom shower floor',(wet_e+wet_w)/2,deck_top-.004,bath_n-.45,wet_width,.008,.90,'white','floor')
wetbox('Bathroom shower glass fixed panel',wet_w-(wet_width-.72)/2,deck_top+.98,shower_s,wet_width-.72,1.96,.012,'glass','furniture')
wetbox('Bathroom shower fixed glass frame',wet_e+.72,deck_top+.98,shower_s,.025,1.96,.025,'trim','furniture')
wetbox('Bathroom shower north wall riser',wet_e+.42,deck_top+1.25,bath_n-.035,.025,1.5,.025,'trim','furniture')
wetbox('Bathroom shower head',wet_e+.42,deck_top+2.04,bath_n-.17,.22,.025,.25,'trim','furniture')
wetbox('Bathroom linear shower drain',(wet_e+wet_w)/2,deck_top+.002,bath_n-.07,wet_width-.14,.004,.06,'trim','furniture')
# Powder WC faces east (approved exception); basin occupies northwest corner.
pcx=wet_w-.34;pcz=powder_s+.35
wetbox('Powder WC east-facing base',pcx,deck_top+.18,pcz,.52,.36,.34,'white','furniture')
wetbox('Powder WC east-facing seat',pcx-.07,deck_top+.405,pcz,.55,.055,.40,'white','furniture')
wetbox('Powder WC bowl inset',pcx-.09,deck_top+.435,pcz,.34,.008,.25,'bowl26','furniture')
wetbox('Powder WC west cistern',wet_w-.09,deck_top+.57,pcz,.17,.48,.40,'white','furniture')
wetbox('Powder compact north basin',wet_w-.21,deck_top+.80,powder_n-.145,.38,.14,.26,'white','furniture')
wetbox('Powder basin inset',wet_w-.21,deck_top+.875,powder_n-.15,.26,.008,.17,'bowl26','furniture')
wetbox('Powder basin mirror',wet_w-.21,deck_top+1.35,powder_n-.02,.38,.60,.02,'glass','furniture')
# Solid utility base and entrance landing; steps remain outside the deck footprint.
local('R26 Solid utility plinth',1.8,.30,-.6625,3.6,.60,1.325,'slab',0,'slab')
objects[:]=[o for o in objects if o['name']!='R25 Northeast access step']
prism('R26 Solid main entrance landing',[[ne_end,house_n],[ne_end+1.5,house_n],[ne_end+1.5,house_n+1.1],[ne_end,house_n+1.1]],0,deck_top,'deck25',0,'exterior-deck')
for i in range(1,4):
 h=deck_top-i*.156
 box('R26 Main entrance steps outside deck',ne_end+.75,h/2,house_n+1.1+.30*(i-.5),1.50,h,.30,'paving',0,'exterior-deck')
for x in [stair26_left-.0125,stair26_right+.0125]:
 member25('Garden stair sloping handrail',(x,deck_top+.90,ne_s),(x,.156+.90,ne_s-.90),.025,.025)
 objects[-1]['kind']='exterior-edge'
exterior26={'status':'implemented','eastBoundary':{'height':.6,'thickness':.15,'from':plot[0],'to':plot[3]},'solidDeckBase':True,'gardenSteps':{'clearWidth':.75,'riser':.156,'tread':.30,'direction':'south from northeast deck, east of lift'},'canopyRemovedWestLocalZ':[south_edge-PZ,2.4464],'retainedWestRoofLocalZ':[2.4464,6.25],'bathroom':{'clearSize':[wet_width,bath_n-bath_s],'localZ':[bath_s-PZ,bath_n-PZ],'access':'existing guest-bedroom west door','wcFacing':'north'},'powderRoom':{'clearSize':[wet_width,powder_n-powder_s],'localZ':[powder_s-PZ,powder_n-PZ],'northDoorWidth':.70,'door':'external surface slider, shown open','wcFacing':'east'},'wallPanelThickness':panel26,'livingDoor':'north-jamb outward hinge to keep powder approach clear','vastuExceptionsApproved':['bathroom west/southwest transitional position','east-facing powder-room WC'],'limits':'Conceptual panel support, waterproofing, plumbing, ventilation and roof closure require detailed design. Compact powder room is not an accessible layout.'}

# Revision 27: owner-approved two-car north-edge parking and attached canopy.
materials.update(parking27=[.68,.68,.63,1],roof27=[.57,.60,.56,1],car27a=[.76,.78,.76,1],car27b=[.23,.37,.43,1],car27c=[.57,.29,.23,1],tyre27=[.12,.13,.13,1],utility27=[.63,.70,.58,1])
# The original Plot boundary loop included a full north segment behind the old gate.
objects[:]=[o for o in objects if not (o['name'] in ['Front compound wall','Entrance gate pier','Entrance sliding gate','Gate vertical','Driveway and portico approach'] or o['name']=='Plot boundary' and o['p'][2]>20)]
front_angle=math.atan(front_slope);front_cos=math.cos(front_angle)
main_gate_c=PX+main_door_start45+main_door_width45/2;ped_a=main_gate_c-.60*front_cos;ped_b=main_gate_c+.60*front_cos
veh_a=(PX+2.25+1.075/2+.60*front_cos)+.20*front_cos;veh_b=veh_a+5.40*front_cos
# Gates and walls are on the measured north plot line, with piers outside clear openings.
def north_seg27(name,a,b,base,height,thickness,mat='wall',kind='boundary'):
 seg('R27 '+name,(a,front_at(a)),(b,front_at(b)),base,height,thickness,mat,0,kind)
for a,b in [(0,ped_a),(ped_b,veh_a),(veh_b,fx)]:north_seg27('North solid boundary wall',a,b,0,.60,.15)
for c in [ped_a-.10*front_cos,ped_b+.10*front_cos,veh_b+.10*front_cos]:north_seg27('Gate masonry pier',c-.10*front_cos,c+.10*front_cos,0,1.35,.20)
north_seg27('Pedestrian gate exactly aligned to main entrance',ped_a+.012*front_cos,ped_b-.012*front_cos,.05,1.15,.045,'wood','gate')
# Four folding leaves are shown closed. Hinges indicate two leaves stacking each side.
for j in range(4):
 a=veh_a+(veh_b-veh_a)*j/4+.008*front_cos;b=veh_a+(veh_b-veh_a)*(j+1)/4-.008*front_cos
 north_seg27('Vehicle gate folding leaf '+str(j+1),a,b,.05,1.15,.045,'wood','gate')
 north_seg27('Vehicle gate leaf top rail '+str(j+1),a,b,1.15,.035,.055,'oak','gate')
for x in [ped_b-.15*front_cos,veh_a+(veh_b-veh_a)/2-.10*front_cos]:box('R27 Gate handle',x,.68,front_at(x)-.04,.025,.20,.025,'trim',0,'gate')
# Direct pedestrian approach is outside the parking bays and meets existing main steps.
path_s=house_n+2.0
prism('R27 Direct main-entry pedestrian path',[[ped_a,path_s],[ped_b,path_s],[ped_b,front_at(ped_b)-.075],[ped_a,front_at(ped_a)-.075]],.002,.038,'paving',0,'parking')
# A single surface covers parking and the free strip behind it; north edge stays in plot.
park_a=veh_a;park_b=veh_b;park_s=house_n+.03
prism('R27 Parking and north utility forecourt',[[park_a,park_s],[park_b,park_s],[park_b,front_at(park_b)-.075],[park_a,front_at(park_a)-.075]],.002,.038,'parking27',0,'parking')
# Bays face due north, staggered to follow the sloping boundary without entering the path.
# Each 4.2m compact car has a 4.5m-long bay; the approximately 2.66m width derives from the gate.
bays27=[]
for i in range(2):
 xa=park_a+(park_b-park_a)*i/2;xb=park_a+(park_b-park_a)*(i+1)/2
 zn=front_at(xb)-.15;zs=zn-4.5;cx=(xa+xb)/2;cz=(zs+zn)/2
 bays27.append({'number':i+1,'bounds':[xa,zs,xb,zn],'clearSize':[xb-xa,4.5],'carSize':[1.75,4.2],'facing':'north','rearGapToHouseNorth':zs-house_n if xa<house_w else None})
 for a,b in [((xa+.025,zs),(xa+.025,zn)),((xb-.025,zs),(xb-.025,zn)),((xa+.025,zs),(xb-.025,zs))]:seg('R27 Parking bay '+str(i+1)+' line',a,b,.041,.005,.035,'white',0,'parking')
 col=['car27a','car27b','car27c'][i]
 box('R27 Compact car '+str(i+1)+' body',cx,.56,cz,1.75,.70,4.2,col,0,'parking-vehicle')
 box('R27 Compact car '+str(i+1)+' cabin',cx,1.12,cz-.05,1.50,.60,2.35,col,0,'parking-vehicle')
 for z in [cz+1.14,cz-1.24]:box('R27 Car glass',cx,1.12,z,1.42,.43,.025,'glass',0,'parking-vehicle')
 for x in [cx-.755,cx+.755]:box('R27 Car side glazing',x,1.13,cz-.05,.018,.40,2.08,'glass',0,'parking-vehicle')
 for x in [cx-.85,cx+.85]:
  for z in [cz-1.30,cz+1.30]:box('R27 Car wheel',x,.32,z,.16,.52,.57,'tyre27',0,'parking-vehicle')
 for x in [cx-.60,cx+.60]:box('R27 Car north headlamp',x,.64,cz+2.105,.28,.12,.025,'white',0,'parking-vehicle')
 # Wheel stop is outside the vehicle body and clear of the folding gate.
 box('R27 Parking wheel stop',cx,.09,zn-.07,1.5,.10,.10,'trim',0,'parking')
# Reserved utility space is represented by floor finishes, without installing equipment.
# A shallow shoe-rack zone leaves approximately 800 mm circulation behind bay 1.
shoe_rect=[park_a+.12,house_n+.05,park_a+1.55,house_n+.35]
prism('R27 Shoe storage provision',[[shoe_rect[0],shoe_rect[1]],[shoe_rect[2],shoe_rect[1]],[shoe_rect[2],shoe_rect[3]],[shoe_rect[0],shoe_rect[3]]],.042,.006,'utility27',0,'utility-provision')
# Beyond the NW house corner, reserve space behind the middle/third bays for EV/cycles.
utility_rect=[11.4482, 14.20913431309904, 14.746546267682813, 15.893289755556575]  # Existing utility provision retained.
prism('R27 EV and cycle utility apron beyond house NW corner',[[utility_rect[0],utility_rect[1]],[utility_rect[2],utility_rect[1]],[utility_rect[2],utility_rect[3]],[utility_rect[0],utility_rect[3]]],.002,.038,'utility27',0,'utility-provision')
# Lightweight sloping canopy attaches below the first-floor slab to the north facade.
# It spans the gate without any post within the 5.4m opening; all supports are conceptual.
roof_a=veh_a-.12;roof_b=veh_b+.12;roof_s=house_n;roof_n=lambda x:front_at(x)-.01
roof_y=lambda z:3.50-.07*(z-house_n)
def beam27(name,a,b,w=.10,h=.16,mat='trim'):
 member25(name,a,b,w,h,mat);objects[-1]['name']='R27 '+name;objects[-1]['kind']='parking-canopy'
# Gate-edge and house-edge beams. West end is supported independently beyond the house.
beam27('Canopy front clear-span beam',(roof_a,roof_y(roof_n(roof_a))-.12,roof_n(roof_a)-.08),(roof_b,roof_y(roof_n(roof_b))-.12,roof_n(roof_b)-.08),.14,.24)
beam27('North facade canopy ledger',(roof_a,3.36,roof_s),(house_w,3.36,roof_s),.12,.20)
beam27('Canopy west extension rear beam',(house_w,3.36,roof_s),(roof_b,3.36,roof_s),.14,.24)
for x,z in [(veh_a-.10*front_cos,front_at(veh_a-.10*front_cos)-.15),(veh_b+.10*front_cos,front_at(veh_b+.10*front_cos)-.15),(roof_b,roof_s+.08)]:
 top=roof_y(z)-.16
 box('R27 Canopy perimeter steel post',x,top/2,z,.10,top,.10,'trim',0,'parking-canopy')
for i in range(8):
 x=roof_a+(roof_b-roof_a)*i/7;zn=roof_n(x)
 beam27('Canopy north-south rafter',(x,roof_y(roof_s)-.08,roof_s),(x,roof_y(zn)-.08,zn),.065,.14)
# Narrow longitudinal roof strips follow the actual angled boundary and stop inside it.
for i in range(40):
 xa=roof_a+(roof_b-roof_a)*i/40;xb=roof_a+(roof_b-roof_a)*(i+1)/40
 zn=min(roof_n(xa),roof_n(xb));x=(xa+xb)/2
 beam27('Lightweight parking roof sheet',(x,roof_y(roof_s),roof_s),(x,roof_y(zn),zn),xb-xa,.035,'roof27')
beam27('Front parking canopy gutter',(roof_a,roof_y(roof_n(roof_a))-.03,roof_n(roof_a)-.04),(roof_b,roof_y(roof_n(roof_b))-.03,roof_n(roof_b)-.04),.12,.08,'roof27')
# Downpipe stays at the outer pier, without crossing the pedestrian path or car openings.
xx=veh_b+.10*front_cos;zz=front_at(xx)-.15
box('R27 Canopy rainwater downpipe',xx-.07,1.4,zz,.055,2.75,.055,'roof27',0,'parking-canopy')
parking27={'revision':32,'status':'implemented','northWall':{'height':.6,'thickness':.15},'pedestrianGate':{'clearWidth':1.2,'centreX':main_gate_c,'xInterval':[ped_a,ped_b],'alignment':'exact main-entrance centreline'},'vehicleGate':{'clearWidthAlongBoundary':5.4,'xInterval':[veh_a,veh_b],'position':'west of pedestrian gate','operation':'four folding leaves shown closed; hardware and stack travel require design'},'bays':bays27,'parkingAtPlotEdge':True,'utility':{'shoeStorageBounds':shoe_rect,'evCycleProvisionBounds':utility_rect,'continuousStrip':False,'minimumStripBesideHouse':bays27[1]['bounds'][1]-house_n},'canopy':{'attachment':'house north facade below first-floor slab; independent west perimeter support','xInterval':[roof_a,roof_b],'southZ':roof_s,'coversVehicleGate':True,'material':'lightweight roof on conceptual steel','houseEdgeHeight':3.5,'gateEdgeHeightRange':[roof_y(roof_n(roof_a)),roof_y(roof_n(roof_b))]},'vastuExceptionsApproved':['attached north parking canopy extending over boundary vehicle gate'],'limitations':['Two compact cars illustrated at 1750 × 4200 mm; larger vehicles require a new fit check.','Middle-bay rear strip is approximately 646 mm, not a continuous generous passage; utility provision is concentrated near entrance and beyond northwest corner.','Gate folding travel, road manoeuvring, canopy wind loads, drainage, supports and attachments require detailed design.','EV and cycle area is reserved space, not an installed charger or an additional car bay.']}

# Revision 28: terrace canopy, open terracotta screens and lift landing.
TERRACE28=10.17
roof28=lambda z:TERRACE28+3.30+.16*(z+.25) # R42: retain southward 16% fall; clear screens at new south eave
pillar28={p[0]:p[1:] for p in pillar_layout}
materials.update(terracotta28=[.70,.32,.19,1],tileLight28=[.77,.39,.24,1])
# Replace exterior terrace parapets with segmented walls; north/west open terrace stays low.
objects[:]=[o for o in objects if not (o['floor']==3 and (o['name'].startswith('Terrace parapet') or o['name']=='Terrace stairwell guard')) and o['name']!='Lift shaft roof • indicative height']
def wall28(name,a,b,h,base=0,th=.2032,mat='wall',kind='terrace-wall'):
 seg('R28 '+name,(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),TERRACE28+base,h,th,mat,3,kind)
def screen28(name,a,b,solid,open_height):
 wall28(name+' solid base',a,b,solid)
 # Grid of real open rectangular cells: horizontal and vertical clay webs, no opaque backing.
 length=math.dist(a,b); ux=(b[0]-a[0])/length;uz=(b[1]-a[1])/length
 rows=round(open_height/.3048);cols=math.ceil(length/.32);ch=open_height/rows;cw=length/cols;web=.035
 for j in range(rows+1):
  hh=web/2 if j in [0,rows] else web
  yy=solid+j*ch-(web/2 if j else 0)
  wall28(name+' terracotta horizontal web',a,b,hh,yy,.15,'terracotta28','terrace-screen')
 for i in range(cols+1):
  # End webs remain within segment extents.
  ss=max(0,i*cw-web/2);ee=min(length,i*cw+web/2)
  aa=(a[0]+ux*ss,a[1]+uz*ss);bb=(a[0]+ux*ee,a[1]+uz*ee)
  wall28(name+' terracotta vertical web',aa,bb,open_height,solid,.15,'terracotta28','terrace-screen')
 wall28(name+' screen coping',a,b,.06,solid+open_height,.22,'terracotta28','terrace-screen')
# R42: southern west bay covered; north of P09 line and southeast remain open.
wall28('South southeast open-terrace parapet',(0,-.0016),(3.20,-.0016),.6)
screen28('South P02-P03',(3.20,-.0016),(W,-.0016),3*FT,6*FT)
wall28('East south open-terrace parapet',(-.0016,0),(-.0016,3.58),.6)
screen28('West P03-P06',(W+.0016,0),(W+.0016,3.745),3*FT,6*FT)
screen28('East covered south of lift',(-.0016,3.58),(-.0016,4.6468),3*FT,6*FT)
screen28('East covered north of lift',(-.0016,5.5468),(-.0016,7.847),3*FT,6*FT)
wall28('East northeast open-terrace parapet',(-.0016,7.847),(-.0016,D),.6)
wall28('North open-terrace parapet',(0,D+.0016),(W,D+.0016),.6)
screen28('West covered north of headroom',(W+.0016,6.095),(W+.0016,7.737),3*FT,6*FT)
wall28('West north open-terrace parapet',(W+.0016,7.737),(W+.0016,D),.6)
# Shared southern bay/stairwell wall uses the stairwell's 6 ft solid + 3 ft open specification.
# P04-P05 terrace partition removed at owner request; pillars and roof beam retained.
# R35: one straight, uniform wall through both pillar footprints.
screen28('Stairwell south shared P05-P06',(3.425,3.745),(7.825,3.745),6*FT,3*FT)
screen28('Stairwell east guard replacement',(6.675,3.745),(6.675,6.095),6*FT,3*FT)
screen28('Stairwell north guard replacement',(3.425,6.095),(6.675,6.095),6*FT,3*FT)
# Existing open stair arrival is on the east side in compass terms (-X); retain it.
# Close the southern part of that side, with a 1.2 m opening to the top return flight.
screen28('Headroom east side south of arrival',(3.425,3.745),(3.425,4.845),6*FT,3*FT)
wall28('Headroom arrival lintel',(3.425,4.845),(3.425,6.095),.18,2.20)
# Upper ventilation band over stair arrival.
wall28('Headroom arrival upper clay band',(3.425,4.845),(3.425,6.095),.10,9*FT-.10,.15,'terracotta28','terrace-screen')
for z in [4.86,5.16,5.46,5.76,6.08]:local('R28 Headroom entrance upper open web',3.425,TERRACE28+(2.38+9*FT)/2,z,.15,9*FT-2.38,.035,'terracotta28',3,'terrace-screen')
# Roof framing uses actual column coordinates. Structural dimensions are indicative.
def member28(name,a,b,width=.14,height=.20,mat='trim',kind='terrace-roof'):
 dx,dy,dz=[b[i]-a[i] for i in range(3)];length=math.sqrt(dx*dx+dy*dy+dz*dz)
 local('R28 '+name,*[(a[i]+b[i])/2 for i in range(3)],length,height,width,mat,3,kind)
 u=[dx/length,dy/length,dz/length];qw=math.sqrt((1+u[0])/2)
 objects[-1]['quat']=[0,-u[2]/(2*qw),u[1]/(2*qw),qw] if qw>1e-8 else [0,1,0,0]
canopy_pillars28=['P02','P03','P04','P05','P06','P07','P08','P09']
for pid in canopy_pillars28:
 x,z,w,dp=pillar28[pid];top=roof28(z)-.09
 local('R28 '+pid+' terrace support extension',x,(TERRACE28+top)/2,z,w,top-TERRACE28,dp,'pillar',3,'terrace-column')
for aa,bb in [('P04','P08'),('P04','P05'),('P05','P06'),('P05','P09'),('P08','P09'),('P06','P07'),('P05','P07'),('P02','P03'),('P02','P05'),('P03','P06'),('P07','P09')]:
 x,z,*_=pillar28[aa];xx,zz,*_=pillar28[bb]
 member28(aa+'-'+bb+' conceptual roof beam',(x,roof28(z)-.15,z),(xx,roof28(zz)-.15,zz),.20,.30)
# Connected middle/east and northwest roof, including retained stair headroom.
# One south-falling plane; no overlapping roof patches or internal valleys.
roof_patches28=[('Middle east canopy',-.25,3.20,3.335,7.98),('Northwest canopy to P09',3.20,8.075,6.35,7.98),('Stair headroom',3.20,8.075,3.335,6.35),('Southwest P02-P03-P05-P06 canopy',3.20,8.075,-.25,3.335)]
for title,xa,xb,za,zb in roof_patches28:
 # Rafters run downhill; cross battens and lapped tiles show the tiled construction.
 for i in range(math.ceil((xb-xa)/.9)+1):
  x=xa+(xb-xa)*i/math.ceil((xb-xa)/.9)
  member28(title+' rafter',(x,roof28(za)-.06,za),(x,roof28(zb)-.06,zb),.065,.12)
 nz=math.ceil((zb-za)/.32);nx=math.ceil((xb-xa)/.255)
 for j in range(nz):
  zs=za+(zb-za)*j/nz;zn=za+(zb-za)*(j+1)/nz
  member28(title+' tile batten',(xa,roof28(zs)-.005,zs),(xb,roof28(zs)-.005,zs),.04,.045)
  for i in range(nx):
   xs=xa+(xb-xa)*i/nx;xe=xa+(xb-xa)*(i+1)/nx;x=(xs+xe)/2
   member28(title+' terracotta roof tile',(x,roof28(zs)+.025,zs),(x,roof28(zn)+.025,zn),xe-xs-.003,.04,'tileLight28' if (i+j)%5==0 else 'terracotta28')
 # Fascia perimeter follows the roof fall.
 for a,b in [((xa,za),(xb,za)),((xa,zb),(xb,zb)),((xa,za),(xa,zb)),((xb,za),(xb,zb))]:
  member28(title+' fascia',(a[0],roof28(a[1])-.025,a[1]),(b[0],roof28(b[1])-.025,b[1]),.05,.16,'terracotta28')
# South eaves gutter collects the shared downslope edge, clear of lift and stairs.
for xa,xb,z,xpipe in [(-.25,3.20,3.335,.28),(3.20,8.075,-.25,7.94)]:
 member28('South eaves gutter',(xa,roof28(z)-.10,z),(xb,roof28(z)-.10,z),.13,.10)
 top=roof28(z)-.1
 local('R28 South rainwater downpipe',xpipe,(TERRACE28+top)/2,z,.075,top-TERRACE28,.075,'trim',3,'terrace-column')
# Terrace lift shaft extends the unchanged approved east footprint.
shaft_top28=TERRACE28+4.20-.16*lift_south+.12 # retain existing lift overhead height
for z in [lift_south+.04,lift_north-.04]:
 local('R28 Terrace lift shaft glazed side',-.762,(TERRACE28+shaft_top28)/2,z,1.524,shaft_top28-TERRACE28,.08,'glass',3,'lift')
local('R28 Terrace lift east glazing',-1.484,(TERRACE28+shaft_top28)/2,5.0968,.08,shaft_top28-TERRACE28,1.364,'glass',3,'lift')
for x in [-1.484,-.04]:
 for z in [lift_south+.04,lift_north-.04]:
  local('R28 Terrace lift corner post',x,(TERRACE28+shaft_top28)/2,z,.08,shaft_top28-TERRACE28,.08,'trim',3,'lift')
door_s28,door_n28=4.6468,5.5468
# Shaft facade closes around the full door (screen is lower than door header).
for za,zb in [(lift_south,door_s28),(door_n28,lift_north)]:
 local('R28 Lift terrace facade jamb panel',-.04,(TERRACE28+shaft_top28)/2,(za+zb)/2,.08,shaft_top28-TERRACE28,zb-za,'glass',3,'lift')
local('R28 Lift terrace facade over door',-.04,(TERRACE28+2.1+shaft_top28)/2,5.0968,.08,shaft_top28-TERRACE28-2.1,.90,'glass',3,'lift')
for z in [4.8718,5.3218]:local('R28 Terrace lift landing sliding door',.005,TERRACE28+1.05,z,.06,2.10,.446,'trim',3,'opening')
local('R28 Terrace lift threshold',-.065,TERRACE28-.025,5.0968,.23,.05,.9,'slab',3,'slab')
local('R28 Terrace lift call panel',.135,TERRACE28+1.10,5.67,.04,.20,.09,'trim',3,'opening')
local('R28 Lift overhead cap indicative',-.762,shaft_top28+.05,5.0968,1.524,.1,1.524,'trim',3,'lift')
terrace28={'status':'implemented with north roof fall and approved 9 ft east screen','finishedFloor':TERRACE28,'canopyPillars':canopy_pillars28,'headroomPillars':['P05','P06','P07'],'roofFall':'north for both canopy and stair headroom','roofPitchRisePerRun':.16,'roofPatches':roof_patches28,'southWestScreens':{'solid':3*FT,'openBreezeBlock':6*FT,'total':9*FT},'eastScreen':{'solid':3*FT,'openBreezeBlock':6*FT,'total':9*FT,'vastuExceptionApproved':True},'stairwellWalls':{'solid':6*FT,'openBreezeBlock':3*FT,'total':9*FT},'southBayPassage':{'partitionRemoved':True,'between':['P04','P05'],'clearWidthBetweenPillars':2.970,'xInterval':[.230,3.200]},'stairArrivalOpening':{'x':3.425,'zInterval':[4.845,6.095],'width':1.25,'clearHeight':2.20},'lift':{'overallSize':[1.524,1.524],'landingDoorWidth':.9,'doorZInterval':[door_s28,door_n28],'roofTop':shaft_top28+.1,'overheadStatus':'indicative; select lift before structural design'},'vastuReview':'Owner retained north roof fall and explicitly approved the 9 ft eastern screen as a traditional Vastu exception in revision 29. Existing east lift approval retained. Traditional guidance only, no scientific certification.','limitations':['Conceptual three-column stair headroom framing requires engineered cantilever/beam design.','Tall breeze-block screens require engineered supports and wind-load checks.','Roof pitch and member dimensions illustrative pending tile-system selection and structural design.','Existing upper stair geometry retained; detailed landing, guarding and headroom coordination required.']}

# Revision 30: expose the stair opening to the west exterior; close the headroom west face.
objects[:]=[o for o in objects if not (o['floor']==3 and o['name']=='Level slab with stair opening' and abs(o['s'][0]-1.15)<1e-8) and not o['name'].startswith('R28 Stairwell east guard replacement') and o['name']!='R28 West open-terrace parapet']
# Preserve exterior low parapet outside the expanded stair enclosure.
# R41 south parapet already reaches the headroom.
# R41 north headroom perimeter now has a tall terracotta screen.
# Extend the north enclosing wall along the retained slab edge, closing the removed floor-strip bay.
screen28('Stairwell north enclosure extension',(6.675,6.095),(W,6.095),6*FT,3*FT)
# Explicit slab-level beam on the traced P06-P07 support line, top flush with terrace FFL.
member28('P06-P07 terrace slab-level beam',(7.710,TERRACE28-.15,3.585),(7.600,TERRACE28-.15,5.997),.30,.30,'slab','terrace-beam')
west30=W-.15+EXTERIOR_WALL_THICKNESS/2
win_s30,win_w30=4.246,1.2
upper_sill30=1.0
# Solid masonry with an actual opening; retained upper frame lies clear of the roof.
wall('R30 West stair headroom solid wall','z',west30,3.745,6.095,TERRACE28,2.40,[(win_s30,win_w30,upper_sill30,1.2,'R30 Upper west stair window')],3,EXTERIOR_WALL_THICKNESS)
# Exact sloping masonry closure from 2.4m to underside of roof framing.
xa,xb=PX+west30-EXTERIOR_WALL_THICKNESS/2,PX+west30+EXTERIOR_WALL_THICKNESS/2
za,zb=PZ+3.745,PZ+6.095
bottom=TERRACE28+2.4;top_s=roof28(3.745)-.12;top_n=roof28(6.095)-.12
objects.append({'name':'R30 Solid west headroom sloping roof closure','vertices':[[xa,bottom,za],[xb,bottom,za],[xb,bottom,zb],[xa,bottom,zb],[xa,top_s,za],[xb,top_s,za],[xb,top_n,zb],[xa,top_n,zb]],'faces':[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'mat':'wall','floor':3,'kind':'terrace-wall'})
stairwest30={'status':'implemented','removedTerraceStrip':{'xInterval':[6.675,7.825],'zInterval':[3.745,6.095],'size':[1.15,2.35,.20]},'beam':{'pillars':['P06','P07'],'top':TERRACE28,'width':.30,'depth':.30,'status':'conceptual; structural sizing required'},'windows':{'width':1.2,'height':1.2,'zInterval':[win_s30,win_s30+win_w30],'lowerSill':8.57,'lowerHead':9.77,'upperSill':TERRACE28+upper_sill30,'upperHead':TERRACE28+upper_sill30+1.2},'westHeadroom':{'centreX':west30,'thickness':EXTERIOR_WALL_THICKNESS,'solidToSlopingRoof':True,'breezeBlocksRemoved':True,'northWallExtendedToWestExterior':True},'vastuReview':'Modest west windows within a heavier solid west wall follow reviewed traditional guidance; no new exception identified. This is not scientific certification.','structuralLimit':'Floor removal, edge support, new slab-level beam, wall loading, glazing and fall protection require engineering; existing lower stair flights are unchanged.'}
terrace28['stairwellWalls']['west']='R30: solid exterior wall with upper window, continuous to roof'

# Revision 31: stainless-steel open grill, 3 ft above remaining low parapets.
materials['stainless31']=[.72,.77,.80,1]
grill31=[]
for parapet in list(objects):
 if parapet['floor']!=3 or 'parapet' not in parapet['name'].lower() or abs(parapet['s'][1]-.6)>1e-8:continue
 length=parapet['s'][0];rot=parapet['rot'];ux,uz=math.cos(rot),-math.sin(rot)
 cx,_,cz=parapet['p'];start=(cx-ux*length/2,cz-uz*length/2)
 base=parapet['p'][1]+parapet['s'][1]/2;top=base+3*FT
 intervals=[(0.,length)]
 # Terminate the grill against retained terrace columns, rather than passing through them.
 for col in objects:
  if col['kind']!='terrace-column' or 'support extension' not in col['name']:continue
  x,_,z=col['p'];along=(x-start[0])*ux+(z-start[1])*uz
  transverse=abs((x-start[0])*(-uz)+(z-start[1])*ux)
  half_along=(abs(ux)*col['s'][0]+abs(uz)*col['s'][2])/2
  half_across=(abs(uz)*col['s'][0]+abs(ux)*col['s'][2])/2
  if transverse>half_across+.025:continue
  lo,hi=along-half_along,along+half_along
  new=[]
  for a,b in intervals:
   if hi<=a or lo>=b:new.append((a,b));continue
   if lo>a:new.append((a,lo))
   if hi<b:new.append((hi,b))
  intervals=new
 for a,b in intervals:
  if b-a<.05:continue
  def point31(t):return (start[0]+ux*t,start[1]+uz*t)
  aa,bb=point31(a),point31(b)
  for title,y,h,w in [('top rail',top-.04,.04,.04),('bottom rail',base+.055,.025,.025)]:
   seg('R31 SS grill '+title,aa,bb,y,h,w,'stainless31',3,'terrace-grill')
  n=max(1,math.ceil((b-a)/1.2));posts=[a+.02+(b-a-.04)*i/n for i in range(n+1)]
  for t in posts:
   x,z=point31(t);box('R31 SS grill post',x,(base+top)/2,z,.04,top-base,.04,'stainless31',3,'terrace-grill')
  for left,right in zip(posts,posts[1:]):
   count=max(1,math.ceil((right-left)/.10))
   for j in range(1,count):
    x,z=point31(left+(right-left)*j/count)
    box('R31 SS grill vertical bar',x,(base+.080+top-.04)/2,z,.012,top-.04-base-.080,.012,'stainless31',3,'terrace-grill')
  grill31.append({'parapet':parapet['name'],'from':list(aa),'to':list(bb),'base':base,'top':top,'height':3*FT})

# R36: owner-approved south-facing PV racks over terrace canopies only.
materials.update(solar36=[.055,.105,.16,1],solarCell36=[.10,.18,.25,1],solarFrame36=[.40,.44,.46,1])
solar36=[];tilt36=math.radians(17);module_w36=1.72;module_d36=1.13
# Landscape modules, two rows per canopy; the headroom roof is retained without PV.
def pv_surface36(name,xa,xb,zs,zn,ys,thickness,mat):
 yn=ys+(zn-zs)*math.tan(tilt36)
 v=[[PX+xa,ys,PZ+zs],[PX+xb,ys,PZ+zs],[PX+xb,yn,PZ+zn],[PX+xa,yn,PZ+zn]]
 objects.append({'name':'R36 '+name,'vertices':[[x,y-thickness,z] for x,y,z in v]+v,'faces':[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],'mat':mat,'floor':3,'kind':'terrace-roof'})
# R42: all twelve modules over middle terrace only; no PV above the added south bay.
solar_zones42=[('Middle P05-P09 solar zone',-.25,8.075,3.335,7.98)]
for title,xa,xb,za,zb in solar_zones42:
 cols=4
 rows=3
 pitch=1.50
 width=cols*module_w36+(cols-1)*.035
 startx=(xa+xb-width)/2
 depth=module_d36*math.cos(tilt36)
 startz=(za+zb-((rows-1)*pitch+depth))/2
 for row in range(rows):
  zs=startz+row*pitch;zn=zs+depth;ys=roof28(zs)+.24
  for col in range(cols):
   left=startx+col*(module_w36+.035);right=left+module_w36
   ident=f'{title} row {row+1} panel {col+1}'
   pv_surface36(ident+' frame',left,right,zs,zn,ys,.04,'solarFrame36')
   pv_surface36(ident+' glass',left+.025,right-.025,zs+.025,zn-.025,ys+.025*math.tan(tilt36)+.003,.004,'solar36')
   for ix in range(12):
    for iz in range(6):
     x1=left+.04+ix*(module_w36-.08)/12;x2=x1+(module_w36-.08)/12-.008
     z1=zs+.04+iz*(depth-.08)/6;z2=z1+(depth-.08)/6-.008
     pv_surface36(ident+' cell',x1,x2,z1,z2,ys+(z1-zs)*math.tan(tilt36)+.005,.002,'solarCell36')
   # Conceptual standoffs and rails; feet extend to the existing framing datum.
   for z in [zs+.17,zn-.17]:
    yy=ys+(z-zs)*math.tan(tilt36)-.07
    member28('PV '+ident+' rack rail',(left,yy,z),(right,yy,z),.055,.06,'solarFrame36')
    objects[-1]['name']='R36 '+objects[-1]['name'][4:]
    for x in [left+.22,right-.22]:
     bottom=roof28(z)-.09
     local('R36 '+ident+' rack foot',x,(bottom+yy)/2,z,.045,yy-bottom,.045,'solarFrame36',3,'terrace-roof')
   solar36.append({'id':ident,'localBounds':[left,zs,right,zn],'southTop':ys,'northTop':ys+depth*math.tan(tilt36),'azimuth':180,'tiltDegrees':17,'nominalSize':[module_w36,module_d36]})
# R34: Kota stone finish on retained terrace slab footprints only.
# Thin visual surface overlay avoids changing the established FFL or slab geometry.
materials.update(kota34a=[.43,.49,.46,1],kota34b=[.46,.51,.48,1],kota34c=[.40,.46,.44,1],kota34d=[.48,.52,.49,1])
kota_count34=0
for slab34 in list(objects):
 if slab34['floor']!=3 or slab34['name']!='Level slab with stair opening':continue
 cx,cy,cz=slab34['p'];w,h,d=slab34['s'];xa,xb=cx-w/2,cx+w/2;za,zb=cz-d/2,cz+d/2
 for ix in range(math.floor((xa-PX)/.6),math.ceil((xb-PX)/.6)):
  for iz in range(math.floor((za-PZ)/.6),math.ceil((zb-PZ)/.6)):
   a=max(xa,PX+ix*.6+.0015);b=min(xb,PX+(ix+1)*.6-.0015)
   c=max(za,PZ+iz*.6+.0015);d34=min(zb,PZ+(iz+1)*.6-.0015)
   if b-a<=.0001 or d34-c<=.0001:continue
   mat34=['kota34a','kota34b','kota34c','kota34d'][(ix*7+iz*11)%4]
   box('R34 Kota stone terrace tile',(a+b)/2,cy+h/2+.0005,(c+d34)/2,b-a,.001,d34-c,mat34,3,'floor')
   kota_count34+=1
# R43: four west stair windows between owner-confirmed beam levels.
# The owner clarified the top slab beam is the terrace beam; there is no
# intervening west slab strip or beam at second-floor FFL in this stair bay.
beam_tops43=[3.870,5.445,8.595,10.170]
beam_depth43=.300;window_width43=4*FT;window_max_height43=6*FT
window_z43=4.846-window_width43/2
windows43=[]
for i,top in enumerate(beam_tops43):
 sill=top+.100
 ceiling=beam_tops43[i+1]-beam_depth43-.100 if i<3 else roof28(window_z43)-.30-.100
 height=min(window_max_height43,ceiling-sill)
 sill=(top+ceiling+.100-height)/2 # R44: equal clear space above and below
 # Owner correction: W1/W3 retain one foot of masonry clear of both RCC faces.
 if i in [0,2]:
  sill=top+.3048
  height=beam_tops43[i+1]-beam_depth43-.3048-sill
 windows43.append({'id':f'W{i+1}','sill':sill,'head':sill+height,'width':window_width43,'height':height,'floor':1 if i<2 else 2 if i==2 else 3})
# Remove only the incorrect second-floor strip; the terrace strip was removed in R30.
objects[:]=[o for o in objects if not (o['floor']==2 and o['name']=='Level slab with stair opening' and abs(o['s'][0]-1.15)<1e-8)]
# Clip existing storey masonry to the stair bay, retaining all outside pieces.
kept43=[]
for o in objects:
 old_window=(o['kind']=='opening' and o['floor'] in [1,2,3] and
             (o['name'].startswith(('R30 Lower west stair window','R30 Upper west stair window')) or
              (o['floor']==1 and o['name'].startswith('W2') and abs(o['p'][0]-(PX+west30))<1e-7)))
 if old_window or o['name']=='R30 West stair headroom solid wall':continue
 if o['name']=='R28 P06-P07 terrace slab-level beam':continue
 if o['floor'] in [1,2] and o['name']=='Right side wall' and abs(o['p'][0]-(PX+west30))<1e-7:
  a=o['p'][2]-PZ-o['s'][2]/2;b=a+o['s'][2]
  if a<6.095 and b>3.745:
   for lo,hi in [(a,min(b,3.745)),(max(a,6.095),b)]:
    if hi-lo>1e-8:
     piece=copy.deepcopy(o);piece['p'][2]=PZ+(lo+hi)/2;piece['s'][2]=hi-lo;kept43.append(piece)
   continue
 kept43.append(o)
objects[:]=kept43
# New masonry across levels is continuous around the opening spanning +7.020 m.
# Build each floor's portions for viewer visibility; emit each window only once.
headroom_join44=max(12.570,windows43[-1]['head']+.100)
for o in objects:
 if o['name']=='R30 Solid west headroom sloping roof closure':
  for vertex in o['vertices'][:4]:vertex[1]=headroom_join44
for floor,base,top in [(1,3.870,7.020),(2,7.020,10.170),(3,10.170,headroom_join44)]:
 holes=[]
 for w in windows43:
  lo=max(base,w['sill']);hi=min(top,w['head'])
  if hi>lo:holes.append((window_z43,window_width43,lo-base,hi-lo,'R43 temporary opening'))
 wall('R43 West stair bay masonry','z',west30,3.745,6.095,base,top-base,holes,floor,EXTERIOR_WALL_THICKNESS)
objects[:]=[o for o in objects if not o['name'].startswith('R43 temporary opening')]
for w in windows43:
 sill=w['sill'];head=w['head'];height=w['height'];floor=w['floor'];zc=4.846
 local('R43 '+w['id']+' west stair window',west30,(sill+head)/2,zc,.04,height,window_width43,'glass',floor,'opening')
 # Frames lie inside the nominal opening to maintain the exact 4 ft x <=6 ft envelope.
 for zz in [window_z43+.02,window_z43+window_width43-.02,zc]:
  local('R43 '+w['id']+' vertical frame',west30,(sill+head)/2,zz,.09,height,.04,'trim',floor,'opening')
 for yy in [sill+.0225,head-.0225]:
  local('R43 '+w['id']+' horizontal frame',west30,yy,zc,.09,.045,window_width43,'trim',floor,'opening')
# Four explicit beam envelopes. Depth confirmed provisionally; width/supports conceptual.
for i,top in enumerate(beam_tops43):
 local('R43 P06-P07 '+['ground roof','first landing','second landing','terrace'][i]+' beam | conceptual',
       west30,top-beam_depth43/2,(3.585+5.997)/2,.300,beam_depth43,5.997-3.585,'slab',1 if i<2 else 2 if i==2 else 3,'stair-beam')

metadata={'title':'Villa 002 on Villa 001 plot','units':'metres','source':'https://autode.sk/4yC0bW4','drawing':'LS - NORTH FACING VILLA 1 to 5 -12.06.2024.dwg','plot':plot,'buildingOrigin':[PX,PZ],'width':W,'depth':D,'levels':[.6,3.75,6.9,10.05],'parapet':.6,'frontLeftSetback':front_at(PX)-(PZ+D),'plotEdges':{'rear':13.142,'right':21.075,'front':16.116,'left':23.286},'revision':'14-drawing-pooja','guestBedroomRevision':{'southWindow':{'xInterval':[3.650,4.465],'height':1.5,'sill':.9,'between':'kitchen partition and P02'},'westDoor':{'zInterval':[2.548,3.31],'width':.762,'height':2.1,'pillarGap':.05},'westWindow':{'zInterval':[1.4812,2.3956],'width':.9144,'height':1.5,'sill':.9,'doorGap':.1524},'bed':{'eastEdgeX':4.69,'centreLocal':[5.59,1.32],'size':[1.8,2.0],'headDirection':'south','headboard':'attached to south wall with recess around P02'},'cupboards':{'corner':'southwest','depth':.6,'height':2.4,'southStartX':6.7948,'westEndZ':1.4412,'bedSideTableSpace':.3048,'windowFrameGap':.02,'pillar':'P03 retained and wrapped'},'northCupboards':{'xInterval':[6.39,7.595],'zInterval':[3.345,3.645],'width':1.205,'depth':.3,'height':2.4,'between':'TV console and P06','location':'northwest'},'tv':{'wall':'north','facing':'south toward bed','centreX':5.59,'screenSize':[1.2,.7],'consoleSize':[1.6,.4,.3],'vastuExceptionApproved':True}},'kitchenRevision':{'utilityBoundsLocal':[0,-1.325,3.6,0],'utilityDoor':{'wall':'south','centreX':2.55,'width':.75},'fridgeCentreLocal':[3.125,3.105],'fridgeSize':[.85,1.9,.85],'fridgeFacing':'east','westCupboards':{'depth':.6,'height':2.4,'zInterval':[.15,2.63]},'stoveCentreLocal':[.45,1.25],'cookFacing':'east','eastWindow':{'zInterval':[2.33,3.53],'width':1.2,'height':1.0,'sill':1.1},'breakfastCounter':{'pillar':'P04','size':[1.65,.65],'height':.9,'openUnderside':True},'southWindow':{'status':'4 by 3 ft requested by user','size':[1.2192,.9144],'sill':1.2,'xInterval':[.8558,2.075],'doorGap':.1},'vastuExceptionsApproved':['south utility-only door','northeast breakfast counter with open underside']},'kitchenGuestPartition':{'centreX':3.600,'thickness':.100,'kitchenFaceX':3.550,'bedroomFaceX':3.650,'alignedPillar':'P05','pillarBedroomFaceX':3.650,'shiftTowardBedroomMetres':.525,'door':{'wall':'front wall beside stairs','xInterval':[3.650,4.550],'widthMetres':.9}},'pillars':{'layout':pillar_layout,'sizesAreIndicative':True,'groundPorticoPillar':True},'pooja':{'clearSizeMetres':[1.2192,1.2192],'corner':'north-east','windowPlacement':'same east-side wall; 3 ft from pooja outer wall toward rear'},'drawingWindow':{'widthMetres':drawing_window_width,'heightMetres':drawing_window_height,'sillAboveFinishedFloorMetres':drawing_window_sill,'gapFromPoojaOuterWallMetres':.9144,'zInterval':[drawing_window_start,drawing_window_near_pooja],'pillarConflict':'P08 intersects rear edge; original pillar retained'},'windowRevisionStatus':'Requested opening depicted; traced pillar P08 conflict requires resolution','groundStair':{'straightLowerRises':6,'winderRises':3,'returnRises':9,'riserMetres':.175,'totalRiseMetres':3.15,'firstTreadStartX':4.265,'guestDoorWall':'front wall at z=3.695 beside stairs','guestDoorX':[3.650,4.550]},'notes':['Revision 12: 1.205 m wide, 300 mm deep, 2.4 m tall cupboards fill the north wall west of the TV console up to retained P06. Depth matches the TV console and height matches the southwest cupboards. Sliding doors remain within the footprint, clear of the west exterior doorway. Northwest cupboard placement is accepted by the reviewed traditional guidance.','Revision 11: guest west door reduced to 2.5 ft and west window to 3 ft, retaining 1.5 m window height and 0.5 ft gap. Door north edge stays fixed. A 600 mm deep, 2.4 m high L-shaped cupboard wraps around P03 in the southwest, stops 20 mm before the window frame and leaves exactly 1 ft beside the bed for a side table. South/west heavy storage fits reviewed traditional Vastu guidance.','Guest bedroom revision 09: south window resized to the 815 mm gap between partition and P02, height 1.5 m. A 3 ft exterior door is placed on the west wall immediately south of P06; a 1.2 × 1.5 m west window sits 0.5 ft farther south. Both window sills remain 900 mm. Bed east edge aligns to P02 centre and extends west, with a headboard fitted around P02 against the south wall; north-wall TV and console face the bed, with the Vastu exception explicitly approved by the user. Exterior door opens at the 600 mm plinth level; exterior landing and steps are not yet detailed.','Kitchen revision 08: same fridge moved against west wall beside P05, with full-height cupboards along the rest of that wall. East-facing hob and chimney replace the old east window; that window moves south of northeast P04. Continuous east worktop joins an open breakfast counter attached to P04. User approved the south utility-only doorway and open northeast breakfast counter as Vastu exceptions. New south window is 4 × 3 ft, sill 1.2 m above floor, 100 mm beside utility door. Its area is smaller than the east window; reviewed traditional guidance specifies no fixed maximum south-window size.','Utility moved outside the south kitchen wall, retaining its 3.600 × 1.325 m footprint with rotated orientation. The 750 mm utility door is centered at the former fridge x=2.550 m; the old east-side door is closed. The revision 07 fridge position was superseded by revision 08 west-wall placement. Rear counter shortened to clear the new doorway.','Corrected alignment: bedroom-side face of the 100 mm wall is flush with the bedroom-side edge of P05 at x=3.650 m; wall centre x=3.600 m. Door restored to the front wall beside stairs, immediately beyond P05. The 900 mm doorway and existing stair approach still require a circulation clearance review; the staircase has not been moved.','Drawing-room partitions removed; new 4 × 4 ft clear pooja room added at north-east. A front lining clears the front pillar projection. The sliding door is replaced by a 4 ft wide × 5 ft high window, 3 ft from the pooja outer wall, with a 2 ft sill above finished floor. Traced pillar P08 intersects its rear edge and remains visible; the opening is a design proposal requiring that conflict to be resolved.','Pillar positions traced from architectural solid symbols: 12 within the building on each occupied floor, plus the ground portico pillar. Sizes and exact coordinates are interpreted, not dimensioned structural data. Terrace items are projection markers only.','Ground floor revised per user instructions: guest toilet and powder room removed; guest bedroom rear-right, dining middle-left, living front-right; kitchen/dining wall removed.','Ground stair uses 6 straight lower rises, 3 turning winders and 9 return rises at 175 mm. The winders occupy the old landing and former powder-room area. Winder going, headroom, guards and structural support need detailed architectural resolution.','Revised guest bedroom is 4.025 × 3.495 m; kitchen is 3.400 × 3.495 m. These are design dimensions for the revision, not original drawing labels.','Dimension-led visual reconstruction from Autodesk Viewer, not a native DWG/BIM conversion.','Building footprint, plot edge lengths, front-left setback and level heights follow the read dimensions.','Internal wall junctions, window positions, balcony/frame offsets and stair tread division are interpreted from the visible plans.','Some side window bays are represented schematically where clear wall length is limited.','Neutral materials, furniture, boundary wall and gate are illustrative. Lift is a reserved space only.','Not a construction or fabrication model.'], 'materials':materials,'objects':objects,'rooms':rooms}
metadata['diningRevision']={'lift':{'overallSize':[1.524,1.524],'xInterval':[-1.524,0],'zInterval':[4.3348,5.8588],'P04FaceGap':.3048,'doorWidth':.9,'doorCentreZ':5.0968,'upperStops':'not detailed','vastuExceptionApproved':True},'glazing':{'zInterval':[5.8588,7.397],'overallWidth':1.5382,'height':2.95,'doors':'paired outward hinged','combinedOpening':1.4,'doorHeight':2.1},'table':{'centre':[2.4,5.7],'size':[1,1.85],'rotationDegrees':90},'circulation':{'clearWidthToTuckedChairs':1.245,'xInterval':[.15,1.395]}}
metadata['notes'].insert(0,'Revision 13: approved east-side external lift, maximum 5 x 5 ft overall (1524 mm square), 1 ft north of P04 north face. 900 mm proposed entrance into dining. Remaining 1538.2 mm bay is full-height glazing with paired outward-hinged glass doors, 1400 mm proposed combined opening and fixed transom. Table rotated 90 degrees and shifted west, leaving 1245 mm beside tucked chairs. Lift product, upper stops, pit and headroom are not detailed. East-side lift Vastu uncertainty explicitly approved; traditional beliefs are not scientifically established effects.')
metadata['notes']=[n.replace('Lift is a reserved space only.','Lift enclosure is a space-planning proposal; no lift product is selected.') for n in metadata['notes']]
metadata['drawingWindow'].update(gapFromPoojaOuterWallMetres=pooja_outer_rear-drawing_window_near_pooja,pillarConflict='Resolved: frame clear of P08 by 240.8 mm')
metadata['windowRevisionStatus']='P08 overlap resolved; original 4 x 5 ft window centered in clear bay'
metadata['pooja'].update(windowPlacement='Drawing window centered between P08 and pooja south screen',southScreen={'material':'light oak','slatWidth':.03,'height':2.95},eastVent={'width':.8,'height':.35,'sill':2.45,'centreZ':10.2974},cabinet={'wall':'east','size':[.35,.65,.9],'centre':[.325,10.2974],'floatingBaseAboveFloor':.2},westDoorStatus='Existing west entry retained and widened to full-side paired hinged doors',westDoors={'overallWidth':1.2192,'clearFrameOpening':1.1392,'leafWidth':pooja_leaf,'height':2.86,'swingDegrees':70,'directionUnchanged':True})
metadata['drawingRevision']={'furnitureRemoved':True,'partition':{'xInterval':[1.45,3.36],'centreZ':7.622,'height':2.4,'thickness':.08,'material':'light oak open slats','P08SideClearPassage':1.22},'vastuReview':'Light open screens, east light/ventilation and east-facing worship retained; existing west entrance direction retained, now with paired shutters.'}
metadata['notes'].insert(0,'Revision 14: drawing furniture removed; 4 x 5 ft east window relocated to clear P08, with 240.8 mm between pillar and frame. Light oak open partition separates dining/drawing with a 1220 mm passage beside P08. Pooja south wall replaced by spaced oak slats; 800 x 350 mm high east vent, sill 2450 mm, above a floating east-wall cabinet. Existing west entry retained, with wall replaced by full-side paired hinged doors; user clarified that the west entrance already existed.')
metadata['notes']=[n.replace('Traced pillar P08 intersects its rear edge and remains visible; the opening is a design proposal requiring that conflict to be resolved.','The original P08 clash was resolved in revision 14 by centering the window within the clear bay.') for n in metadata['notes']]
metadata['revision']='16-living-south-passage'
metadata['livingRevision']={'southWall':{'centreZ':6.047,'xInterval':[3.525,7.675],'thickness':.10},'tv':{'wall':'north','viewersFace':'north'},'sofa':{'sides':['south','west'],'xInterval':[5.325,7.675],'zInterval':[7.247,9.447]},'southPassage':{'clearWidth':1.15,'zInterval':[6.097,7.247],'xInterval':[3.525,7.675],'access':'garden door across south wall, around east end of sofa'},'gardenDoor':{'zInterval':[6.25,7.19],'clearWidth':.9,'swing':'outward','exteriorSteps':3},'westWindow':{'zInterval':[7.5,10.3774],'size':[2.8774,1.5],'sill':1.0,'northwestCornerOffset':.6096},'northWindow':False,'vastuExceptionsApproved':True}
metadata['notes'].insert(0,'Revision 16: south stair partition retained; north-wall TV and low cabinet face a south/west L sofa. A 1150 mm passage behind the north-facing sofa runs across the south wall from the garden door to the east end of the sofa. The east-facing return now sits against the west wall; 1150 mm clears the full door opening and frame. Combined west window is 2877.4 x 1500 mm, sill 1000 mm, north edge 609.6 mm from northwest inside corner. No north window. All existing pillars and stairs retained. User approved remaining traditional Vastu uncertainties; these are not scientifically established effects.')
metadata['revision']='17-Q01-stair-coordination'
metadata['groundStair']={'quotation':'Q01','status':'Conceptual pending site survey and structural engineering; not for fabrication','risers':20,'riserMetres':.1635,'totalRiseMetres':3.27,'lowerTreads':6,'connectorTreads':1,'upperTreads':10,'landings':2,'landingSize':[.9144,1],'surfaces':q01_surfaces,'posts':2,'anchoringZones':['A1','A2'],'ascent':'westward then clockwise','beamAlignmentX':7.375,'guestDoorLateralGap':.2306,'arrivalConnection':.2356,'northSouthOverruns':[.028,.078],'legacyFirstFloorLevelDifference':.12,'upperStairClearance':'Accepted per owner; reported landing separation 3048 mm, not measured soffit clearance','vastuReview':'Prior selected direction and stair zone preserved; traditional guidance, not scientifically established effects or universal certification'}
metadata['notes'].insert(0,'Revision 17: selected Q01 floating stair replaces ground winders: 20 x 163.5 mm rises, six lower treads, two 914.4 x 1000 mm landings, one connector and ten upper treads. Two conceptual MS posts and A1/A2 zones. All steel and clearances pending site survey and structural engineering. Zero nominal beam-line gap, 28/78 mm N-S overrun, door swing, pillar interfaces and base bearings remain unresolved. Q01 arrival +3270 above GF is 120 mm above legacy first floor; existing upper structure retained, not represented as reconciled. Living south passage stays 1150 mm. Westward / clockwise ascent and all approved Vastu exceptions preserved.')
metadata['revision']='18-exterior-wall-thickness'
metadata['exteriorWallRevision']={'standardThickness':.2032,'groundStairBackThickness':.1016,'fixedFace':'inside','stairBack':{'wall':'west exterior between P06 and P07 clear faces','zInterval':list(STAIR_BACK_Z),'insideX':W-.15,'outsideX':W-.15+.1016},'outerWallBounds':[-.0532,-.0532,W+.0532,D+.0532],'outerWallSize':[W+.1064,D+.1064],'outerWallFrontLeftSetback':front_at(PX-.0532)-(PZ+D+.0532),'terraceParapetThickness':.2032,'structureStatus':'Existing slabs, beams and pillars retained; outward masonry support and facade junctions require site / structural coordination'}
metadata['notes'].insert(0,'Revision 18: all main exterior masonry on ground, first and second floors is 8 inches (203.2 mm); ground west wall between the clear faces of P06/P07, z=3.810–5.882 m, is 4 inches (101.6 mm). Terrace outer parapets are also 8 inches. Inside faces are fixed per owner: rooms, furniture, Q01 stair, internal partitions, pillar positions and the 1150 mm living passage are unchanged. Standard masonry grows 53.2 mm outward; the stair bay exterior retracts 48.4 mm. Window/door widths and heights retained. Existing slabs and structural supports are not resized; outward masonry bearing and facade junctions require coordination. Site compound walls and glazed lift enclosure are unchanged. Prior traditional Vastu direction and approved exceptions retained; this is not scientific validation or structural certification.')
metadata['revision']='19-ground-stair-first-floor-arrival'
metadata['levels']=[.6,3.87,7.02,10.17]
metadata['groundStair'].update(legacyFirstFloorLevelDifference=0,arrivalConnected=True,firstFloorFinishedLevel=3.87,receivingSurface={'xInterval':[2.425,3.425],'zInterval':[5.025,6.025]},stairBackWindowRemoved=True)
metadata['levelRevision']={'groundToFirst':3.27,'upperStoreyRise':3.15,'upperStackShift':.12,'basis':'Owner confirmed Q01 20 x 163.5 mm; upper storeys translated to retain existing upper flights'}
metadata['notes']=[n.replace('Q01 arrival +3270 above GF is 120 mm above legacy first floor; existing upper structure retained, not represented as reconciled.','Revision 19 supersedes the earlier level mismatch: first floor corrected to +3270 above GF; upper stack translated 120 mm.') for n in metadata['notes']]
metadata['notes'].insert(0,'Revision 19: west stair-back window removed and 4-inch masonry closed. Q01 remains 20 equal 163.5 mm rises to first-floor FFL +3.870 m site datum (+3270 mm above GF). Arrival strip and receiving surface connect at the same level; A2 transfer steel remains conceptual. Upper storeys translate +120 mm, retaining their 3150 mm rise and existing stairs. Ground walls and columns extend at their tops to meet the corrected storey. Plan geometry, fixed inside wall faces, living passage and approved Vastu directions/exceptions are unchanged. Steel, guards, support capacities and remaining clearance warnings require site survey and structural engineering; no fabrication approval implied.')
metadata['revision']='20-lounge-first-floor'
metadata['loungeFirstFloorRevision']={'status':'Complete; requested sofa and swing exceptions approved','liftDoor':{'width':.9,'centreZ':5.0968},'eastWindow':{'zInterval':[5.877,7.377],'size':[1.5,1.2],'sill':.9,'P08FrameClearance':0},'tv':{'wall':'south','xInterval':[.365,2.165]},'P08P09PartitionRemoved':True,'bedroom1SlidingOpeningClosed':True}
metadata['loungeFirstFloorRevision'].update(sofa={'size':[2.15,.8],'centreLocal':[1.555,5.65],'backDirection':'east toward relocated window','facing':'west','eastPassage':1.0},swing={'platformSize':[1.8288,.9144],'xInterval':[swing_x0,swing_x1],'centreZ':swing_z,'gapFromP08WestFace':.6096,'seatTopAboveFFL':.9144,'seatTopSiteDatum':3.87+.9144,'beamLine':'P08 to P09','supportStatus':'Indicative beam and suspension; structural sizing and swing travel require verification'},vastuExceptionsApproved=['east-backed lounge sofa','swing directly below P08-P09 beam'])
metadata['diningRevision']['lift']['upperStops']='First-floor Lounge 1 landing door added; second-floor stop not detailed'
metadata['notes'].insert(0,'Revision 20: Lounge 1 lift entrance added at the existing shaft; 1500 x 1200 mm east window moved beside P08. South-wall TV and 1800 mm console installed between P04 and master door. P08-P09 partition and door removed, and Bedroom 1 sliding opening closed with masonry. Existing 2150 mm sofa rotated with back east toward window, leaving 1000 mm east-side access to the lift. Swing platform is 1828.8 x 914.4 mm, its east edge 609.6 mm from P08 west face, with its top 914.4 mm above first-floor FFL. Support beam, anchors and suspension are conceptual, not structurally sized; moving swing clearance requires verification. Owner explicitly approved east-backed sofa and under-beam swing as traditional Vastu exceptions; these beliefs are not scientifically established effects.')
metadata['revision']='21-lounge-facing-armchairs'
metadata['loungeFirstFloorRevision']['status']='Complete; sofa replaced by facing single armchairs'
metadata['loungeFirstFloorRevision']['sofa']={'removed':True}
metadata['loungeFirstFloorRevision']['armchairs']={'size':[.8,.9],'centreZ':lounge_chair_z,'east':{'centreX':lounge_east_x,'facing':'west','backWallX':.15,'wallGap':0,'gapNorthOfLiftEnclosure':6.095-5.8588},'west':{'centreX':lounge_west_x,'facing':'east','backEdgeX':lounge_west_x+.4,'walkingSpaceBehind':4.775-(lounge_west_x+.4),'walkingSpaceMeasuredTo':'east face of Bedroom 1 toilet partition','southEdgeAtContinuousSlabZ':6.095}}
metadata['loungeFirstFloorRevision']['table']={'centreLocal':[lounge_table_x,lounge_chair_z],'size':[.8,.6],'topAboveFFL':.42,'alignment':'centred between facing chairs and on swing centreline','chairFrontGapEach':.4044,'stationarySwingPlatformGap':swing_z-.4572-(lounge_chair_z+.3)}
metadata['loungeFirstFloorRevision']['vastuReview']='Smaller east guest chair retains the approved east-backed seating direction; west chair faces east. Prior swing exception retained. Traditional guidance, not scientifically established effects.'
metadata['notes'].insert(0,'Revision 21: Lounge 1 sofa and old table removed. Two 800 mm deep x 900 mm wide single armchairs face each other; east chair back is flush with the east inside wall, 236.2 mm north of the lift enclosure. West chair leaves 1416.2 mm behind it to the toilet partition east face; both chairs start north of the stair opening at z=6.095. The 800 x 600 mm coffee table is centred between chairs, aligned with the swing centreline, with 404.4 mm to each chair front. Swing geometry remains unchanged; its moving clearance and structural support remain unverified. Smaller east-side guest seating retains the approved directional exception; west chair faces east. Traditional Vastu guidance is not scientific validation.')
metadata['revision']='22-upper-sitout-east-windows'
metadata['upperSitoutWindows']={'floors':[1,2],'copiedFrom':'Ground-floor Drawing window north of P08','wall':'east','zInterval':[drawing_window_start,drawing_window_near_pooja],'size':[drawing_window_width,drawing_window_height],'sillAboveFFL':drawing_window_sill,'vastuReview':'East daylight opening matches the previously reviewed ground-floor placement; no new directional conflict identified. Traditional guidance, not scientific certification.'}
metadata['notes'].insert(0,'Revision 22: copied the ground-floor east Drawing window north of P08 to the first- and second-floor sit-outs, using the same wall position, 1219.2 x 1524 mm opening and 609.6 mm sill above each finished floor. Existing ground-floor window, lounge windows and pillars retained. East-window direction follows the earlier traditional Vastu review; no new exception identified.')
metadata['revision']='23-upper-sitout-window-resize'
metadata['upperSitoutWindows'].update(copiedFrom='Ground-floor position originally; dimensions now reference Lounge 1',zInterval=[sitout_window_start,sitout_window_start+sitout_window_width],size=[sitout_window_width,sitout_window_height],sillAboveFFL=sitout_window_sill,widthReference='Lounge 1 width 1500 mm + 609.6 mm (2 ft)',fixedEdge='south edge retained; widening northwards avoids P08',P08FrameClearance=sitout_window_start-.02-(7.622+.225))
metadata['notes'].insert(0,'Revision 23: first- and second-floor sit-out east windows now match Lounge 1 height (1200 mm) and sill (900 mm above each finished floor). Width is Lounge 1 width plus 2 ft: 1500 + 609.6 = 2109.6 mm. South edges stay at z=8107.8 mm and north edges extend to z=10217.4 mm; frames retain 240.8 mm clearance north of P08. Ground-floor source window and Lounge 1 window are unchanged. Larger east openings retain the previously reviewed traditional direction; no new Vastu exception identified. Traditional guidance is not scientific certification.')
metadata['revision']='24-master-bedroom'
metadata['masterBedroomRevision']={'bed':{'eastEdge':4.465,'centreX':master_bed_x,'size':[1.8,2.],'head':'south wall with P02 recess'},'southWindow':{'xInterval':[3.05,4.465],'size':[1.415,1.2],'sill':.9,'frame':'jambs fitted within full bathroom-to-P02 gap'},'westWindow':{'zInterval':[1.645,3.145],'size':[1.5,1.2],'sill':.9,'frameClearanceToPlannedNorthCupboards':.18},'southwestCupboards':{'startX':master_cupboard_start,'bedWestGap':.4572,'depth':.6,'height':2.4,'westEndZ':1.605,'windowFrameGap':.02},'tv':{'approvalStatus':'approved' if MASTER_TV_APPROVED else 'pending master-bedroom Vastu exception approval','built':MASTER_TV_APPROVED,'wall':'north','centreX':master_bed_x,'consoleSize':[1.6,.4,.3]},'northCupboards':{'built':MASTER_TV_APPROVED,'xInterval':[6.165,7.595],'size':[1.43,2.4,.3]}}
metadata['notes'].insert(0,'Revision 24: master bedroom bed east edge aligns with P02 east face x=4465 mm. South-wall headboard recessed around P02. South window fills 1415 mm bathroom-to-pillar gap; west window moves north to z=1645–3145 mm. Windows retain 1200 mm height and 900 mm sill. Southwest cupboards start 457.2 mm (1.5 ft) west of bed and wrap P03, stopping 20 mm before west-window frame. Bed head-south and southwest storage follow reviewed traditional guidance. North-wall TV facing bed and adjoining cupboards remain pending explicit Vastu approval for this bedroom.' if not MASTER_TV_APPROVED else 'Revision 24: master bed and TV centred at x=5365 mm; bed east edge aligns to P02 east face, with south-wall recessed headboard. South window fills bathroom-to-P02 gap; west window shifted toward P06. Southwest cupboards start 1.5 ft west of bed, north cupboards fill between TV and P06. North-wall TV and adjoining storage explicitly approved as master-bedroom Vastu exceptions. Traditional guidance, not scientifically established effects.')
metadata['northParkingRevision27']=parking27
metadata['exteriorRevision26']=exterior26
metadata['exteriorRevision25']=exterior25
metadata['pillars']['groundPorticoPillar']=False
metadata['notes'].insert(0,'Revision 25: P13 removed; open northeast deck with 3 ft planting strips, low solid edging and open guards. South deck is 5 ft deep; west deck uses available plot width. Conceptual MS/terracotta canopy covers south and west. South wall is 5 ft high with utility-aligned backyard access. New Vastu treatments and canopy exception approved. West wall runs south–north from inside plot southwest corner, parallel to east boundary, ending beyond living door. Its top is 3 ft above deck, continuous over the rear yard. Engineering required before construction.')
metadata['notes'].insert(0,'Revision 26: east plot boundary added; deck and utility bases filled solid; old entrance steps replaced by an exterior landing and north steps. New 750 mm southward garden steps beside lift. Southwest canopy removed up to guest doorway; remaining western roof encloses an 8 ft bathroom and compact powder room with 101.6 mm panels. Guest west door accesses bathroom; powder north sliding door is beside living entrance. Living leaf rehung at north jamb to clear approach. New bathroom zone and east-facing powder WC Vastu exceptions explicitly approved. Engineering and wet-area detailing remain required.')
metadata['notes'].insert(0,'Revision 27: old north boundary railing/gate and overlapping boundary wall removed. Low 600 mm solid north wall with 1.2 m pedestrian gate exactly aligned to main entrance and an 8.1 m folding vehicle gate west of it. Three 2.660 x 4.500 m compact-car bays sit at plot edge, north-facing and staggered to preserve the pedestrian path. Attached lightweight steel canopy covers parking and vehicle gate; northeast deck remains open. Shoe provision near entrance and EV/cycle apron beyond NW corner. Actual middle-bay rear gap is 646 mm; owner prioritised three compact cars with utility space where available. Attached gate-covering canopy Vastu exception approved. Gate travel, vehicle manoeuvring and canopy engineering remain conceptual.')
# Revision 28 final metadata.
metadata['revision']='31-terrace-ss-grill'
metadata['boundaryRevision28']={'status':'implemented','southPlotWallHeight':3.048,'westPlotWallHeight':3.048,'heightDatum':'site ground Y=0','r25WestWallHeightAboveDeck':.3048,'r25WestWallTop':deck_top+FT}
metadata['terraceRevision28']=terrace28
metadata['diningRevision']['lift']['upperStops']='First-floor Lounge 1 and terrace landing doors shown; second-floor stop not detailed'
metadata['notes'].insert(0,'Revision 28: south/west plot walls 10 ft above site ground; R25 west divider 1 ft above deck. Lift extended to terrace. Terracotta tiled canopy supported at P01/P02/P03/P04/P05/P06/P08/P09; stair headroom supported conceptually at P05/P06/P07. Owner chose BOTH roofs falling north, and lower east screen: 3 ft solid + 3 ft open clay blocks. South/west screens 3 ft solid + 6 ft clay blocks; stairwell enclosure/shared south wall 6 ft solid + 3 ft clay blocks. Breezeblock holes remain open. Roof framing, cantilevers, high screens and lift overhead are conceptual and require engineering. Traditional Vastu guidance is not scientific certification.')
metadata['notes']=[n.replace('Terrace items are projection markers only.','R28 extends nine traced pillars to support conceptual terrace roofs.') for n in metadata['notes']]
metadata['notes'].insert(0,'Revision 29: P04-P05 terrace partition, passage lintel and transom removed. Existing support pillars and roof beam retained. East P01-P04 is now 3 ft solid parapet plus 6 ft open breeze blocks (9 ft total), with explicit owner approval of the traditional Vastu exception.')
metadata['stairWestRevision30']=stairwest30
metadata['notes'].insert(0,'Revision 30: removed 1150 x 2350 mm terrace slab strip west of stair opening. Removed former inset west headroom wall and extended north enclosure to exterior. Added conceptual 300 x 300 mm P06-P07 beam with top at terrace slab level, 10.170 m. West windows aligned at z=4.246–5.446 m: each 1200 x 1200 mm, lower sill 8.570 m and upper sill 11.170 m. West headroom is solid masonry around window to sloping roof; no west breeze blocks remain. Modest west openings in heavier wall reviewed against traditional Vastu guidance; no new exception identified. Structural design and fall protection remain unverified.')
metadata['terraceGrillRevision31']={'heightAboveParapet':.9144,'parapetHeight':.6,'totalHeightAboveTerrace':1.5144,'material':'stainless steel','runs':grill31,'design':'vertical bars with top and bottom rails; 40 mm conceptual posts','vastuReview':'Open grill retains the lighter north/east treatment; no new conflict identified. Traditional guidance, not scientific certification.'}
metadata['notes'].insert(0,'Revision 31: 3 ft (914.4 mm) open stainless-steel grill added above remaining 600 mm terrace parapets; total height 1514.4 mm above terrace. Grill follows north and remaining east/west parapets, stops at support columns, and preserves lift doorway. Tall screens, headroom and exposed stair opening unchanged. Grill members and anchors are conceptual.')
metadata['notes'].insert(0,'Revision 32: parking reduced to two compact cars by removing the westernmost bay. Vehicle gate reduced from 8.1 to 5.4 m along the north boundary, with four folding leaves; canopy, gate pier, downpipe and paved parking west edges brought inward by one 2.660 m bay. East bay positions, pedestrian entrance alignment and existing utility apron retained. Existing Vastu approvals apply; no new directional exception identified.')
metadata['revision']='33-northeast-deck-north-extension'
metadata['northeastDeckRevision33']={'northEdge':'inside face of north plot wall','eastBorder':'retained','eastPlantingClearWidth':3*FT,'northPlantingRemoved':True,'deckTop':deck_top,'openToSky':True,'vastuReview':'Retains previously reviewed open northeast treatment; no new exception identified. Traditional guidance, not scientifically established effects.'}
metadata['notes'].insert(0,'Revision 33: northeast deck extended north to the inner face of the plot boundary; north planting removed. East deck alignment, planting and boundary wall retained. North open guard moved to the new edge, side guards connected, deck remains uncovered at its existing level.')
metadata['revision']='34-kota-stone-terrace'
metadata['terraceFinishRevision34']={'material':'Kota stone','colour':'muted grey-green with natural tonal variation','nominalTileSize':[.6,.6],'jointWidth':.003,'tilePieces':kota_count34,'scope':'all retained terrace floor slabs including covered areas; excludes stair void and removed west strip','representation':'1 mm visual overlay; existing FFL and structural slabs retained; bedding, waterproofing and floor drainage to be detailed','vastuReview':'Surface finish retains existing layout and approved directional treatments; no new exception identified. Traditional guidance is not scientific validation.'}
metadata['notes'].insert(0,'Revision 34: grey-green Kota stone terrace floor finish, nominal 600 x 600 mm tiles with 3 mm joints and subtle tonal variation. Covers retained terrace slabs only, preserving open stairs and removed west strip. Finish shown as a 1 mm visual overlay without changing established levels; construction build-up and drainage are not specified.')
metadata['revision']='35-first-floor-bedroom-1'
metadata['bedroom1Revision35']={'status':'superseded by revision 37; prior head-west approval retained in project history'}
metadata['notes'].insert(0,'Revision 35: Bedroom 1 north glazing replaced with masonry and 4 × 5 ft northeast window. West windows replaced by one 2 × 5 ft northwest window. Both sills 900 mm. Head-west bed against west wall, south cupboards 2 ft deep with sliding fronts, 2.75 ft entrance beside P09, bathroom south wall extended toward Lounge 1 and bathroom door shifted north. Head-west traditional Vastu uncertainty explicitly approved; no scientifically established directional effect claimed. South cupboard unit is 690 mm wide to remain accessible east of the bed; 645.4 mm remains between headboard south edge and south wall. Existing stair/slab-edge relationship retained, pending detailed structural coordination.')
metadata['revision']='35-straight-uniform-p05-p06-terrace-wall'
metadata['terraceWallRevision35']={'localXInterval':[3.425,7.825],'localZ':3.745,'length':4.4,'solidHeight':6*FT,'breezeBlockHeight':3*FT,'heightExcludingCoping':9*FT,'copingHeight':.06,'solidThickness':.2032,'breezeBlockThickness':.15,'alignment':'single straight east-west line intersecting retained P05 and P06 footprints','vastuReview':'Restores previously approved 6 ft solid plus 3 ft open shared stair/south-bay wall; no new exception.'}
metadata['notes'].insert(0,'Revision 35: P05-P06 terrace wall straightened along local z=3.745 m over a 4.400 m modeled run. Uniform 1828.8 mm solid masonry plus 914.4 mm open terracotta blocks, with 60 mm coping; solid thickness 203.2 mm, block thickness 150 mm. Removes the angled 1150 mm end segment and its reversed 3 ft solid / 6 ft open proportions. Pillars, roof, stairs and slab openings retained.')
metadata['revision']='36-terrace-solar-mokila'
metadata['solarRevision36']={'location':'Mokila, Telangana','approxLatitude':17.4,'azimuthDegrees':180,'tiltDegrees':17,'panelCount':len(solar36),'panels':solar36,'rowPitch':2.0,'moduleRating':'not selected; no kWp or generation claim','scope':'south and east-return terrace canopies; headroom and parking roofs unchanged','roofRetained':True,'vastuExceptionApproved':True,'limitations':'Latitude-based starting orientation; annual-yield optimisation and external shading not simulated. Racks, wind loads, roof penetrations, frame attachments, wiring and maintenance access require detailed engineering.'}
metadata['notes'].insert(0,'Revision 36: twelve conceptual landscape solar modules on south/east-return terrace canopies, facing true south at 17 degrees for Mokila. Two spaced rows per canopy; north edges raised on racks above retained north-falling terracotta roof. User explicitly approved the new traditional Vastu uncertainty. Open northeast terrace, headroom roof and parking canopy retained. Module ratings and energy yield not specified; rack engineering and shading validation pending.')
metadata['revision']='37-bedroom-1-south-bed-west-cupboards'
metadata['bedroom1Revision37']={'status':'implemented; shared-bathroom-wall headboard exception explicitly approved','westWindow':{'size':[.9144,1.524],'sill':.9,'zInterval':[9.8426,10.757]},'northWindow':{'size':[1.524,1.524],'sill':.9,'xInterval':[3.85,5.374]},'bathroomNorthWall':{'z':7.512,'xInterval':[4.5044,7.675],'eastPassageClear':.9144,'passageMeasuredFrom':'P09 west face x=3.590'},'bed':{'head':'south','centre':[b36_x,b36_z],'size':[1.8,2.0],'westEdge':b36_west,'headboardSouthFace':7.562},'cupboards':{'depth':.6096,'height':2.4,'zInterval':[b36_c0,b36_c1],'frontX':b36_front,'clearAisle':.4572,'doors':'sliding; recessed pulls'},'studyUnits':[{'window':'north','size':[1.2192,.5],'chairFacing':'north'},{'window':'west','size':[1.,.45],'chairFacing':'north; desk side-on to west window'}],'vastuReview':'Head-south, west storage and north-facing study seats align with reviewed traditional guidance. Headboard shares bathroom wall: specific exception explicitly approved by user. Belief-based guidance, not scientifically established effects.'}
metadata['notes'].insert(0,'Revision 37: west window widened to 3 ft; bathroom north wall extended east leaving 3 ft passage beside P09. Bed rotated head south against shared bathroom wall, 1.5 ft east of 2 ft deep west cupboards extending to window. Two study units with north-facing chairs. Shared bathroom-wall headboard Vastu exception explicitly approved by user.')
metadata['revision']='38-bedroom-1-north-study-entry-storage'
metadata['bedroom1Revision38']={'northwestStudy':{'centre':[6.855,10.762],'size':[1.,.45],'northEdge':10.987,'P12EastFace':7.375,'pillarGap':.02,'chairCentre':[6.855,10.337],'facing':'north'},'entryCupboards':{'xInterval':[3.525,4.775],'zInterval':[6.047,6.347],'size':[1.25,2.4,.3],'doors':'sliding with recessed pulls','gapToBedroomDoorOpening':.1018,'gapToBathroomDoorOpening':.315,'clearNorthPassage':.9144},'vastuReview':'North-facing study and south-wall storage retain reviewed traditional guidance; no new exception identified. Prior shared bathroom-wall headboard approval retained.'}
metadata['bedroom1Revision37']['studyUnits'][1].update(location='north wall east of P12',chairFacing='north',window='northwest corner')
metadata['notes'].insert(0,'Revision 38: northwest study desk moved flush to north wall, 20 mm east of P12, retaining its north-facing chair. New 1250 mm wide × 300 mm deep × 2400 mm high cupboards occupy the entrance vestibule south wall. Sliding fronts and recessed pulls remain 101.8 mm south of bedroom doorway and 315 mm south of bathroom doorway; 914.4 mm north passage retained. Traditional guidance review identified no new exception; prior approvals remain.')
metadata['revision']='39-master-bedroom-walk-in-dressing'
metadata['masterDressingRevision39']={'status':'implemented; Vastu exceptions explicitly approved','mainCupboard':{'xInterval':[.23,2.25],'zInterval':[3.0354,3.645],'depth':.6096,'height':2.4},'smallCupboard':{'xInterval':[.23,1.2],'zInterval':[1.975,2.4258],'depth':.4508,'height':2.4},'clearAisle':.6096,'cupboardDoors':'sliding; recessed pulls contained within footprints','makeupDesk':{'xInterval':[2.05,2.95],'zInterval':[1.975,2.425],'height':.75},'mirror':{'width':.65,'height':.85,'wall':'south; west of bathroom doorway'},'vastuExceptionsApproved':['north/east dressing alcove cupboards','south-wall makeup mirror'],'limits':'Traditional beliefs, not scientifically established directional effects. Compact 2 ft aisle; stool occupies circulation when pulled out.'}
metadata['notes'].insert(0,'Revision 39: master dressing alcove fitted with 2020 × 609.6 × 2400 mm north cupboards opposite bathroom, 970 × 450.8 × 2400 mm smaller cupboards east of bathroom door and exactly 609.6 mm clear between fronts. Sliding shutters with recessed pulls. West of door: 900 × 450 mm makeup desk, 750 mm high, 650 × 850 mm mirror and tucked stool. New traditional Vastu exceptions explicitly approved. Existing bed, TV and storage retained.')
metadata['revision']='40-second-floor-matching-first-floor'
metadata['secondFloorRevision40']={'sourceFloor':1,'targetFloor':2,'verticalOffset':3.15,'furnishings':copy40,'homeTheatre':'Existing one-room layout, interior partitions, entrances, screen and seating retained; exterior walls and north/west windows copied from first-floor Bedroom 1. No bedroom furniture or bathroom added.','lounge':'Facing chairs, centered table, south TV, swing and conceptual support copied; lounge/sit-out partition removed; lift landing and relocated east window copied.','stairs':'R30 aligned west stair window retained','vastuReview':'Same plan directions and previously approved master-bedroom, dressing and lounge exceptions carried forward by owner request to copy. No new directional exception identified. Traditional guidance is not scientifically established effects or certification.'}
metadata['diningRevision']['lift']['upperStops']='First-floor Lounge 1, second-floor Lounge 2 and terrace landing doors shown'
metadata['notes'].insert(0,'Revision 40: first-floor master bedroom/dressing and lounge copied to second floor at +3150 mm, including lift landing, swing and support. Exterior walls/windows match first floor; theater stays one room with existing interior walls, entrances and furniture. R30 aligned stair window retained. Existing approved traditional Vastu exceptions carried forward. Swing and support remain conceptual, requiring structural engineering.')
# Revision 41 supersedes terrace roof/screen layout and solar placement.
metadata['revision']='41-terrace-canopy-south-fall'
review41='Owner explicitly approved the southward roof fall and heavier northern canopy/screens with the southern bay open. Existing east screen and solar exceptions retained. Traditional guidance, not scientifically established effects or certification.'
terrace28.update(status='R41 revised canopy and perimeter screens implemented',roofFall='south for canopy and stair headroom',vastuReview=review41)
terrace28['southWestScreens']={'status':'superseded by R41 perimeter swap'}
metadata['terraceGrillRevision31']['vastuReview']=review41
metadata['solarRevision36'].update(scope='R41 middle-east and northwest terrace canopy; four and eight modules respectively',rowPitch=1.13,roofRetained=False)
metadata['terraceRevision41']={'status':'implemented','canopyPillars':canopy_pillars28,'openPillars':['P01','P02','P03','P10'],'roofPatches':roof_patches28,'roofFall':'south','roofPitchRisePerRun':.16,'roofAngleDegrees':math.degrees(math.atan(.16)),'roofSouthHeightAboveTerrace':3.30,'roofSouthZ':3.335,'solarTiltDegrees':17,'solarPanelCount':len(solar36),'screenHeight':9*FT,'grillHeightAboveParapet':3*FT,'parapetHeight':.6,'liftDoorRetained':True,'vastuExceptionsApproved':['southward roof fall','heavier north canopy and screens with open southern bay'],'vastuReview':review41,'limitations':'Conceptual framing, screen supports, gutter/downpipe connections, solar row shading and maintenance access require engineering; roof direction matches panels, while roof retains 16 percent pitch and panels retain 17 degree tilt.'}
metadata['notes'].insert(0,'Revision 41: canopy now covers P04/P05/P06/P07/P08/P09/P11/P12; P01/P02/P03 and northeast P10 are open. Connected roof and stair headroom fall SOUTH at 16 percent; solar modules remain south-facing at 17 degrees, relocated four over middle-east and eight over northwest roof. Tall terracotta screens replace northwestern grills; southern screens become low parapets with 3 ft SS grill. Lift door, stair openings, west stair window and Kota finish preserved. New directional traditional Vastu exceptions explicitly approved. Framing and solar access/shading remain conceptual.')
# R42: latest owner correction keeps canopy to P09, removes P11/P12 extension.
metadata['revision']='42-terrace-canopy-middle-and-southwest'
review42='Coverage moves back south/west; northeast and far north stay open. Previously approved southward roof fall and eastern treatment retained; no new traditional Vastu exception identified. Traditional guidance is not scientifically established effects or certification.'
terrace28.update(status='R42 southwest bay added, north canopy shortened to P09',vastuReview=review42)
metadata['terraceGrillRevision31']['vastuReview']=review42
metadata['solarRevision36'].update(scope='R42 middle canopy around P05/P06/P07/P08/P09; three rows of four modules, none on new southern bay',rowPitch=1.5)
metadata['terraceRevision41']['status']='superseded in footprint/screens/solar placement by R42; southward slope approval retained'
metadata['terraceRevision42']={'status':'implemented','canopyPillars':canopy_pillars28,'openPillars':['P01','P10','P11','P12'],'roofPatches':roof_patches28,'northwestExtent':'to P09 line with eave overhang; no extension to P11/P12','roofFall':'south','roofPitchRisePerRun':.16,'roofSouthHeightAboveTerrace':3.30,'roofSouthZ':-.25,'solarZone':solar_zones42,'solarPanelCount':len(solar36),'solarTiltDegrees':17,'solarRowPitch':1.5,'vastuReview':review42,'limitations':'Conceptual roof height raised 573.6 mm to keep original southward pitch and clear screens at the added south eave. P09-to-west eave framing, all supports, solar shading/access and drainage require engineering.'}
metadata['notes'].insert(0,'Revision 42: canopy added over P02/P03/P05/P06 and removed beyond P09 toward P11/P12; canopy retained to P09 on northwest side. Southeast P01 remains open, as do P10/P11/P12. Roof retains southward 16 percent slope, raised 573.6 mm to clear the new south screens. Twelve south-facing 17-degree solar modules arranged in three rows of four over the middle P05-P09 area, none on the added southern bay. Terracotta screens follow covered perimeter, SS grills enclose reopened north/west edges. Existing slope approval retained; no new traditional Vastu exception identified.')
# R43 current stair-window schedule supersedes R30 window sizes/positions.
metadata['revision']='43-four-beam-separated-stair-windows'
metadata['stairWindowRevision43']={'status':'implemented','wall':'west P06-P07 stair bay','windowWidth':window_width43,'maximumWindowHeight':window_max_height43,'windowZInterval':[window_z43,window_z43+window_width43],'beamTops':beam_tops43,'beamDepth':beam_depth43,'beamWidth':.300,'beamDepthStatus':'owner accepted 300 mm provisionally','windows':windows43,'minimumBeamSeparation':.100,'removedSecondFloorStrip':{'xInterval':[6.675,7.825],'zInterval':[3.745,6.095],'reason':'owner clarified no crossing slab or beam at +7.020 m in this west bay'},'topBeam':'terrace slab level +10.170 m','vastuExceptionApproved':True,'vastuReview':'Owner explicitly approved increased west glazing, with all windows capped at 6 ft high. Traditional guidance is not scientifically established effects or certification.','limitations':'Beam envelopes, structural support after correcting the slab strip, glazing frames, lintels and guarding require detailed design; not construction dimensions.'}
metadata['stairWestRevision30']['windows']={'status':'superseded by stairWindowRevision43'}
metadata['stairWestRevision30']['beam'].update(status='R43 terrace beam uses the same 300 mm depth at the west wall; provisional envelope')
metadata['terraceRevision28']['stairwellWalls']['west']='R43 solid west wall with 4 ft x 6 ft maximum opening; existing sloping closure retained'
metadata['notes'].insert(0,'Revision 43: four aligned 4 ft wide west stair windows between P06/P07, maximum 6 ft high. Bottom-to-top heights 1075/1828.8/1075/1828.8 mm. Four provisional 300 mm-deep beams at +3.870/+5.445/+8.595/+10.170 m; owner clarified top beam is terrace level and no crossing slab at +7.020 m in this bay. Incorrect second-floor west strip removed; all stair flights and landings retained. Larger west-glazing traditional Vastu exception explicitly approved. R42 canopy/solar unchanged. Structure, frames and guarding remain conceptual.')
# R44: center existing window sizes in their available vertical beam gaps.
metadata['revision']='44-centered-stair-windows'
metadata['stairWindowRevision43']['positioning']='R44: vertically centered between beam faces; top window centered below lowest roof-beam underside across its width; horizontally centered between pillar faces'
metadata['stairWindowRevision44']={'status':'implemented','windows':windows43,'horizontalCentreLocalZ':4.846,'topLimit':'south/lower roof beam underside at window south edge','sizesUnchanged':True,'vastuReview':'Only positioning within the already approved west openings changes; existing exception retained, no new directional exception identified.'}
metadata['notes'].insert(0,'Revision 44: stair windows vertically centered in clear beam gaps; top window centered between terrace beam and lowest sloping roof-beam underside across its width. Four-foot widths and heights 1075/1828.8/1075/1828.8 mm retained, with horizontal centre unchanged between P06/P07 faces. Existing west-glazing Vastu exception retained.')
metadata['pooja']['westDoors'].update(overallWidth=pooja_door_span, clearFrameOpening=pooja_door_span-.08,
    leafWidth=pooja_leaf, northJambSetback=.0816)
metadata['notes'].insert(0,'18 November 2026: added a 609.6 x 1371.6 mm window east of the main door. Sill 914.4 mm and head 2286 mm above ground FFL, 228.6 mm finished gap to the main door. Pooja lining cut through the aperture; north pooja jamb set 81.6 mm south and paired leaves reduced to fit.')
metadata['mainEntranceRevision45']={'door':{'xInterval':[main_door_start45,main_door_end],'width':main_door_width45,'height':main_door_height45,'P11OpeningGap':.2286},'window':{'status':'implemented 18 November 2026','name':'Entrance east window',
'xInterval':[entrance_window_start,entrance_window_start+entrance_window_width],
'width':entrance_window_width,'sillAboveFFL':entrance_window_sill,'headAboveFFL':entrance_window_head,
'height':entrance_window_head-entrance_window_sill,'finishedGapToMainDoor':entrance_window_gap},'pedestrianGateShiftEast':.1936}
metadata['notes'].insert(0,'Ground main entrance moved 193.6 mm east to set the west opening edge 228.6 mm from P11. R45 entry casement removed.')
# R46: exterior window shades, grouped only on the same facade and head level.
chajja_windows46=[]
for o in objects:
 if o.get('kind')!='opening' or o.get('mat')!='glass' or 's' not in o:continue
 if 'door' in o['name'].lower() or 'transom' in o['name'].lower():continue
 x,y,z=o['p'];sx,sy,sz=o['s'];x-=PX;z-=PZ
 side='east' if abs(x-.0484)<.001 and sx<.1 else 'west' if abs(x-(W-.0484))<.001 and sx<.1 else 'south' if abs(z-.0484)<.001 and sz<.1 else None
 if side is None:continue
 along,width=(x,sx) if side=='south' else (z,sz)
 chajja_windows46.append(dict(name=o['name'],floor=o['floor'],side=side,start=along-width/2,end=along+width/2,head=y+sy/2))
# Include the open pooja ventilator, whose pane was replaced by louvres.
chajja_windows46.append(dict(name='Pooja east vent',floor=0,side='east',start=9.8974,end=10.6974,head=3.4))
chajja_groups46=[]
for w in sorted(chajja_windows46,key=lambda w:(w['floor'],w['side'],w['head'],w['start'])):
 matches=[g for g in chajja_groups46 if g['floor']==w['floor'] and g['side']==w['side'] and abs(g['head']-w['head'])<.05 and (0<=w['start']-g['end']<=.8 or (w['name'].startswith('Sit-out east window') and any(n.startswith('Lounge ') for n in g['windows'])))]
 if matches:
  g=matches[-1];g['end']=w['end'];g['head']=max(g['head'],w['head']);g['windows'].append(w['name'])
 else:chajja_groups46.append(dict(floor=w['floor'],side=w['side'],start=w['start'],end=w['end'],head=w['head'],windows=[w['name']]))
for i,g in enumerate(chajja_groups46,1):
 side=g['side'];projection=.6 if side=='east' else .75
 a,b=g['start']-.15,g['end']+.15
 # 100 mm clearance above the 45 mm head frame; constant 75 mm slab, 1:50 outward fall.
 underside=g['head']+.0225+.100
 face=-.0532 if side in ['east','south'] else W+.0532
 direction=-1 if side in ['east','south'] else 1
 inner=face-direction*.03;outer=face+direction*projection
 footprint=[(a,inner),(b,inner),(b,outer),(a,outer)] if side=='south' else [(inner,a),(inner,b),(outer,b),(outer,a)]
 low=[underside,underside,underside-projection/50,underside-projection/50]
 vs=[[PX+x,low[k]+dy,PZ+z] for dy in [0,.075] for k,(x,z) in enumerate(footprint)]
 objects.append(dict(name=f'R46 {side.title()} chajja {i:02d}'+(' • continuous' if len(g['windows'])>1 else ''),vertices=vs,faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mat='white',floor=g['floor'],kind='chajja'))
 g.update(projection=projection,span=[a,b],undersideAtWall=underside,thickness=.075,outwardFall=projection/50)
metadata['revision']='46-window-chajjas'
metadata['chajjaRevision46']={'status':'implemented','eastExceptionApproved':True,'northExcluded':True,'groups':chajja_groups46,'windows':chajja_windows46,'vastuReview':'Owner explicitly approved the east/northeast shading uncertainty. Prior exceptions retained. Traditional guidance is not scientific certification.','limitations':'Conceptual cantilevers; structural attachment, reinforcement, waterproofing and drip grooves require detailed design.'}
metadata['notes'].insert(0,'Revision 46: window chajjas project 750 mm south/west and 600 mm east. North windows excluded. Upper east lounge/sit-out pairs share continuous shades. Small ventilators and four west stair windows included; east traditional Vastu exception explicitly approved.')
# R47: shade the complete dining door/transom bay, between lift and P08.
# End flush at the existing abutments rather than extending into the lift/pillar.
dining_shade47={'projection':.600,'thickness':.075,'span':[glass_start,glass_end],'undersideAtWall':3.650,'outwardFall':.012,'side':'east','floor':0,'eastExceptionApproved':True}
vs47=[[PX+x,3.650-drop+dy,PZ+z] for dy in [0,.075] for x,z,drop in [(-.0232,glass_start,0),(-.0232,glass_end,0),(-.6532,glass_end,.012),(-.6532,glass_start,.012)]]
objects.append(dict(name='R47 Dining glass door chajja',vertices=vs47,faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mat='white',floor=0,kind='chajja'))
metadata['revision']='47-dining-glass-door-chajja'
metadata['diningChajjaRevision47']=dining_shade47
metadata['notes'].insert(0,'Revision 47: 600 mm east-projecting chajja above dining glass door and transom, 1538.2 mm long between lift and P08. 75 mm thick, 1:50 outward fall; underside 100 mm above glazing head. Ends fitted to abutments, with no extension into lift. Existing east shading Vastu approval retained; no new exception identified. Structural anchorage, waterproofing and junction flashing require design.')
# R48: metal-faced PUF sandwich panels on the retained terrace roof planes.
materials.update(puf48=[.82,.84,.83,1],pufCore48=[.86,.82,.66,1],pufRib48=[.72,.75,.74,1])
objects[:]=[o for o in objects if not (o['kind']=='terrace-roof' and ('terracotta roof tile' in o['name'] or 'tile batten' in o['name']))]
for o in objects:
 if o['kind']=='terrace-roof' and 'fascia' in o['name']:o['mat']='puf48'
for title,xa,xb,za,zb in roof_patches28:
 count=math.ceil(xb-xa)
 for i in range(count):
  a=xa+(xb-xa)*i/count;b=xa+(xb-xa)*(i+1)/count;x=(a+b)/2
  for label,offset,depth,mat in [('PUF core',.014,.056,'pufCore48'),('metal top skin',.043,.002,'puf48'),('metal underside',-.015,.002,'puf48')]:
   member28('R48 '+title+' '+label,(x,roof28(za)+offset,za),(x,roof28(zb)+offset,zb),b-a-.002,depth,mat)
  for k in range(4):
   xx=a+(b-a)*(k+.5)/4
   member28('R48 '+title+' longitudinal panel rib',(xx,roof28(za)+.052,za),(xx,roof28(zb)+.052,zb),.025,.018,'pufRib48')
metadata['revision']='48-roof-and-exterior-finishes'
metadata['roofFinishRevision48']={'terrace':'Light grey metal-faced PUF sandwich roof panels, including stair headroom','nominalVisualThickness':.060,'panelThicknessStatus':'Illustrative, not a structural specification','retained':'R42 footprint, roof slope, solar panels and all primary supports','maintenance':'No walkability rating is assigned. Specify concentrated person-and-tools loads, verified spans, engineered solar fixings and a supported maintenance access system before construction.','vastuReview':'Lighter roof material with unchanged approved directional layout; no new directional exception identified.'}
metadata['notes'].insert(0,'Revision 48: terrace terracotta roof covering replaced with light-grey metal-faced PUF sandwich panels, including stair headroom. Existing canopy footprint, south fall, primary structure and twelve solar panels retained. 60 mm visual panel thickness is provisional, not a safe-walking rating; support spacing, fire performance, fasteners and maintenance access require product and structural design.')

# Exterior paint is a thin face finish; room-side wall materials stay intact.
materials.update(texturedWhite48=[.92,.915,.89,1])
painted48=[]
for o in list(objects):
 if 's' not in o or o.get('rot') or o.get('quat'):continue
 n=o['name'];x,y,z=o['p'];sx,sy,sz=o['s'];side=None
 if n in ['Rear wall']:side='south'
 elif n in ['Left side wall','Lift entrance wall']:side='east'
 elif n in ['Right side wall','West exterior south of stair bay','West exterior north of stair bay','West stair-back wall P06–P07','R43 West stair bay masonry']:side='west'
 if side:
  p=[x,y,z];size=[sx,sy,sz];idx=0 if side in ['east','west'] else 2
  p[idx]+=(-1 if side in ['east','south'] else 1)*(size[idx]/2+.0006);size[idx]=.001
  box('R48 Textured white '+side+' face • '+n,*p,*size,'texturedWhite48',o['floor'],'exterior-finish');painted48.append(n)
# White on remaining exposed rendered terrace masonry, preserving terracotta blocks.
for o in objects:
 if o['mat']=='wall' and (o['name'].startswith('R28 ') or o['name'].startswith('R30 Solid west')):o['mat']='texturedWhite48'
metadata['roofFinishRevision48']['otherElevations']='Textured warm-white exterior finish; interior wall finishes retained'

# R48 approved reference palette: warm stone-grey fields, white borders, charcoal accents.
materials.update(frontGrey48=[.49,.465,.45,1],frontCharcoal48=[.18,.175,.18,1],parkingClay48=[.64,.285,.155,1],parkingClayLight48=[.73,.355,.21,1])
for o in list(objects):
 if 's' not in o or o.get('rot') or o.get('quat'):continue
 n=o['name'];x,y,z=o['p'];sx,sy,sz=o['s']
 if n in ['Entrance wall','Front glazed facade']:
  # Coat only the north face. Low/high spandrels form the white frame language.
  mat='texturedWhite48' if n=='Front glazed facade' and sy<.7 else 'frontGrey48'
  box('R48 North front paint • '+n,x,y,z+sz/2+.0006,sx,sy,.001,mat,o['floor'],'exterior-finish')
 elif n.startswith('P') and 'traced pillar location' in n and z-PZ>10.85:
  box('R48 White north pillar face • '+n,x,y,z+sz/2+.001,sx,sy,.002,'texturedWhite48',o['floor'],'exterior-finish')
 elif n.startswith('Front balcony slab'):
  box('R48 White balcony fascia',x,y,z+sz/2+.001,sx,sy,.002,'texturedWhite48',o['floor'],'exterior-finish')
  box('R48 Charcoal balcony soffit',x,y-sy/2-.001,z,sx,.002,sz,'frontCharcoal48',o['floor'],'exterior-finish')
# Parking roof retains its shallow slope and waterproof metal substrate.
# Terracotta is a decorative, mechanically retained overlay, NOT the water-shedding layer.
for o in objects:
 if o['name']=='R27 Lightweight parking roof sheet':o['name']='R48 Parking continuous waterproof substrate'
 nx48=math.ceil((roof_b-roof_a)/.25)
parking_tiles48=0
for i in range(nx48):
 xa=roof_a+(roof_b-roof_a)*i/nx48;xb=roof_a+(roof_b-roof_a)*(i+1)/nx48;x=(xa+xb)/2
 zn=min(roof_n(xa),roof_n(xb));nz48=math.ceil((zn-roof_s)/.32)
 for j in range(nz48):
  zs=roof_s+(zn-roof_s)*j/nz48;ze=roof_s+(zn-roof_s)*(j+1)/nz48
  beam27('R48 Terracotta parking finish',(x,roof_y(zs)+.04,zs),(x,roof_y(ze)+.04,ze),xb-xa-.004,.04,'parkingClayLight48' if (i+3*j)%7==0 else 'parkingClay48');parking_tiles48+=1
parking27['canopy']['material']='Terracotta tile finish over continuous waterproof roof on conceptual steel'
parking27['canopy']['finishRevision48']={'tileCount':parking_tiles48,'roofAngleDegrees':math.degrees(math.atan(.07)),'waterproofing':'Retained continuous roof beneath decorative mechanically secured terracotta; clay tiles alone are unsuitable at this pitch.','engineering':'Tile dead load, battens/subframe, mechanical retention, drainage and wind loads require design. No walkability claim.'}
metadata['roofFinishRevision48'].update(parking='Terracotta tile finish over continuous waterproof substrate; existing roof footprint and pitch retained',frontPalette={'warmGrey':'#7D7773','white':'#EBE9E3','charcoal':'#2E2D2E','application':'North exterior faces only; white balcony/pillar frames and charcoal balcony soffits; reference palette translated as paint, not new stone cladding'},vastuExceptionsApproved=['charcoal accents on north front','heavier terracotta finish on north parking roof'])
metadata['notes'].insert(0,'Revision 48 completed: warm stone-grey north front with white frames and charcoal soffits, inspired by owner image; other rendered exterior walls textured white. Parking canopy now has terracotta finish over retained waterproof substrate at its existing 4-degree slope. Owner explicitly approved north charcoal and parking terracotta traditional Vastu uncertainties. Tile support/dead load and maintenance access remain conceptual; no geometry or solar layout change.')

# Architectural R49 lift and framing, with preserved approvals.
exec((ROOT/'scripts/revision49_lift.py').read_text(),globals())
exec((ROOT/'scripts/revision50_lift_cleanup.py').read_text(),globals())
exec((ROOT/'scripts/revision51_straight_beam.py').read_text(),globals())
exec((ROOT/'scripts/revision52_east_chajja.py').read_text(),globals())
exec((ROOT/'scripts/revision53_east_deck.py').read_text(),globals())
exec((ROOT/'scripts/revision54_canopies.py').read_text(),globals())
exec((ROOT/'scripts/revision55_dining.py').read_text(),globals())
exec((ROOT/'scripts/revision56_divider.py').read_text(),globals())
exec((ROOT/'scripts/revision57_north_deck.py').read_text(),globals())
exec((ROOT/'scripts/revision58_lift_size.py').read_text(),globals())
exec((ROOT/'scripts/revision59_lift_door.py').read_text(),globals())
exec((ROOT/'scripts/revision60_lounge_sofas.py').read_text(),globals())
exec((ROOT/'scripts/revision61_east_sofas.py').read_text(),globals())
exec((ROOT/'scripts/revision62_lounge_location.py').read_text(),globals())
exec((ROOT/'scripts/revision63_single_landing.py').read_text(),globals())
exec((ROOT/'scripts/revision64_stair_start.py').read_text(),globals())
exec((ROOT/'scripts/revision65_guest_wall_post.py').read_text(),globals())
# R75 feeds new plan goings through steel, support and frame construction.
landing_start_override75=7.595-.9144
upper_going_override75=(landing_start_override75-3.6606)/10
exec((ROOT/'scripts/revision66_measured_plinth.py').read_text(),globals())
exec((ROOT/'scripts/revision67_steel_stair.py').read_text(),globals())
exec((ROOT/'scripts/revision69_upper_support_post.py').read_text(),globals())
exec((ROOT/'scripts/revision71_tread_frames.py').read_text(),globals())
exec((ROOT/'scripts/revision72_metric_frames.py').read_text(),globals())
exec((ROOT/'scripts/revision73_landing_frames.py').read_text(),globals())
exec((ROOT/'scripts/revision74_landing_pillar_fit.py').read_text(),globals())
exec((ROOT/'scripts/revision75_three_foot_landing.py').read_text(),globals())
exec((ROOT/'scripts/revision76_alternative_landing.py').read_text(),globals())
exec((ROOT/'scripts/revision82_standard_tubes.py').read_text(),globals())
exec((ROOT/'scripts/revision83_short_member_highlights.py').read_text(),globals())
exec((ROOT/'scripts/revision84_rhs_lower_stubs.py').read_text(),globals())
exec((ROOT/'scripts/revision85_stair_integration.py').read_text(),globals())
exec((ROOT/'scripts/revision86_remove_cu_partition.py').read_text(),globals())
exec((ROOT/'scripts/revision87_balcony_outlines.py').read_text(),globals())
exec((ROOT/'scripts/revision88_even_first_balcony.py').read_text(),globals())
exec((ROOT/'scripts/revision89_all_floor_house_beams.py').read_text(),globals())
exec((ROOT/'scripts/revision90_steel_lift.py').read_text(),globals())
exec((ROOT/'scripts/revision91_trim_lift_landings.py').read_text(),globals())
exec((ROOT/'scripts/revision92_house_beam_display.py').read_text(),globals())
exec((ROOT/'scripts/revision93_existing_house_beam.py').read_text(),globals())
exec((ROOT/'scripts/revision100_lift_support_procurement.py').read_text(),globals())
exec((ROOT/'scripts/revision101_candidate_sections.py').read_text(),globals())

# Preserve the owner-finalized isolated lift and red-brick wall specifications.
from scripts.finalize_lift_villa import apply_finalized_villa
apply_finalized_villa(metadata)
from scripts.align_villa01_plinth_walls import apply as apply_plinth_alignment
apply_plinth_alignment(metadata)
from scripts.stair_posts_villa01_plinth import apply as apply_stair_post_alignment
apply_stair_post_alignment(metadata)
from scripts.stair_p06_anchor_face import apply as apply_p06_anchor_face
apply_p06_anchor_face(metadata)
from scripts.uniform_window_sills import update_metadata
update_metadata(metadata)
from scripts.stair_fixed_glass_grills import apply as apply_stair_fixed_glass_grills
apply_stair_fixed_glass_grills(metadata)
metadata['stairGlassOneFootBrick']={'panels':['W1','W3'],'clearBrickBelow':.3048,'clearBrickAbove':.3048,'width':1.2192,'height':.6654,'basis':'Clear masonry from opening edges to adjacent RCC beam faces; W2/W4 unchanged','vastuReview':'Reduced glazing within existing approved west openings; no new directional exception identified. Traditional guidance, not scientific certification.'}
metadata['stairWindowRevision43']['minimumBeamSeparation']=.3048
metadata['stairWindowRevision43']['positioning']='W1/W3: 304.8 mm brick above and below; W2/W4 retain R44 positions.'
metadata['stairWindowRevision44']['sizesUnchanged']=False
metadata['stairWindowRevision44']['supersededFor']=['W1','W3: height reduced to 665.4 mm for one-foot clear masonry above/below']
metadata['notes'].insert(0,'W1/W3 stair fixed glass revised to 1219.2 x 665.4 mm, retaining width and horizontal positions with 304.8 mm clear brick above/below to RCC beam faces. Black MS frames/grills follow openings; W2/W4 unchanged. Supersedes prior W1/W3 heights/100 mm margins; no new traditional directional exception identified.')

from scripts.remove_second_floor_theatre import apply as apply_second_floor_theatre_removal
apply_second_floor_theatre_removal(metadata)
metadata['secondFloorOpenLoungeWestWindowMatch']={'status':'implemented','reference':'Second-floor Sit-out east window directly opposite former theater area','width':sitout_window_width,'height':sitout_window_height,'sillAboveFFL':.9,'northSouthLocalInterval':[sitout_window_start,sitout_window_start+sitout_window_width],'sameSiteYAndZ':True,'vastuExceptionApproved':True,'approval':'Owner explicitly selected 2109.6 x 1200 mm reference and approved equal-size west/east window exception in this chat. Preserve; do not re-request.','retained':'West wall plane; east window; other openings, floors, RCC, stairs, lift and room layout','coordination':'Masonry/paint opening, frames, four granite reveals and individual west chajja follow; lintel/shade construction detailing remains pending.'}
metadata['notes'].insert(0,'Second-floor Open lounge west window now exactly matches the opposite Sit-out east window: 2109.6 x 1200 mm, 900 mm above second-floor FFL, same north-south interval. Wall/paint opening, frames, granite and west chajja follow. Owner explicitly approved equal-size west-window traditional Vastu exception; no scientific directional effects claimed.')
from scripts.high_vent_sills import apply as apply_high_vent_sills
apply_high_vent_sills(metadata)
from scripts.granite_opening_linings import apply as apply_granite_opening_linings
apply_granite_opening_linings(metadata)

from scripts.bedroom1_south_storage_west_bed import apply as apply_bedroom1_furniture
apply_bedroom1_furniture(metadata)
from scripts.bedroom1_full_south_cupboards import apply as apply_bedroom1_full_cupboards
apply_bedroom1_full_cupboards(metadata)
metadata['bedroom1Windows5ft3ft']={'status':'5 ft/3 ft sizes retained, shifted for 9 in column pins','northSizeMM':[1524,1524],'westSizeMM':[914.4,1524],'sillAboveFFLMM':900,'northLocalX':[bedroom1_north_start,bedroom1_north_start+1.524],'westLocalZ':[bedroom1_west_start,bedroom1_west_start+.9144],'northAnchor':'228.6 mm west of P11 west face','retained':'North and west opening sizes, sill elevations, room and furniture layout','vastuReview':'North opening enlarged while smaller west opening retained; no new traditional directional exception identified; existing head-west approval preserved.'}
metadata['notes'].insert(0,'Bedroom 1 north and west openings retain the 5 ft and 3 ft widths and 900 mm sills. The north opening moves west and the west opening moves south to give 9 in from P11 and P12 respectively.')

from scripts.bedroom1_kids_twin_layout import apply as apply_bedroom1_kids
apply_bedroom1_kids(metadata)
from scripts.bedroom1_nw_corner_beds_east_study import apply as apply_bedroom1_corner_beds
apply_bedroom1_corner_beds(metadata)
from scripts.bedroom1_two_foot_cupboards_bed_gap import apply as apply_bedroom1_two_foot_gaps
apply_bedroom1_two_foot_gaps(metadata)
from scripts.north_sitout_balcony_doors import apply as apply_north_sitout_balcony_doors
apply_north_sitout_balcony_doors(metadata)
from scripts.rear_bathroom_layout import apply as apply_rear_bathroom_layout
apply_rear_bathroom_layout(metadata, (1, 2))
from scripts.bathroom_plumbing import apply as apply_bathroom_plumbing
apply_bathroom_plumbing(metadata)
from scripts.west_wet_room_canopy import apply as apply_west_wet_room_canopy
apply_west_wet_room_canopy(metadata, house_w-EXTERIOR_WALL_THICKNESS+.15,
                         west_roof_outer, bath_s-panel26, west_roof_n, wet_roof_thickness)

kitchen = metadata['kitchenRevision']
kitchen['utilityDoor'].update(centreX=utility_door_start+.375, xInterval=[utility_door_start, utility_door_start+.75])
kitchen['southWindow'].update(status='3 ft finished width, moved east for 9 in door gap',doorGap=.2286,size=[kitchen_south_window_width,.9144],
                              xInterval=[kitchen_south_window_start,kitchen_south_window_start+kitchen_south_window_width])
kitchen['eastWindow'].update(zInterval=[kitchen_east_start,kitchen_east_start+1.2],P04OpeningGap=.2286)
guest = metadata['guestBedroomRevision']
guest['southWindow'].update(xInterval=[guest_south_start,guest_south_start+guest_south_width],P02OpeningGap=4.465-guest_south_start-guest_south_width,eastWallPin=0)
guest['westDoor'].update(zInterval=[guest_bath_door_start,guest_bath_door_start+.762],pillarGap=.2286)
guest['westWindow'].update(zInterval=[guest_west_start,guest_west_start+guest_west_width],width=guest_west_width,doorGap=.2286)
guest['cupboards'].update(westEndZ=guest_cupboard_west_end,windowFrameGap=.050)
living = metadata['livingRevision']
living['gardenDoor'].update(zInterval=[living_garden_door_start,living_garden_door_start+.94],P07OpeningGap=.2286)
living['westWindow'].update(zInterval=[7.50+living_garden_shift,10.3774+living_garden_shift],
                            northwestCornerOffset=.6096-living_garden_shift)
living['sofa']['zInterval']=[7.247+living_garden_shift,9.447+living_garden_shift]
living['southPassage'].update(zInterval=[6.097,7.247+living_garden_shift],clearWidth=1.15+living_garden_shift)
metadata['loungeFirstFloorRevision']['eastWindow'].update(
    zInterval=[lounge_east_start,lounge_east_start+lounge_east_width],
    size=[lounge_east_width,1.2],P08OpeningGap=.2286,
)
metadata['masterDressingRevision39']['mainCupboard']['xInterval']=[.230,dressing_cupboard_end]
metadata['bedroom1Revision37']['westWindow']['zInterval']=[bedroom1_west_start,bedroom1_west_start+.9144]
metadata['bedroom1Revision37']['northWindow']['xInterval']=[bedroom1_north_start,bedroom1_north_start+1.524]
metadata['bedroom1Revision38']['entryCupboards'].update(
    zInterval=[6.047,6.047+bedroom1_vestibule_cupboard_depth],
    size=[1.25,2.4,bedroom1_vestibule_cupboard_depth],gapToBedroomDoorOpening=.040,
    gapToBathroomDoorOpening=7.462-.2286-.75-6.047-bedroom1_vestibule_cupboard_depth,
)
metadata['openingPinRevision']={
    'date':'2026-11-17', 'basis':'Finished opening edge to column face or adjacent finished opening edge',
    'rearBedroomDoorGapToP05':.2286, 'bedroom1VestibuleDoorGapToP09':.1524,
    'masterSouthWindowsGapToP02':.1524, 'bedroom1NorthWindowGapToP11':.2286,
    'bedroom1WestWindowGapToP12':.2286, 'openLoungeNorthWindowGapToP11':.2286,
    'diningGlazingEndReturns':dining_end_pin, 'diningDoorShiftSouth':dining_end_pin,
    'coordination':'Main masonry returns, window rebates and frame interfaces require actual column and frame checks. Verify wet-room canopy extension, access thresholds and balcony frame hardware.',
}
metadata['notes'].insert(0,'17 November 2026: Ground, first and second openings coordinated to owner-requested 6 in and 9 in pins. Dining is a 2909.8 mm continuous glazed assembly between two 228.6 mm returns. Both balcony entrances share a continuous frame with their fixed windows.')
metadata['kitchenWindowCounterClearance'].update(heightsAndWidthsRetained=False,
    countertopGeometryChanged=True, laterRevision='South window set to 3 ft and rear worktop adjusted for shifted utility door; sill retained.')
metadata['notes'].insert(0,'South kitchen window is 914.4 mm wide and the utility door is 304.8 mm east of its original position. Rear worktop stops short of the doorway; door shade follows. South stacks now drop straight past the canopy through the raised platform.')

metadata['groundOpeningNineInchPins'] = dict(
    date='2026-11-20', powderDoorHouseSidePin=.2286,
    guestSouthWindowEastWallPin=0, guestSouthWindowP02Pin=4.465-guest_south_start-guest_south_width,
    kitchenEastWindowP04Pin=.2286, kitchenSouthWindowDoorGap=.2286,
    guestWestWindowDoorGap=.2286, guestBathroomDoorP06Pin=.2286,
    guestCupboardWestReturnEnd=guest_cupboard_west_end, cupboardToWindowGap=.050)
metadata['exteriorRevision26']['powderRoom']['houseSideDoorPin']=.2286
metadata['notes'].insert(0,'20 November 2026: ground powder entry shifted west for a 228.6 mm house-side pin. Guest south window moved flush to the actual east wall face, retaining width and giving 277.4 mm to P02. Kitchen east and south windows moved for 228.6 mm pins. Guest bathroom door and west window moved south for two 228.6 mm pins; west cupboard return shortened with 50 mm to the window opening. Wet-room end wall, vent and slab footprint follow the guest bathroom extension.')

# Set out the guest door from the retained P05 face after wall/stair coordination.
guest_front = sorted(
    (o for o in objects if o['floor'] == 0 and o['name'] == 'Guest bedroom front wall'),
    key=lambda o: o['p'][0],
)
guest_east_wall, guest_header, guest_west_wall = guest_front
guest_p05 = next(o for o in objects if o['floor'] == 0 and o['kind'] == 'pillar' and o['name'].startswith('P05 '))
guest_p05_face = guest_p05['p'][0] + guest_p05['s'][0] / 2
guest_opening_east = guest_p05_face
guest_opening_west = guest_opening_east + guest_header['s'][0]
guest_door_shift = guest_opening_east - (guest_header['p'][0] - guest_header['s'][0] / 2)
guest_door_parts = [
    o for o in objects if o['floor'] == 0 and o['kind'] == 'opening'
    and o['name'].startswith(('D1 •', 'D1 frame')) and o['p'][2] == guest_header['p'][2]
]
assert len(guest_door_parts) == 5
for obj in [guest_header, *guest_door_parts]:
    obj['p'][0] += guest_door_shift
# Keep the opening-side half of the schematic east trim against the column.
guest_east_jamb = min(guest_door_parts, key=lambda o: o['p'][0])
guest_east_jamb['s'][0] /= 2
guest_east_jamb['p'][0] = guest_p05_face + guest_east_jamb['s'][0] / 2
guest_east_wall['p'][0] += guest_door_shift / 2
guest_east_wall['s'][0] += guest_door_shift
guest_west_wall['p'][0] += guest_door_shift / 2
guest_west_wall['s'][0] -= guest_door_shift

guest_door_x = [x - PX for x in (guest_opening_east, guest_opening_west)]
guest_wall_z = guest_header['p'][2] - PZ
ground_stair = metadata['groundStair']

# Extend the east edge of the first tread. Keep the support and its two
# bearing rails in place, and preserve the original perimeter RHS section.
first_step = next(s for s in ground_stair['surfaces'] if s['rise'] == 1)
old_step_start, step_end = first_step['x']
step_column_gap = .9144
new_step_start = guest_p05_face - PX + step_column_gap
step_extension = old_step_start - new_step_start
first_perimeter = [
    o for o in objects if o.get('role') == 'tread-frame'
    and o['name'].startswith('Q01 Tread frame rise 1 RHS ') and 'vertices' in o
]
assert len(first_perimeter) == 16 and step_extension > 0
for obj in first_perimeter:
    for vertex in obj['vertices']:
        if vertex[0] - PX < (old_step_start + step_end) / 2:
            vertex[0] -= step_extension
first_step['x'][0] = new_step_start
ground_stair['firstTreadStartX'] = new_step_start
first_frame = next(f for f in metadata['stairTreadFrameRevision71']['frames'] if f['rise'] == 1)
first_frame['outerX'][0] = new_step_start
first_frame['innerOpening'][0] += step_extension
typical_rail_gap, _ = first_frame.pop('clearSpacesEitherSideOfMiddle')
first_frame['clearGapsBetweenRails'] = [typical_rail_gap + step_extension, typical_rail_gap, typical_rail_gap]
ground_stair['firstTreadGoingMetres'] = step_end - new_step_start
ground_stair['firstTreadP05GapMetres'] = step_column_gap

guest_stair_gap = ground_stair['firstTreadStartX'] - guest_door_x[1]
ground_stair.update(
    guestDoorX=guest_door_x, guestDoorWall=f'Ground-floor guest front wall at local Z {guest_wall_z:.3f} m',
    guestDoorLateralGap=round(guest_stair_gap, 9),
    doorGapReference='West aperture edge to first-tread start in X; stair frame stands north of the wall.',
)
metadata['kitchenGuestPartition']['door'].update(
    xInterval=guest_door_x, widthMetres=guest_header['s'][0], clearToP05=0,
)
metadata['guestBedroomRevision']['entryDoor'] = dict(
    xInterval=guest_door_x, wallLocalZ=guest_wall_z, width=guest_header['s'][0], height=2.1,
    gapToP05=0, stairLateralGap=round(guest_stair_gap, 9),
)
metadata['notes'].insert(0,'17 November 2026: removed the 152.4 mm return between P05 and the guest bedroom entry. The opening abuts the west face of P05, retaining its size.')
metadata['notes'].insert(0,'17 November 2026: first tread east edge extended 207.264 mm toward P05 for a straight 914.4 mm gap. First frame is 525.420 mm deep at the retained rise. The first support and bearing rails retain their positions. With the doorway now against P05, the tread extends 54.864 mm across the guest doorway projection in plan X; verify the frame extension, finished approach and door swing.')

from scripts.standard_opening_heads import apply as apply_standard_opening_heads
apply_standard_opening_heads(metadata)
metadata['masterBedroomRevision']['southWindow'].update(
    xInterval=[3.05,3.05+master_south_width],size=[master_south_width,2.286-.9],
    eastWallPin=0,P02OpeningGap=.2286,appliesToFloors=[1,2])
metadata['masterBedroomRevision']['westWindow'].update(
    zInterval=[1.645,1.645+master_west_width],size=[master_west_width,2.286-.9],
    P06OpeningGap=.2286,appliesToFloors=[1,2])
metadata['openingPinRevision']['masterSouthWindowsGapToP02']=.2286
metadata['upperOpeningNineInchPins']=dict(
    date='2026-11-20',appliesToFloors=[1,2],rearBedroomEntryP05Pin=.2286,
    masterSouthWindowP02Pin=.2286,masterSouthWindowEastWallPin=0,
    masterSouthWindowWidth=master_south_width,masterWestWindowP06Pin=.2286,
    masterWestWindowWidth=master_west_width,northSitoutWindowP10Pin=.2286,
    northSitoutWindowWidth=2.21-(.745+.2286),bedroom1BathroomNorthReturn=.2286,
    rearEntryLocalX=[rear_entry_start,rear_entry_start+.9],
    dressingCupboardEnd=dressing_cupboard_end,
    bedroom1BathroomDoorLocalZ=[7.462-.2286-.75,7.462-.2286])
metadata['notes'].insert(0,'20 November 2026: owner confirmed final 228.6 mm pins. Both upper rear entry doors move 76.2 mm east and adjacent dressing cupboards/consoles shorten. Both north sit-out fixed windows narrow 76.2 mm for 228.6 mm to P10. First-floor Bedroom 1 bathroom door moves 178.6 mm south for 228.6 mm to the north wall end. South and west rear windows retain the revised 228.6 mm pins.')
from scripts.south_bathroom_pipe_shaft import apply as apply_south_bathroom_pipe_shaft
apply_south_bathroom_pipe_shaft(metadata)
from scripts.ground_floor_refinements import apply as apply_ground_floor_refinements
apply_ground_floor_refinements(metadata)

# Keep the wall-material export current after late architectural wall changes.
import csv
with (OUT/'wall-material-specifications.csv').open('w',newline='') as wall_csv:
 writer=csv.writer(wall_csv)
 writer.writerow(['Wall','Floor','Material specification','Display material / color retained','Thickness / build-up'])
 for obj in objects:
  if obj.get('wallSpecification'):writer.writerow([obj['name'],obj['floor'],'Red-brick masonry',obj['mat'],obj['wallSpecification']['thickness']])

(OUT/'villa-002-model.json').write_text(json.dumps(metadata,separators=(',',':')))
# Export standard glTF binary (GLB), preserving semantic groups as node extras.
verts=[[-.5,-.5,-.5],[.5,-.5,-.5],[.5,.5,-.5],[-.5,.5,-.5],[-.5,-.5,.5],[.5,-.5,.5],[.5,.5,.5],[-.5,.5,.5]]
faces=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]
def mesh_data(v,fs):
 pp=[];nn=[]
 for f in fs:
  for j in range(1,len(f)-1):
   tri=[v[f[0]],v[f[j]],v[f[j+1]]];u=[tri[1][k]-tri[0][k] for k in range(3)];w=[tri[2][k]-tri[0][k] for k in range(3)]
   n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];mag=math.sqrt(sum(t*t for t in n)) or 1;n=[t/mag for t in n]
   for p in tri:pp+=p;nn+=n
 return pp,nn
blob=bytearray();views=[];access=[];meshes=[];nodes=[]
def acc(vals):
 off=len(blob);blob.extend(struct.pack('<'+'f'*len(vals),*vals));views.append({'buffer':0,'byteOffset':off,'byteLength':len(vals)*4,'target':34962})
 data={'bufferView':len(views)-1,'componentType':5126,'count':len(vals)//3,'type':'VEC3','min':[min(vals[k::3]) for k in range(3)],'max':[max(vals[k::3]) for k in range(3)]};access.append(data);return len(access)-1
matnames=list(materials)
def mesh(v,fs,mat):
 p,n=mesh_data(v,fs);meshes.append({'primitives':[{'attributes':{'POSITION':acc(p),'NORMAL':acc(n)},'material':matnames.index(mat)}]});return len(meshes)-1
cubemesh={m:mesh(verts,faces,m) for m in materials}
for o in objects:
 node={'name':o['name'],'extras':{'floor':o['floor'],'kind':o['kind']}}
 if o.get('wallSpecification'):node['extras']['wallSpecification']=o['wallSpecification']
 if o.get('procurementCategory100'):node['extras'].update(procurementCategory=o['procurementCategory100'],procurementSpec=o['procurementSpec100'],procurementStatus=o['procurementStatus100'],orderApproved=False)
 if 'vertices' in o:
  node['mesh']=mesh(o['vertices'],o['faces'],o['mat'])
 elif 'poly' in o:
  poly=o['poly']; N=len(poly); vv=[[p[0],o['y'],p[1]] for p in poly]+[[p[0],o['y']+o['h'],p[1]] for p in poly]
  ff=[list(range(N)),list(range(2*N-1,N-1,-1))]+[[i,(i+1)%N,(i+1)%N+N,i+N] for i in range(N)]
  node['mesh']=mesh(vv,ff,o['mat'])
 else:
  node.update(mesh=cubemesh[o['mat']],translation=o['p'],scale=o['s'])
  if o.get('quat'):node['rotation']=o['quat']
  elif o['rot']:node['rotation']=[0,math.sin(o['rot']/2),0,math.cos(o['rot']/2)]
 nodes.append(node)
active_scene_nodes=[i for i,o in enumerate(objects) if o.get('role')!='landing-frame']
gltf={'asset':{'version':'2.0','generator':'Villa 002 dimension-led reconstruction'},'scene':0,'scenes':[{'nodes':active_scene_nodes}],'nodes':nodes,'meshes':meshes,'materials':[{'name':m,'pbrMetallicRoughness':{'baseColorFactor':materials[m],'metallicFactor':.85 if m=='stainless31' else (.12 if m in ['trim','glass'] else 0),'roughnessFactor':.28 if m=='stainless31' else (.32 if m=='graniteOpening' else (.25 if m=='glass' else .8))},'alphaMode':'BLEND' if materials[m][3]<1 else 'OPAQUE','doubleSided':True} for m in matnames],'buffers':[{'byteLength':len(blob)}],'bufferViews':views,'accessors':access,'extras':{k:v for k,v in metadata.items() if k not in ['objects','rooms','materials']}}
j=json.dumps(gltf,separators=(',',':')).encode();j+=b' '*((-len(j))%4);blob+=b'\0'*((-len(blob))%4)
glb=struct.pack('<III',0x46546c67,2,12+8+len(j)+8+len(blob))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(blob),0x004e4942)+blob
(OUT/'villa-002-on-villa-001.glb').write_bytes(glb)
# Geometric checks with independent boundary distance measurements.
actual=[math.dist(plot[i],plot[(i+1)%4]) for i in range(4)]
assert all(abs(x-y)<1e-8 for x,y in zip(actual,[13.142,21.075,16.116,23.286]))
assert abs(metadata['frontLeftSetback']-6.892)<.003
assert all(all(math.isfinite(v) and v>0 for v in o['s']) for o in objects if 's' in o)
print(json.dumps({'objects':len(objects),'rooms':len(rooms),'GLB_bytes':len(glb),'plot_edges_verified_m':actual,'front_left_setback_m':metadata['frontLeftSetback']}))
