from pathlib import Path
import json,itertools,math
r=Path(__file__).resolve().parents[1];a=json.loads((r/'revisions/58-before-lift-size/villa-002-model.json').read_text());m=json.loads((r/'output/villa-002-model.json').read_text());px,pz=m['buildingOrigin'];b=m['liftRevision49']['localBounds'];xa,zs,xb,zn=b
assert abs(xb-xa-1.500)<1e-9 and abs(zn-zs-1.780)<1e-9
assert m['liftRevision49']['supportPillars']['P12']==a['liftRevision49']['supportPillars']['P12']
for kind in ['parking-vehicle','gate','furniture']:
 assert [o for o in a['objects'] if o['kind']==kind]==[o for o in m['objects'] if o['kind']==kind]
for o in m['objects']:
 if 'west L03-P12 connecting beam' in o['name']:
  assert o.get('rot',0)==0 and not o.get('quat') and abs(o['p'][0]-px-7.710)<1e-8
# All parking roof/post envelopes remain outside revised shaft footprint.
def bounds(o):
 q=o.get('quat');pts=[]
 for v in itertools.product(*[[-s/2,s/2] for s in o['s']]):
  if q:
   x,y,z,w=q;vx,vy,vz=v;tx=2*(y*vz-z*vy);ty=2*(z*vx-x*vz);tz=2*(x*vy-y*vx)
   v=[vx+w*tx+y*tz-z*ty,vy+w*ty+z*tx-x*tz,vz+w*tz+x*ty-y*tx]
  else:
   t=o.get('rot',0);v=[v[0]*math.cos(t)+v[2]*math.sin(t),v[1],-v[0]*math.sin(t)+v[2]*math.cos(t)]
  pts.append([o['p'][i]+v[i] for i in range(3)])
 return [min(p[i] for p in pts) for i in range(3)],[max(p[i] for p in pts) for i in range(3)]
for o in m['objects']:
 if o['kind']=='parking-canopy' and 's' in o:
  lo,hi=bounds(o)
  assert not(lo[0]<px+xb-1e-6 and hi[0]>px+xa+1e-6 and lo[2]<pz+zn-1e-6 and hi[2]>pz+zs+1e-6),o['name']
assert abs(m['northDeckRevision57']['fillBoundsSite'][2]-(px+xa-.900))<1e-9
print('PASS: 1780 mm entrance-facing width x1500 mm depth; P12/cars/furniture/gates retained; straight west beam and canopy shaft clearance verified; deck connection follows entrance.')
