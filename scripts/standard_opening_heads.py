"""Apply the common finished opening head after wall and frame coordination."""
from copy import deepcopy
from math import pi

HEAD = 2.286
EPS = 1e-6


def close(a, b):
    return abs(a - b) < EPS


def edge(obj, axis, sign):
    return obj['p'][axis] + sign * obj['s'][axis] / 2


def set_bottom(obj, y):
    top = edge(obj, 1, 1)
    obj['p'][1], obj['s'][1] = (top + y) / 2, top - y
    assert obj['s'][1] > 0


def change_top(obj, delta):
    obj['p'][1] += delta / 2
    obj['s'][1] += delta


def translate(obj, delta):
    if 'p' in obj:
        obj['p'][1] += delta
    for vertex in obj.get('vertices', []):
        vertex[1] += delta


def apply(model):
    objects = model['objects']
    levels = model['levels']
    granite = model['fourSideGraniteOpenings']['openings']
    rows = []

    def opening(name, floor, p, axis, width, height, lined=False):
        old_top = p[1] + height / 2
        new_top = levels[floor] + HEAD
        bottom = old_top - height
        delta = new_top - old_top
        normal = 2 - axis
        frames = [obj for obj in objects if obj['floor'] == floor
                  and obj['kind'] == 'opening' and obj['name'] == name + ' frame'
                  and close(obj['p'][normal], p[normal])
                  and abs(obj['p'][axis] - p[axis]) <= width / 2 + EPS]
        assert len(frames) >= 4, (name, floor, len(frames))
        for obj in frames:
            if close(obj['p'][1], old_top):
                translate(obj, delta)
            elif close(obj['p'][1], p[1]):
                change_top(obj, delta)

        headers = [obj for obj in objects if obj['floor'] == floor
                   and obj.get('wallSpecification') and obj['kind'] in ('structure', 'partition')
                   and close(obj['p'][axis], p[axis]) and close(obj['s'][axis], width)
                   and abs(obj['p'][normal] - p[normal]) < .065
                   and close(edge(obj, 1, -1), old_top)]
        assert len(headers) == 1, (name, floor, [o['name'] for o in headers])
        header, = headers
        set_bottom(header, new_top)
        for vertex in header.get('vertices', []):
            if close(vertex[1], old_top + .02):
                vertex[1] += delta
        for finish in objects:
            if (finish['floor'] == floor and finish['kind'] == 'exterior-finish'
                    and finish['name'].endswith(' • ' + header['name'])
                    and close(finish['p'][axis], p[axis]) and close(finish['s'][axis], width)
                    and abs(finish['p'][normal] - p[normal]) < .18
                    and (close(edge(finish, 1, -1), old_top)
                         or (lined and close(edge(finish, 1, -1), old_top+.02)))):
                set_bottom(finish, edge(finish, 1, -1) + delta)
                for vertex in finish.get('vertices', []):
                    if close(vertex[1], old_top + .02):
                        vertex[1] += delta

        rows.append(dict(name=name, floor=floor, axis=axis, center=p[:], width=width,
                         sill=bottom-levels[floor], oldHead=old_top-levels[floor], head=HEAD))
        return delta

    revised_windows = {}
    for i, aperture in enumerate(granite, 1):
        label = aperture['name'].split(' • ')[0]
        if (label == 'V1' or any(x in label.lower() for x in
                ('vent', 'west stair', 'dining', 'sit-out north', 'fw1'))):
            continue
        f, p, axis, w, h = (aperture[k] for k in ('floor', 'p', 'axis', 'width', 'height'))
        pane, = [o for o in objects if o['floor'] == f and o['name'] == aperture['name']
                 and o.get('p') == p]
        old_name = aperture['name']
        delta = opening(label, f, p, axis, w, h, lined=True)
        change_top(pane, delta)
        aperture['p'] = pane['p'][:]
        aperture['height'] = pane['s'][1]
        if 'finishedHeight' in aperture:
            aperture['finishedHeight'] = pane['s'][1]
        if 'revealCenter' in aperture:
            aperture['revealCenter'][1] += delta/2
        if ' • ' in pane['name']:
            pane['name'] = f"{label} • {w:.3f} × {pane['s'][1]:.3f} m"
            aperture['name'] = pane['name']
        revised_windows[f, old_name] = pane['name']
        for reveal in objects:
            if not reveal['name'].startswith(f'Granite G{i:02} '):
                continue
            role = reveal['name'].split(' · ')[0].split(' ', 2)[2]
            if role.startswith('jamb'):
                change_top(reveal, delta)
            elif role == 'head':
                translate(reveal, delta)
            reveal['name'] = f'Granite G{i:02} {role} · {aperture["name"]}'

    for pane in objects:
        label = pane['name'].split(' • ')[0]
        if label not in ('D1', 'D2') or pane['kind'] != 'opening' or pane['mat'] != 'wood' or ' • ' not in pane['name']:
            continue
        axis = 0 if pane['s'][0] > pane['s'][2] else 2
        delta = opening(label, pane['floor'], pane['p'], axis, pane['s'][axis], pane['s'][1])
        change_top(pane, delta)
        pane['name'] = f"{label} • {pane['s'][axis]:.3f} × {pane['s'][1]:.3f} m"

    for floor, label, leaf_prefix, normal_value in (
        (0, 'Living garden door', 'Living garden door outward-open leaf', None),
        (1, 'D1', 'Bedroom 1 entrance door |', model['buildingOrigin'][0] + 3.475),
    ):
        rails = sorted((o for o in objects if o['floor'] == floor and o['name'] == label + ' frame'
                        and o['s'][1] > 2 and (normal_value is None or close(o['p'][0], normal_value))),
                       key=lambda o: o['p'][2])
        a, b = rails
        p = [a['p'][0], a['p'][1], (a['p'][2]+b['p'][2])/2]
        delta = opening(label, floor, p, 2, b['p'][2]-a['p'][2], a['s'][1])
        leaf = next(o for o in objects if o['name'].startswith(leaf_prefix))
        change_top(leaf, delta)

    # Keep coordinated shades elsewhere and move those with insufficient head clearance.
    utility_shade_rise = .206
    raise_shades = {'R46 East chajja 01': .186, 'R46 South chajja 04': .2716,
                    'R46 East chajja 08 • continuous': .186, 'R46 South chajja 10': .186,
                    'R46 West chajja 12': .186, 'R46 East chajja 16 • continuous': .186,
                    'R46 South chajja 18': .186, 'R46 West chajja 19': .186,
                    'R46 West chajja 20': .186, 'South utility door chajja': utility_shade_rise}
    for obj in objects:
        if obj['kind'] == 'chajja' and obj['name'] in raise_shades:
            translate(obj, raise_shades[obj['name']])
    model['southUtilityDoorChajja']['soffitAtWall'] += utility_shade_rise
    shade_data = model['chajjaRevision46']
    for row in shade_data['windows']:
        key = row['floor'], row['name']
        if key in revised_windows:
            row.update(name=revised_windows[key], head=levels[row['floor']]+HEAD)
    for i, group in enumerate(shade_data['groups'], 1):
        suffix = ' • continuous' if len(group['windows']) > 1 else ''
        shade_name = f"R46 {group['side'].title()} chajja {i:02d}{suffix}"
        group['undersideAtWall'] += raise_shades.get(shade_name, 0)
        group['windows'] = [revised_windows.get((group['floor'], n), n) for n in group['windows']]
        group['head'] = max(row['head'] for row in shade_data['windows']
                            if row['floor'] == group['floor'] and row['name'] in group['windows'])

    # The paired pooja leaves retain their swing and clearance to the frame.
    pooja_head = next(o for o in objects if o['name'] == 'Pooja west double-door head')
    delta = levels[0] + HEAD - edge(pooja_head, 1, -1)
    translate(pooja_head, delta)
    for obj in objects:
        if obj['name'] == 'Pooja west double-door jamb' or obj['name'].startswith('Pooja west hinged door leaf'):
            change_top(obj, delta)
        elif obj['name'] == 'Pooja double-door inlay':
            obj['p'][1] = .62 + (obj['p'][1] - .62) * ((2.86+delta)/2.86)
    model['pooja']['westDoors'].update(height=2.86+delta, finishedHeadAboveFFL=HEAD)

    # Retain the wet-room panel aperture and deck threshold. The west-hinged
    # leaf is shown open to the north, away from the living-room doorway.
    powder_header = next(o for o in objects if o['name'] == 'R26 Powder north panel door header')
    powder_leaf = next(o for o in objects if o['name'] == 'R26 Powder north sliding door open')
    powder_handle = next(o for o in objects if o['name'] == 'R26 Powder sliding door handle')
    objects.remove(next(o for o in objects if o['name'] == 'R26 Powder north sliding track'))
    threshold = edge(powder_leaf, 1, -1)
    new_top = levels[0] + HEAD
    frame_head_depth = .024
    set_bottom(powder_header, new_top + frame_head_depth)
    frame_head = deepcopy(powder_header)
    frame_head.update(name='R26 Powder hinged door frame head', kind='opening', mat='trim')
    frame_head.pop('wallSpecification', None)
    frame_head['p'][1] = new_top + frame_head_depth/2
    frame_head['s'][1] = frame_head_depth
    objects.append(frame_head)
    width = powder_header['s'][0]
    hinge_x = edge(powder_header, 0, 1) - .025
    hinge_z = edge(powder_header, 2, 1) + .02
    leaf_width = width - .055
    leaf_height = new_top - threshold - .025
    powder_leaf.update(name='R26 Powder north hinged door open',
                       p=[hinge_x, threshold + .015 + leaf_height/2, hinge_z + leaf_width/2],
                       s=[leaf_width, leaf_height, .035], rot=-pi/2)
    powder_handle.update(name='R26 Powder hinged door handle',
                         p=[hinge_x-.03, threshold+1, hinge_z+leaf_width-.065])
    for direction in (-1, 1):
        jamb = deepcopy(frame_head)
        face = edge(powder_header, 0, direction)
        jamb.update(name='R26 Powder hinged door frame jamb', kind='opening',
                    p=[face+direction*.018, (threshold+new_top)/2, powder_header['p'][2]],
                    s=[.036, new_top-threshold, powder_header['s'][2]+.004])
        objects.append(jamb)
    model['exteriorRevision26']['powderRoom'].update(
        door='west-jamb outward hinged', thresholdAboveHouseFFL=threshold-levels[0],
        finishedHeadAboveHouseFFL=HEAD,
    )

    # Lift landing apertures use the same house-FFL head datum. The ground
    # threshold remains on the raised approach, so its opening is shorter.
    for floor, level in enumerate(levels):
        parts = [o for o in objects if o['floor'] == floor and o['name'] in (
            'R90 lift door jamb', 'R90 lift door leaf', 'R90 lift door header')]
        assert len(parts) == 5
        top = level + HEAD
        for obj in parts:
            if obj['name'] == 'R90 lift door header':
                translate(obj, top - edge(obj, 1, -1))
            else:
                change_top(obj, top - edge(obj, 1, 1))
    model['liftSteelRevision90'].update(doorMM=[800, 2286], groundDoorHeightMM=2262,
                                       doorHeadAboveHouseFFLMM=2286)
    model['guestBedroomRevision']['entryDoor']['height'] = HEAD
    model['guestBedroomRevision']['westDoor']['height'] = HEAD
    for key in ('southWindow', 'westWindow'):
        model['guestBedroomRevision'][key]['height'] = HEAD - .9
    model['kitchenRevision']['utilityDoor']['height'] = HEAD
    model['kitchenRevision']['eastWindow']['height'] = HEAD - 1.1
    model['kitchenRevision']['southWindow']['size'][1] = HEAD - 1.1
    model['drawingWindow']['heightMetres'] = HEAD - .9
    model['kitchenWindowCounterClearance']['laterRevision'] = 'Both kitchen sills remain 1100 mm. Finished heads are 2286 mm.'
    for direction in ('north', 'west'):
        model['bedroom1Windows5ft3ft'][direction+'SizeMM'][1] = 1386
        model['bedroom1Revision37'][direction+'Window']['size'][1] = HEAD-.9
    model['upperSitoutWindows']['size'][1] = HEAD-.9
    model['secondFloorOpenLoungeWestWindowMatch']['height'] = HEAD-.9

    model['standardOpeningHeads'] = dict(
        headAboveFinishedFloor=HEAD, revisedMasonryOpenings=rows,
        liftDoorCoordination='Confirm 2286 mm heads and landing door packages with lift supplier.',
        powderDoorCoordination='Confirm outward swing and full-width steel frame/header detailing.',
    )
    model['notes'].insert(0, '17 November 2026: selected doors and windows have 2286 mm finished heads above their storey FFL. Powder doorway is outward hinged at the west jamb and retains the +24 mm deck threshold. North balcony pairs, main entrance, dining bay, stair glazing and vents retain their heads.')
