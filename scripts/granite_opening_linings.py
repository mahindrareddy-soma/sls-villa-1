"""Four-sided granite reveals, applied after final wall/opening coordination."""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEY = 'fourSideGraniteOpenings'
THICKNESS = .020


def bounds(o):
    return [[p-s/2, p+s/2] for p, s in zip(o['p'], o['s'])]


def subtract(box, cutter):
    lo = [max(a[0], b[0]) for a, b in zip(box, cutter)]
    hi = [min(a[1], b[1]) for a, b in zip(box, cutter)]
    if any(b-a < 1e-8 for a, b in zip(lo, hi)):
        return [box]
    remainder = copy.deepcopy(box)
    pieces = []
    for axis in range(3):
        if remainder[axis][0] < lo[axis]-1e-8:
            piece = copy.deepcopy(remainder)
            piece[axis][1] = lo[axis]
            pieces.append(piece)
        if remainder[axis][1] > hi[axis]+1e-8:
            piece = copy.deepcopy(remainder)
            piece[axis][0] = hi[axis]
            pieces.append(piece)
        remainder[axis] = [lo[axis], hi[axis]]
    return pieces


def mesh_boxes(o, boxes):
    vertices, faces = [], []
    for b in boxes:
        n = len(vertices)
        vertices.extend([[b[0][x], b[1][y], b[2][z]]
                         for x, y, z in [(0,0,0),(1,0,0),(1,1,0),(0,1,0),
                                         (0,0,1),(1,0,1),(1,1,1),(0,1,1)]])
        faces.extend([[n+i for i in f] for f in
                      [[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]])
    o.update(vertices=vertices, faces=faces, graniteRevealRecess=True)


def apply(model):
    if model.get(KEY):
        return
    objects = model['objects']
    openings = []
    for index, o in enumerate(objects):
        name = o['name']
        # SD1 is a sliding door; transoms belong to the excluded door assembly.
        if (o['kind'] == 'opening' and o['mat'] == 'glass'
                and not any(s in name.lower() for s in ['door', 'transom', 'casement open'])
                and not name.startswith('SD1')):
            axis = 0 if o['s'][0] > o['s'][2] else 2
            openings.append(dict(name=name, floor=o['floor'], axis=axis,
                                 p=o['p'][:], width=o['s'][axis], height=o['s'][1],
                                 sourceIndex=index))
    # Recover the stationary opening, rather than the rotated casement sash.
    rails = [o for o in objects if o['name'] == 'R45 Entry casement frame' and o['s'][1] < .1]
    if rails:
        low, high = sorted(rails, key=lambda o:o['p'][1])
        openings.append(dict(name='R45 Entry casement', floor=0, axis=0,
                             p=[low['p'][0], (low['p'][1]+high['p'][1])/2, low['p'][2]],
                             width=low['s'][0], height=high['p'][1]-low['p'][1]))
    rails = [o for o in objects if o['name'] == 'Pooja east vent frame' and o['s'][1] < .1]
    low, high = sorted(rails, key=lambda o:o['p'][1])
    openings.append(dict(name='Pooja east vent', floor=0, axis=2,
                         p=[low['p'][0], (low['p'][1]+high['p'][1])/2, low['p'][2]],
                         width=low['s'][2], height=high['p'][1]-low['p'][1]))
    for title in ['Bathroom', 'Powder room']:
        host = next(o for o in objects if o['name'] == f'R26 {title} west panel below vent')
        b = bounds(host)
        openings.append(dict(name=f'R26 {title} high ventilation opening', floor=0, axis=2,
                             p=[host['p'][0], b[1][1]+.175, host['p'][2]],
                             width=host['s'][2], height=.350, depth=host['s'][0]))
    model['materials']['graniteOpening'] = [.20, .215, .225, 1]
    stones = []
    for number, opening in enumerate(openings, 1):
        axis = opening['axis']
        normal = 2 if axis == 0 else 0
        center = opening['p'][:]
        # Dining fixed lights share the existing east wall's reveal plane.
        if opening['name'].startswith('R49 Dining'):
            center[normal] -= .0266
        depth = opening.get('depth', .2032)
        w, h, t = opening['width'], opening['height'], THICKNESS
        opening.update(id=f'G{number:02d}', depth=depth, thickness=t,
                       revealCenter=center[:], finishedWidth=w, finishedHeight=h)
        for side, along, vertical, span, height in [
                ('jamb A', -w/2-t/2, 0, t, h),
                ('jamb B', w/2+t/2, 0, t, h),
                ('sill', 0, -h/2-t/2, w+2*t, t),
                ('head', 0, h/2+t/2, w+2*t, t)]:
            p = center[:]
            p[axis] += along
            p[1] += vertical
            size = [0, height, 0]
            size[axis], size[normal] = span, depth
            stones.append(dict(name=f"Granite {opening['id']} {side} · {opening['name']}",
                               p=p, s=size, rot=0, floor=opening['floor'], kind='opening',
                               mat='graniteOpening', graniteOpeningId=opening['id'],
                               graniteSide=side,
                               specification='20 mm charcoal granite reveal allowance; finish/joints/fixings to be detailed'))
    # Rebate adjacent masonry/render instead of reducing the retained opening.
    # Structural slabs, beams, columns, frames, glazing and grills are untouched.
    cutters = [bounds(s) for s in stones]
    recessed = []
    for index, o in enumerate(objects):
        if (not ('p' in o and 's' in o) or o.get('rot') or o.get('quat') or 'vertices' in o
                or not (o.get('wallSpecification') or o['kind'] == 'exterior-finish')):
            continue
        original = bounds(o)
        pieces = [original]
        for cutter in cutters:
            pieces = [p for b in pieces for p in subtract(b, cutter)]
        if pieces != [original]:
            assert pieces, f'Unexpected full removal: {o["name"]}'
            mesh_boxes(o, pieces)
            recessed.append(index)
    objects.extend(stones)
    model[KEY] = dict(status='implemented', thickness=THICKNESS,
                      material='charcoal granite; visual finish allowance',
                      openingCount=len(openings), stonePieces=len(stones), openings=openings,
                      rebatedMasonryAndFinishIndices=recessed,
                      excluded='All doors including SD1, lift doors, gates and door-associated transoms; open screens/railings are not wall apertures',
                      retained='Opening positions, finished widths/heights, sill/head datums, glass, frames, grills, chajjas, RCC, lift and stairs',
                      detailing='Granite is recessed into adjacent masonry/render; at full-height fixed glazing the sill occupies the existing floor-finish edge zone. Bedding, joints, waterproofing, drip and head-piece restraint require detailing; 20 mm is a modeling allowance.',
                      vastuReview='Finish-only change at existing approved openings; no direction, area or room-use change and no new traditional directional exception identified. Traditional guidance is not scientific certification.')
    model['notes'].insert(0, f'Four-sided granite: {len(openings)} non-door openings lined with 20 mm charcoal-granite sill/head/both jambs; doors and associated transom unchanged. Retained finished opening dimensions and all existing sill datums; adjacent masonry/render rebated. No new traditional directional Vastu exception identified.')


if __name__ == '__main__':
    import sys
    sys.path.insert(0, str(ROOT))
    from scripts.finalize_lift_villa import export_current_villa
    model = json.loads((ROOT/'output/villa-002-model.json').read_text())
    apply(model)
    export_current_villa(model)
    print(json.dumps({k:model[KEY][k] for k in ['openingCount', 'stonePieces']}))
