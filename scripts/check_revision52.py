from pathlib import Path
import json,math
root=Path(__file__).resolve().parents[1];m=json.loads((root/'output/villa-002-model.json').read_text());before=json.loads((root/'revisions/before-r52-chajja-on-slab/villa-002-model.json').read_text());r=m['chajjaRevision52'];px,pz=m['buildingOrigin']
old=set(r['removedSeparateShades']);new=[o for o in m['objects'] if o['name'].startswith('R52 ') and o['kind']=='chajja'];assert len(new)==1
anch=[o for o in m['objects'] if o['kind']=='chajja-anchor'];assert len(anch)==9 and {n.split()[1] for n in (o['name'] for o in anch)}=={'P04','P08','P10'}
assert not any(o['name'] in old for o in m['objects'])
assert [o for o in m['objects'] if o['kind'] not in ('chajja-anchor',) and not o['name'].startswith('R52 G')]==[o for o in before['objects'] if not o['name'].startswith('R52 G')]
o=new[0];v=o['vertices'];
assert o['floor']==0 and o['kind']=='chajja'
assert math.isclose(v[0][1],3.870+.0762) # slab top + 3 in DPC
assert math.isclose(v[0][2]-pz,3.805) and math.isclose(v[1][2]-pz,11.022)
assert math.isclose(v[1][2]-v[0][2],7.217)
assert math.isclose((px-.0532)-v[2][0],.600)
assert all(math.isclose(v[i+4][1]-v[i][1],.075) for i in (2,3)) and all(math.isclose(v[i+4][1]-v[i][1],r['rootThickness']) and .099<r['rootThickness']<=.100 for i in (0,1))
assert math.isclose(v[0][1]-v[3][1],.012)
assert m['rooms']==before['rooms'] and m['levels']==before['levels']
print('PASS R52: one 7217 mm ground-east shade on slab top +3.870 m + 76.2 mm DPC, anchored at P04/P08/P10; 600 mm projection / 100->75 mm taper / 1:50 soffit; three old shades removed, all remaining geometry preserved.')
