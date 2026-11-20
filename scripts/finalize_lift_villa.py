"""Integrate the owner-finalized lift layout; specify brick without recoloring."""
from pathlib import Path
import copy, csv, json, math, struct

ROOT = Path(__file__).resolve().parent.parent
LIFT = ROOT / 'output/lift-procurement-model/lift-balcony-procurement-model.json'

def apply_finalized_villa(metadata):
    lift = json.loads(LIFT.read_text())
    if not lift.get('ownerFinalizedLayout'):
        return
    retained = [o for o in metadata['objects'] if not (o.get('liftAssembly100') or o.get('liftContext100'))]
    # Location-only wall planes are replaced by the actual villa masonry, avoiding
    # duplicate red reference surfaces over the owner's unchanged wall finishes.
    assembly = [copy.deepcopy(o) for o in lift['objects'] if o.get('procurementCategory100') != 'brick-reference']
    assembly = [o for o in assembly if not o['name'].startswith('Red-brick lower wall — LOCATION REFERENCE')]
    metadata['objects'][:] = retained + assembly
    metadata['materials'].update(copy.deepcopy(lift['materials']))
    for key in ['liftSupportProcurement100', 'mainSteelTakeoff101', 'lowerS1RCCSupportRevision',
                'eastCornerSupportRevision', 's4PlinthDeckJoinRevision', 'solidGroundLandingRevision',
                'fullDepthLandingS4AnchorRevision', 'uniformPlinthRevision',
                'cementBoardIndependentRoofRevision', 'waterproofCoverNEDrainRevision']:
        if key not in lift:
            continue
        metadata[key] = copy.deepcopy(lift[key])
        if isinstance(metadata[key], dict) and 'mainVillaModified' in metadata[key]:
            metadata[key]['mainVillaModified'] = True
    count = 0
    for o in metadata['objects']:
        masonry = (o['mat'] == 'wall' or
                   o['kind'] == 'terrace-wall' and 'lintel' not in o['name'].lower() or
                   o['mat'] == 'panel26' and o['kind'] == 'structure')
        if not masonry:
            continue
        o['wallSpecification'] = {
            'material': 'Red-brick masonry',
            'finish': 'Retain existing modeled paint, render and finish color',
            'thickness': 'Retain modeled wall thickness; masonry build-up/detailing pending',
            'structuralRole': 'No lift or steel support reactions assigned to masonry',
        }
        count += 1
    metadata['wallMaterialSpecification'] = {
        'material': 'Red-brick masonry', 'specifiedObjects': count,
        'scope': 'Solid villa walls, solid parapets/boundaries and wet-room walls; terracotta open screens and RCC retained',
        'colorChange': False, 'geometryChange': False,
    }
    metadata['finalizedLiftIntegration'] = {
        'source': 'output/lift-procurement-model/lift-balcony-procurement-viewer.html',
        'sourceObjects': len(lift['objects']), 'integratedObjects': len(assembly),
        'omittedLocationOnlyWallPlanes': len(lift['objects']) - len(assembly),
        'status': 'Owner-finalized architectural layout; engineering and supplier validation pending',
        'vastu': 'Existing approved northern footprint and arrangement retained; no new directional exception identified',
    }
    metadata['revision'] = 'latest-steel-lift-roof-waterproof-drainage-integrated' if lift.get('waterproofCoverNEDrainRevision') else '102-finalized-steel-lift-integrated-red-brick-wall-specs'
    if lift.get('waterproofCoverNEDrainRevision'):
        note_latest = 'Latest house update: integrated current steel lift including dedicated lift-only support beam, independent NE-falling PUF roof, cement-board secondary enclosure, waterproof walkway covers and shared NE roof/floor drainage. Existing red-brick wall specifications and house finishes retained. All engineering/supplier/TBD qualifications remain.'
        if note_latest not in metadata['notes']:
            metadata['notes'].insert(0, note_latest)
    note = 'R102: current isolated steel lift integrated into villa; continuous +624 mm plinth, S4 base anchorage and terrace termination, lower S1 omitted, existing 452 mm overall RCC beams. Solid wall specifications updated to red-brick masonry with all existing colors/finishes retained. Engineering details remain pending.'
    if note not in metadata['notes']:
        metadata['notes'].insert(0, note)

def export_current_villa(metadata):
    # Reuse the repository's standard geometry exporter for JSON/GLB parity.
    source = (ROOT / 'build_model.py').read_text()
    code = source[source.index('verts=[[-.5'):source.index('# Geometric checks with independent')]
    env = dict(metadata=metadata, objects=metadata['objects'], materials=metadata['materials'],
               OUT=ROOT / 'output', math=math, struct=struct, json=json)
    exec(code, env)
    (ROOT / 'output/villa-002-model.json').write_text(json.dumps(metadata, separators=(',', ':')))

if __name__ == '__main__':
    m = json.loads((ROOT / 'output/villa-002-model.json').read_text())
    apply_finalized_villa(m)
    export_current_villa(m)
    with (ROOT / 'output/wall-material-specifications.csv').open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['Wall', 'Floor', 'Material specification', 'Display material / color retained', 'Thickness / build-up'])
        for o in m['objects']:
            if o.get('wallSpecification'):
                w.writerow([o['name'], o['floor'], 'Red-brick masonry', o['mat'], o['wallSpecification']['thickness']])
    print(json.dumps({'villaObjects': len(m['objects']), 'lift': m['finalizedLiftIntegration'], 'walls': m['wallMaterialSpecification']}))
