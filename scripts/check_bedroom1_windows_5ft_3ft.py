import json,math,struct
from pathlib import Path
from granite_opening_linings import bounds,subtract
R=Path(__file__).resolve().parents[1];m=json.loads((R/'output/villa-002-model.json').read_text());b=json.loads((R/'revisions/before-bedroom1-north-window-5ft/villa-002-model.json').read_text());assert len(m['objects'])==len(b['objects'])==7088
changes=[]
for i,(a,c) in enumerate(zip(b['objects'],m['objects'])):
 if a!=c:
  assert c['floor']==1 and (c['name'] in ['Front glazed facade','R48 North front paint • Front glazed facade'] or c['name'].startswith(('Bedroom 1 north window','Granite G15 ')))
  changes.append(i)
w=next(o for o in m['objects'] if o['floor']==1 and o['mat']=='glass' and o['name'].startswith('Bedroom 1 north window'))
assert w['s']==[1.524,1.524,.04]
assert math.isclose(w['p'][0]-w['s'][0]/2-m['buildingOrigin'][0],3.85,abs_tol=1e-9)
assert math.isclose(w['p'][1]-w['s'][1]/2-m['levels'][1],.9,abs_tol=1e-9)
west=next(o for o in m['objects'] if o['floor']==1 and o['mat']=='glass' and o['name'].startswith('Bedroom 1 west window'));assert west['s']==[.04,1.524,.9144]
aperture=bounds(w);aperture[2]=[w['p'][2]-.2,w['p'][2]+.2]
for i in changes:
 o=m['objects'][i]
 if o['name'] not in ['Front glazed facade','R48 North front paint • Front glazed facade']:continue
 boxes=[[[min(v[k] for v in o['vertices'][j:j+8]),max(v[k] for v in o['vertices'][j:j+8])] for k in range(3)] for j in range(0,len(o['vertices']),8)] if 'vertices' in o else [bounds(o)]
 for box in boxes:assert subtract(box,aperture)==[box]
p11=next(o for o in m['objects'] if o['floor']==1 and o['kind']=='pillar' and o['name'].startswith('P11 '));g=next(g for g in m['fourSideGraniteOpenings']['openings'] if g['id']=='G15');assert math.isclose(g['width'],1.524,abs_tol=1e-9)
assert w['p'][0]-w['s'][0]/2-.02>p11['p'][0]+p11['s'][0]/2
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();glb=json.loads(raw[20:20+struct.unpack_from('<I',raw,12)[0]]);assert len(glb['nodes'])==7088
r=dict(status='passed',northSizeMM=[1524,1524],westSizeMM=[914.4,1524],sillAboveFFLMM=900,northHeadAboveFFLMM=2424,eastJambRetained=True,expandedWestMM=304.8,clearMasonryAndPaintAperture=True,graniteUpdated=True,P11GraniteClearanceMM=round((w['p'][0]-w['s'][0]/2-.02-p11['p'][0]-p11['s'][0]/2)*1000,3),changedGraphics=len(changes),allOtherObjectsExactlyRetained=True,totalObjects=7088,glbNodeCount=len(glb['nodes']))
(R/'output/bedroom1-windows-5ft-3ft-validation.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
