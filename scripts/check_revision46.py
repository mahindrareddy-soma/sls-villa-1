from pathlib import Path
import json, math
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'output/villa-002-model.json').read_text())
before=json.loads((root/'revisions/revision-45-before-chajjas/villa-002-model.json').read_text())
new=[o for o in m['objects'] if o.get('kind')=='chajja']
assert [o for o in m['objects'] if o.get('kind')!='chajja']==before['objects'], 'Existing geometry changed'
r=m['chajjaRevision46'];groups=r['groups'];windows=r['windows']
assert len(new)==len(groups)==22
assert len(windows)==24
assert len([g for g in groups if len(g['windows'])==2])==2
assert sum('west stair window' in w['name'] for w in windows)==4
assert all(g['side'] in ['east','west','south'] for g in groups)
for o,g in zip(new,groups):
 assert g['projection']==(.6 if g['side']=='east' else .75)
 assert all(math.isfinite(v) for p in o['vertices'] for v in p)
 axis=2 if g['side']=='south' else 0
 assert abs(abs(o['vertices'][2][axis]-o['vertices'][1][axis])-(g['projection']+.03))<1e-8
 assert abs(o['vertices'][0][1]-g['head']-.1225)<1e-8
 if len(g['windows'])==2:assert abs(g['span'][1]-g['span'][0]-4.6404)<1e-8
assert m['rooms']==before['rooms']
print(f'PASS: {len(new)} chajjas cover {len(windows)} windows/vents; north excluded; all existing geometry preserved.')
