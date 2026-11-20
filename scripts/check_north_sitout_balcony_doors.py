"""Verify the current continuous balcony door/window assemblies."""
from hashlib import sha256
import json
from math import isclose
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'output'
model_path = OUT / 'villa-002-model.json'
model = json.loads(model_path.read_bytes())
plan = json.loads((OUT / 'opening-plans/opening-plan-data.json').read_bytes())
assert plan['sourceSHA256'] == sha256(model_path.read_bytes()).hexdigest()
ox, oz = model['buildingOrigin']
checks = []
for row in model['northSitoutBalconyEntrances']['floors']:
    floor = row['floor']
    cols = {c['name']: c for c in plan['columns'] if c['floor'] == floor}
    openings = {o['name']: o for o in plan['openings'] if o['floor'] == floor}
    door = openings['Sit-out north balcony entrance']
    window = openings['Sit-out north fixed window']
    p10_face = cols['P10']['x'] + cols['P10']['w'] / 2
    p11_face = cols['P11']['x'] - cols['P11']['w'] / 2
    assert isclose(window['start'] - p10_face, .1524)
    assert isclose(p11_face - door['end'], .2286)
    assert isclose(window['end'], door['start'])
    assert isclose(window['sill'], .9) and isclose(door['doorModuleHead'], 2.4)
    assert isclose(window['width'], 1.3126) and isclose(door['width'], .9214)

    objects = [o for o in model['objects'] if o['floor'] == floor]
    mullion, = [o for o in objects if o['name'] == 'North sit-out balcony shared window and door mullion']
    head, = [o for o in objects if o['name'] == 'North sit-out balcony continuous head aluminium rail']
    assert isclose(mullion['p'][0] - ox, door['start'])
    assert isclose(head['p'][0] - ox - head['s'][0] / 2, window['start'])
    assert isclose(head['p'][0] - ox + head['s'][0] / 2, door['end'])
    for opening in (door, window):
        min_x = ox + opening['start']
        max_x = ox + opening['end']
        min_y = model['levels'][floor] + opening['sill']
        max_y = model['levels'][floor] + opening['head']
        for obj in objects:
            if obj['name'] != 'Front glazed facade' and not (
                obj['kind'] == 'exterior-finish' and
                (obj['name'].startswith('North sit-out balcony ') or
                 obj['name'].endswith('Front glazed facade'))
            ):
                continue
            if 'vertices' in obj:
                verts = obj['vertices']
                boxes = [
                    [(min(v[k] for v in verts[i:i+8]), max(v[k] for v in verts[i:i+8])) for k in (0, 1)]
                    for i in range(0, len(verts), 8)
                ]
            else:
                boxes = [[(obj['p'][k]-obj['s'][k]/2, obj['p'][k]+obj['s'][k]/2) for k in (0, 1)]]
            for (left, right), (bottom, top) in boxes:
                assert min(max_x, right) - max(min_x, left) <= 1e-8 or min(max_y, top) - max(min_y, bottom) <= 1e-8, obj['name']
    checks.append({
        'floor': floor, 'p10GapMM': 152.4, 'p11GapMM': 228.6, 'windowMM': [1312.6, 1850],
        'doorBayMM': [921.4, 2750], 'sharedMullion': True,
        'modeledLeafClearanceAt90MM': round(row['door']['modeledClearWidthAt90'] * 1000, 1),
    })

result = {'status': 'passed', 'sourceSHA256': plan['sourceSHA256'], 'floors': checks}
(OUT / 'north-sitout-balcony-doors-validation.json').write_text(json.dumps(result, indent=2))
print(json.dumps(result))
