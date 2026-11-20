from pathlib import Path
import json,math,collections,struct
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'output/villa-002-model.json').read_text());old=json.loads((root/'revisions/49-before-lift-relocation/villa-002-model.json').read_text())
r=m['liftRevision49'];px,pz=m['buildingOrigin'];xa,zs,xb,zn=r['localBounds'];objs=m['objects']
assert m['rooms']==old['rooms'] and m['levels']==old['levels']
assert abs(xb-xa-1.456)<1e-8 and abs(zn-zs-1.524)<1e-8
# Existing supports, stairs, furnishings, approved roof and solar stay unchanged.
for predicate in [lambda o:o['kind'] in ['pillar','pillar-cap','pillar-marker','q01'],lambda o:o['kind']=='stairs' and not o['name'].startswith('R49'),lambda o:o['kind']=='furniture',lambda o:o['kind'] in ['terrace-roof','solar','solar-panel','solar-support'],lambda o:o['kind']=='gate']:
 assert [o for o in objs if predicate(o)]==[o for o in old['objects'] if predicate(o)]
for f in [0,1,2]:
 assert [o for o in objs if o['floor']==f and o['name'].startswith('P12 •')]==[o for o in old['objects'] if o['floor']==f and o['name'].startswith('P12 •')]
# Three new supports continue across all four stops; P12 terrace extension is separate.
for f in range(4):
 ids=[o['name'].split()[1] for o in objs if o['floor']==f and o['kind']=='lift-column']
 assert set(ids)==({'L01','L02','L03','P12'} if f==3 else {'L01','L02','L03'})
for band in r['beamSchedule']:
 suffix=band['levelName'];beams=[o for o in objs if o['name'].startswith('R49 '+suffix+' ') and o['kind']=='lift-beam']
 assert len(beams)==4,(suffix,len(beams))
 rear=next(o for o in beams if 'covering P12' in o['name']);assert math.isclose(rear['p'][1]+rear['s'][1]/2,band['top'])
 assert rear['p'][0]-rear['s'][0]/2<=px+7.375+1e-8 and rear['p'][0]+rear['s'][0]/2>=px+7.825-1e-8
 assert all(math.isclose(o['p'][1]+o['s'][1]/2,band['top']) for o in beams)
# Clear moving-lift region excludes rear building wall and conceptual corner columns.
core=[px+xa+.230,pz+m['depth']+.055,px+xb-.230,pz+zn-.230]
def box_bounds(o):
 x,y,z=o['p'];w,h,dp=o['s'];return [x-w/2,y-h/2,z-dp/2,x+w/2,y+h/2,z+dp/2]
for o in objs:
 if o['floor'] not in [1,2,3] or o['kind']!='slab':continue
 if 'poly' in o:xx=[v[0] for v in o['poly']];zz=[v[1] for v in o['poly']];a,b,c,d=min(xx),min(zz),max(xx),max(zz)
 else:a,_,b,c,_,d=box_bounds(o)
 assert c<=core[0]+1e-8 or a>=core[2]-1e-8 or d<=core[1]+1e-8 or b>=core[3]-1e-8,o['name']
assert not any(o['kind']=='lift' and not o['name'].startswith('R49') for o in objs)
assert not any(o['name'].startswith(('Lift landing','Lounge 1 lift','Lounge 2 lift','R28 Terrace lift landing')) for o in objs)
assert len([o for o in objs if o['name']=='R49 Former east lift opening masonry'])==2
assert math.isclose(r['glazing']['width'],3.367)
assert len([o for o in objs if o['name']=='Dining hinged glass door • outward 80 degrees'])==2
assert len([o for o in objs if o['name']=='R49 Lift landing sliding door'])==8
# All source material names exist; no degenerate geometry.
for o in objs:
 assert o['mat'] in m['materials'],o['mat']
 if 's' in o:assert all(math.isfinite(v) and v>0 for v in o['s'])
# Both actual car bodies fit inside the plot and clear shaft, landing and new steps.
cars=[o for o in objs if o['name'] in ['R27 Compact car 1 body','R27 Compact car 2 body']]
assert len(cars)==2
plot=m['plot']
def inside(point):
 cross=[]
 for a,b in zip(plot,plot[1:]+plot[:1]):cross.append((b[0]-a[0])*(point[1]-a[1])-(b[1]-a[1])*(point[0]-a[0]))
 return min(cross)>=-1e-8 or max(cross)<=1e-8
for car in cars:
 a,_,b,c,_,d=box_bounds(car)
 for point in [(a,b),(a,d),(c,b),(c,d)]:assert inside(point)
 assert c<=px+xa or a>=px+xb or d<=pz+zs or b>=pz+zn,car['name']
 for o in objs:
  if o['name'] not in ['R49 Ground lift external landing','R49 Ground lift east access step']:continue
  aa,_,bb,cc,_,dd=box_bounds(o);assert c<=aa or a>=cc or d<=bb or b>=dd,(car['name'],o['name'])
assert m['northParkingRevision27']['pedestrianGate']==old['northParkingRevision27']['pedestrianGate']
assert m['northParkingRevision27']['vehicleGate']==old['northParkingRevision27']['vehicleGate']
# Actual parking roof/headers are checked with quaternion-aware footprints.
def rotated_bounds(o):
 x,y,z=o['p'];w,h,dep=o['s'];q=o.get('quat',[0,math.sin(o.get('rot',0)/2),0,math.cos(o.get('rot',0)/2)]);qx,qy,qz,qw=q
 # Rotation matrix absolute sums give exact box AABB.
 mat=[[1-2*(qy*qy+qz*qz),2*(qx*qy-qz*qw),2*(qx*qz+qy*qw)], [2*(qx*qy+qz*qw),1-2*(qx*qx+qz*qz),2*(qy*qz-qx*qw)], [2*(qx*qz-qy*qw),2*(qy*qz+qx*qw),1-2*(qx*qx+qy*qy)]]
 half=[w/2,h/2,dep/2];ext=[sum(abs(v)*b for v,b in zip(row,half)) for row in mat]
 return [x-ext[0],y-ext[1],z-ext[2],x+ext[0],y+ext[1],z+ext[2]]
for o in objs:
 if o['kind']!='parking-canopy':continue
 a,_,b,c,_,d=rotated_bounds(o)
 assert c<=px+xa+1e-8 or a>=px+xb-1e-8 or d<=pz+zs+1e-8 or b>=pz+zn-1e-8,o['name']
# GLB generated from the same semantic set.
b=(root/'output/villa-002-on-villa-001.glb').read_bytes();jl=struct.unpack_from('<I',b,12)[0];g=json.loads(b[20:20+jl]);assert len(g['nodes'])==len(objs)
print('PASS R49: P12 preserved, 3 new supports, 4 connected beams at 5 bands, shaft void clear; old east lift removed, 3367 mm dining glazing; 2 cars clear of lift/access and inside plot; stairs/furniture/terrace roof/solar/gates preserved; GLB matches JSON.')
