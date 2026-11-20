from pathlib import Path
import json,math,struct
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());q=m['northParkingRevision27'];objects=m['objects'];p=m['plot']
def inside(v):return all((b[0]-a[0])*(v[1]-a[1])-(b[1]-a[1])*(v[0]-a[0])>=-1e-7 for a,b in zip(p,p[1:]+p[:1]))
assert abs(q['pedestrianGate']['centreX']-(m['buildingOrigin'][0]+2.25+1.075/2))<1e-9
for key,width in [('pedestrianGate',1.2),('vehicleGate',8.1)]:
 a,b=q[key]['xInterval'];s=(p[2][1]-p[3][1])/p[2][0];assert abs(math.hypot(b-a,s*(b-a))-width)<1e-8
assert q['vehicleGate']['xInterval'][0]>q['pedestrianGate']['xInterval'][1]
assert not any(o['name'] in ['Entrance sliding gate','Gate vertical','Front compound wall','Entrance gate pier'] for o in objects)
assert not any(o['name']=='Plot boundary' and o['p'][2]>20 for o in objects)
assert len(q['bays'])==3
for b in q['bays']:
 xa,zs,xb,zn=b['bounds'];assert all(inside(v) for v in [(xa,zs),(xb,zs),(xb,zn),(xa,zn)])
 assert xa>=q['vehicleGate']['xInterval'][0]-1e-8
 assert b['clearSize'][0]>b['carSize'][0] and b['clearSize'][1]>b['carSize'][1]
for o in objects:
 if o['name'].startswith('R27') and 'poly' in o:assert all(inside(v) for v in o['poly']),o['name']
 if o['name']=='R27 Canopy perimeter steel post':
  x,y,z=o['p'];a,b=q['vehicleGate']['xInterval'];assert not a<x<b
assert abs(q['utility']['minimumStripBesideHouse']-.6456209572928522)<1e-8
assert q['canopy']['xInterval'][0]>m['buildingOrigin'][0]+2.0
blob=(r/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack_from('<I',blob,12)[0];g=json.loads(blob[20:20+n]);assert len(g['nodes'])==len(objects)
print('PASS: main-door gate alignment, 1.2m/8.1m gate openings, three in-plot compact bays, pedestrian separation, in-plot utility areas, no canopy posts in vehicle opening, NE deck uncovered, legacy gate removed, GLB consistency.')
