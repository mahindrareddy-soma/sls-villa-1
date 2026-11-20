from pathlib import Path
import json, math
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'output/villa-002-model.json').read_text());old=json.loads((r/'revisions/43-before-stair-windows/villa-002-model.json').read_text())
rev=m['stairWindowRevision43'];px,pz=m['buildingOrigin'];windows=[o for o in m['objects'] if o['name'].startswith('R43 W') and o['mat']=='glass']
assert len(windows)==4
assert rev['vastuExceptionApproved']
assert [round(w['height'],4) for w in rev['windows']]==[1.075,1.8288,1.075,1.8288]
beams=[o for o in m['objects'] if o['kind']=='stair-beam']
assert len(beams)==4
assert [round(o['p'][1]+o['s'][1]/2,3) for o in beams]==[3.87,5.445,8.595,10.17]
for w in windows:
 assert abs(w['s'][2]-1.2192)<1e-8 and w['s'][1]<=1.8288+1e-8
 assert abs(w['p'][2]-pz-4.846)<1e-8
 lo=w['p'][1]-w['s'][1]/2;hi=lo+w['s'][1]
 for b in beams:
  bottom=b['p'][1]-b['s'][1]/2;top=bottom+b['s'][1]
  assert hi<=bottom-.1+1e-8 or lo>=top+.1-1e-8
 # Actual model geometry must not fill or cross the glazing (frames excluded).
 for o in m['objects']:
  if o['kind'] not in ['structure','slab','stair-beam','terrace-wall','pillar'] or 'p' not in o:continue
  if abs(o.get('rot',0))>1e-8 or 'quat' in o:continue
  overlaps=all(min(w['p'][i]+w['s'][i]/2,o['p'][i]+o['s'][i]/2)-max(w['p'][i]-w['s'][i]/2,o['p'][i]-o['s'][i]/2)>1e-7 for i in range(3))
  assert not overlaps,(w['name'],o['name'])
assert not any(o['floor']==2 and o['name']=='Level slab with stair opening' and abs(o['s'][0]-1.15)<1e-8 for o in m['objects'])
assert not any(o['name'].startswith(('R30 Lower west stair window','R30 Upper west stair window')) for o in m['objects'])
for f in [-1,0]:assert [o for o in m['objects'] if o['floor']==f]==[o for o in old['objects'] if o['floor']==f]
for kind in ['stairs','q01','furniture','pillar','terrace-roof','terrace-screen','terrace-grill','terrace-column','lift','floor']:
 assert [o for o in m['objects'] if o['kind']==kind]==[o for o in old['objects'] if o['kind']==kind],kind
assert m['terraceRevision42']==old['terraceRevision42']
assert m['solarRevision36']==old['solarRevision36']
for o in m['objects']:
 if 's' in o:assert all(math.isfinite(x) and x>0 for x in o['s'])
print('PASS: four aligned 4 ft windows, 6 ft cap, 100 mm beam separation, no solid geometry intersects glazing; all stairs/landings, furniture, columns, canopy/solar, screens/grills, lift, finishes and ground floor preserved.')
