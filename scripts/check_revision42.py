from pathlib import Path
import json, math
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/villa-002-model.json').read_text());old=json.loads((r/'revisions/42-before-canopy-relocation/villa-002-model.json').read_text())
for f in [-1,0,1,2]:
 assert [o for o in m['objects'] if o['floor']==f]==[o for o in old['objects'] if o['floor']==f],f'Changed floor {f}'
for kind in ['slab','terrace-finish','lift','stairs']:
 assert [o for o in m['objects'] if o['floor']==3 and o['kind']==kind]==[o for o in old['objects'] if o['floor']==3 and o['kind']==kind],kind
rev=m['terraceRevision42'];patches=rev['roofPatches'];px,pz=m['buildingOrigin'];ff=m['terraceRevision28']['finishedFloor']
covered=lambda x,z:any(a<=x<=b and c<=z<=d for _,a,b,c,d in patches)
expected={'P02','P03','P04','P05','P06','P07','P08','P09'}
columns=[o for o in m['objects'] if o['floor']==3 and 'terrace support extension' in o['name']]
assert {o['name'].split()[1] for o in columns}==expected
for o in columns:assert covered(o['p'][0]-px,o['p'][2]-pz)
for x,z in [(.115,.225),(.52,11.022),(3.585,11.022),(7.6,11.022)]:assert not covered(x,z)
for i,(_,a,b,c,d) in enumerate(patches):
 for _,aa,bb,cc,dd in patches[i+1:]:assert min(b,bb)<=max(a,aa) or min(d,dd)<=max(c,cc),'Overlapping roof patches'
roof=lambda z:ff+3.3+.16*(z+.25)
assert roof(11.137)>roof(3.335)
assert len(m['solarRevision36']['panels'])==12
for p in m['solarRevision36']['panels']:
 a,c,b,d=p['localBounds']
 assert all(covered(x,z) for x in [a,b] for z in [c,d])
 assert c>=3.335 and d<=7.98, 'PV outside middle canopy'
 assert p['northTop']>p['southTop'] and p['azimuth']==180
 assert min(p['southTop']-.04-roof(c),p['northTop']-.04-roof(d))>.15
for o in m['objects']:
 if o['floor']==3 and o['kind']=='terrace-wall' and 'solid base' in o['name']:
  assert ff+9*.3048+.06<roof(o['p'][2]-pz)-.30
names=[o['name'] for o in m['objects']]
assert not any('North eaves gutter' in n for n in names)
assert any('South eaves gutter' in n for n in names)
for name in ['South southeast open-terrace parapet','East south open-terrace parapet','North open-terrace parapet','West north open-terrace parapet']:
 assert any(name in run['parapet'] for run in m['terraceGrillRevision31']['runs'])
for o in m['objects']:
 if 's' in o:assert all(math.isfinite(v) and v>0 for v in o['s'])
print('PASS: exact pillar coverage, disjoint roof patches, south fall, 12 panels within roof/clearance, screen clearance, relocated grills, lower floors/slabs/lift/stairs preserved.')
