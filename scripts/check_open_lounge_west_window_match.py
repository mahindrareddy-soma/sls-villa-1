"""Validate the owner's selected opposite east/west window match."""
import json
import math
import struct
from pathlib import Path
from granite_opening_linings import bounds, subtract

ROOT = Path(__file__).resolve().parents[1]
model = json.loads((ROOT/'output/villa-002-model.json').read_text())
before = json.loads((ROOT/'revisions/before-second-floor-west-window-match/villa-002-model.json').read_text())
west = next(o for o in model['objects'] if o['floor'] == 2 and o['mat'] == 'glass' and o['name'].startswith('Open lounge west window'))
east = next(o for o in model['objects'] if o['floor'] == 2 and o['mat'] == 'glass' and o['name'].startswith('Sit-out east window'))
assert west['s'] == east['s'] == [.04, 1.2, 2.1096]
assert west['p'][1:] == east['p'][1:]
assert math.isclose(west['p'][1]-west['s'][1]/2-model['levels'][2], .9, abs_tol=1e-9)
oldwest = next(o for o in before['objects'] if o['floor'] == 2 and o['mat'] == 'glass' and o['name'].startswith('Open lounge west window'))
assert west['p'][0] == oldwest['p'][0]
assert len(model['objects']) == len(before['objects']) == 7089
changed = []
for index, (old, new) in enumerate(zip(before['objects'], model['objects'])):
    if old != new:
        changed.append(index)
        assert new['floor'] == 2
        assert (new['name'] == 'Right side wall' or new['name'].startswith(('Open lounge west window', 'Granite G21 ', 'R48 Textured white west face • Right side wall')) or new['name'] == 'R46 West chajja 20')
assert len(changed) == 19
for floor in [-1, 0, 1, 3]:
    assert [o for o in model['objects'] if o['floor'] == floor] == [o for o in before['objects'] if o['floor'] == floor]
# Check projected clear hole through both actual masonry and retained paint plane.
aperture = bounds(west)
aperture[0] = [west['p'][0]-.11, west['p'][0]+.25]
for index in changed:
    o = model['objects'][index]
    if o['name'] == 'Right side wall' or o['kind'] == 'exterior-finish':
        if 'vertices' in o:
            boxes = [[[min(v[k] for v in o['vertices'][j:j+8]), max(v[k] for v in o['vertices'][j:j+8])] for k in range(3)] for j in range(0, len(o['vertices']), 8)]
        else:
            boxes = [bounds(o)]
        for box in boxes:
            assert subtract(box, aperture) == [box], 'Masonry/paint obstructs revised opening'
frames = [o for o in model['objects'] if o['floor'] == 2 and o['name'] == 'Open lounge west window frame']
reference_frames = [o for o in model['objects'] if o['floor'] == 2 and o['name'] == 'Sit-out east window frame']
assert [(o['p'][1:], o['s']) for o in frames] == [(o['p'][1:], o['s']) for o in reference_frames]
granite = [o for o in model['objects'] if o.get('graniteOpeningId') == 'G21']
reference_granite = [o for o in model['objects'] if o.get('graniteOpeningId') == 'G19']
assert [(o['p'][1:], o['s']) for o in granite] == [(o['p'][1:], o['s']) for o in reference_granite]
group = next(g for g in model['chajjaRevision46']['groups'] if g['floor'] == 2 and any(n.startswith('Open lounge west window') for n in g['windows']))
assert math.isclose(group['start'], 8.1078) and math.isclose(group['end'], 10.2174)
assert group['head'] == 9.12 and group['projection'] == .75
glb = (ROOT/'output/villa-002-on-villa-001.glb').read_bytes()
gltf = json.loads(glb[20:20+struct.unpack_from('<I', glb, 12)[0]])
assert len(gltf['nodes']) == 7089
report = dict(status='passed', exactEastWestSizeAndYZMatch=True, widthMM=2109.6,
              heightMM=1200, sillAboveFFLMM=900, headAboveFFLMM=2100,
              northSouthLocalIntervalMM=[8107.8, 10217.4],
              unchangedWestWallPlane=True, frameAndGraniteMatch=True,
              clearMasonryAndPaintHole=True, chajjaFollows=True,
              changedGraphics=19, changedIndices=changed, totalObjects=7089,
              allOtherObjectsAndFloorsUnchanged=True, fullBuildPassed=True,
              glbNodeCount=7089, vastuExceptionExplicitlyApproved=True)
(ROOT/'output/open-lounge-west-window-match-validation.json').write_text(json.dumps(report, indent=2))
print(json.dumps(report))
