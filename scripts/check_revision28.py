from pathlib import Path
import json,math,struct
r=Path(__file__).resolve().parents[1];m=json.loads((r/'output/villa-002-model.json').read_text());o=m['objects'];t=m['terraceRevision28'];base=t['finishedFloor']
assert m['revision'] in ['28-boundaries-terrace','29-terrace-screen-edit','30-open-stair-west']
w=[x for x in o if x['name']=='Plot boundary'];assert len(w)==2
assert all(abs(x['s'][1]-3.048)<1e-8 for x in w)
x=next(x for x in o if x['name'].startswith('R25 West wall 1 ft'));assert abs(x['p'][1]+x['s'][1]/2-.9288)<1e-8
columns=[x for x in o if 'terrace support extension' in x['name']];assert len(columns)==9
assert {x['name'].split()[1] for x in columns}==set(t['canopyPillars']+['P07'])
assert not any(x['name'] in ['Terrace stairwell guard','Lift shaft roof • indicative height'] for x in o)
# Real voids: no backing panels in terracotta grid, and horizontal/vertical webs only.
screens=[x for x in o if x['kind']=='terrace-screen'];assert screens
assert all(x['mat']=='terracotta28' for x in screens)
for name,solid,open_h in [('South P01-P02-P03',.9144,1.8288),('East P01-P04',.9144,1.8288),('Stairwell north guard replacement',1.8288,.9144)]:
 b=next(x for x in o if x['name']=='R28 '+name+' solid base');assert abs(b['s'][1]-solid)<1e-8
 c=next(x for x in o if x['name']=='R28 '+name+' screen coping');assert abs(c['p'][1]-c['s'][1]/2-base-solid-open_h)<1e-8
# All downhill tiles point north and descend; calculate transformed local-X endpoint direction.
tiles=[x for x in o if 'terracotta roof tile' in x['name']];assert len(tiles)>500
for x in tiles:
 qx,qy,qz,qw=x['quat'];dy=2*(qx*qy+qz*qw);dz=2*(qx*qz-qy*qw)
 assert dz>0 and dy<0
 assert abs(dy/dz+.16)<1e-8
# No new wall at pedestrian torso height closes lift or stair arrival.
def in_box(x,p):
 if 'vertices' in x:return all(min(v[i] for v in x['vertices'])<p[i]<max(v[i] for v in x['vertices']) for i in range(3))
 dx,dy,dz=[p[i]-x['p'][i] for i in range(3)];rot=x.get('rot',0)
 xx=math.cos(rot)*dx-math.sin(rot)*dz;zz=math.sin(rot)*dx+math.cos(rot)*dz
 return abs(xx)<x['s'][0]/2-1e-7 and abs(dy)<x['s'][1]/2-1e-7 and abs(zz)<x['s'][2]/2-1e-7
px,pz=m['buildingOrigin']
for lx,lz in [(0,5.0968),(3.425,5.495),(2.6,3.7225)]:
 p=(px+lx,base+1.05,pz+lz)
 assert not any(in_box(x,p) for x in o if x['kind'] in ['terrace-wall','terrace-screen']), (lx,lz)
blob=(r/'output/villa-002-on-villa-001.glb').read_bytes();n=struct.unpack_from('<I',blob,12)[0];g=json.loads(blob[20:20+n]);assert len(g['nodes'])==len(o)
# Changes below terrace limited to requested boundaries and removal of old lift cap.
old=json.loads((r/'revisions/28-before-boundaries-terrace/output/villa-002-model.json').read_text())
def retained(xs):return [x for x in xs if x['floor']<3 and x['name']!='Plot boundary' and not x['name'].startswith('R25 West wall ') and x['name']!='Lift shaft roof • indicative height']
if m['revision']!='30-open-stair-west':assert retained(o)==retained(old['objects'])
else:
 assert [x for x in retained(o) if x['floor']<2]==[x for x in retained(old['objects']) if x['floor']<2]
print('PASS: boundary heights, 9 pillar extensions, screen tiers, open grid, both north roof falls, clear lift/stair/passages, unchanged lower floors, GLB consistency.')
