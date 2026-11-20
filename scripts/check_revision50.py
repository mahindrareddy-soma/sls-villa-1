from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'output/villa-002-model.json').read_text());old=json.loads((root/'revisions/50-before-lift-frame-correction/villa-002-model.json').read_text());px=m['buildingOrigin'][0];xa=m['liftRevision49']['localBounds'][0]
objs=m['objects'];before=old['objects']
assert not any('balcony north rim beam' in o['name'] for o in objs)
assert not any('balcony transverse beam' in o['name'] and o['p'][0]-px<xa-.2 for o in objs)
frames=[o for o in objs if o['name']=='Front elevation dark frame']
assert len(frames)==4
assert all(o['p'][0]+o['s'][0]/2<=px+xa-.05+1e-8 for o in frames)
new=[o for o in objs if o['name'].startswith('R50 ')];assert len(new)==3
for o,s in zip(new,m['liftRevision50']['retainedConnectionBeams']):
 assert abs(o['s'][0]-s['length'])<1e-8 and o['s'][0]<.825
 assert abs(o['p'][0]-o['s'][0]/2-px-s['xInterval'][0])<1e-8
 assert abs(o['p'][0]+o['s'][0]/2-px-xa)<1e-8
# Everything except explicitly corrected decorative/balcony beam members is preserved.
def altered(o):return o['name']=='Front elevation dark frame' or 'balcony north rim beam' in o['name'] or 'balcony transverse beam' in o['name'] and o['p'][0]-px<xa-.2 or o['name'].startswith('R50 ')
assert [o for o in objs if not altered(o)]==[o for o in before if not altered(o)]
assert m['rooms']==old['rooms'] and m['levels']==old['levels']
print('PASS R50: 2 old black facade uprights removed; top frames trimmed; no full north rim / NE outriggers; 3 short connection bands; all other model geometry preserved.')
