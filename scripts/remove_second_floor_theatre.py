"""Owner's second-floor open-area revision, before granite reveal generation."""
KEY = 'secondFloorTheatreRemoval'


def apply(model):
    if model.get(KEY):
        return
    px, pz = model['buildingOrigin']
    removed = []
    retained = []
    renamed = []
    for o in model['objects']:
        name = o['name']
        remove = False
        if o.get('floor') == 2:
            remove = (name.startswith('Theatre ') or name.startswith('SD1')
                      or name in ['Home theatre entrance', 'Sit-out room separation'])
            if (o['kind'] == 'opening' and name.startswith('D1') and 'p' in o
                    and abs(o['p'][0] - px - 3.475) < 1e-7
                    and 6.097 < o['p'][2] - pz < 7.562):
                remove = True
        if remove:
            removed.append(o.copy())
            continue
        if o.get('floor') == 2 and name.startswith('Home theatre'):
            new_name = ('Second-floor stair-side partition' if name == 'Home theatre rear'
                        else name.replace('Home theatre', 'Open lounge', 1))
            o['name'] = new_name
            renamed.append(dict(before=name, after=new_name))
        retained.append(o)
    assert len(removed) == 26, f'Unexpected theatre removal scope: {len(removed)}'
    model['objects'][:] = retained
    room = next(r for r in model['rooms'] if r['floor'] == 2 and r['name'] == 'Home theatre')
    room['name'] = 'Open lounge'
    # Match the two old partition footprints with the adjacent floor finish.
    # Existing floor graphic remains; two same-level strips fill the removed wall line.
    floor = next(o for o in retained if o['floor'] == 2 and o['name'] == 'Open lounge flooring')
    for a, b, label in [(6.097, 7.562, 'entrance partition'), (7.562, 10.987, 'slider partition')]:
        retained.append(dict(name='Open lounge floor infill · former ' + label,
                             p=[px+3.475, floor['p'][1], pz+(a+b)/2],
                             s=[.100, floor['s'][1], b-a], mat=floor['mat'],
                             floor=2, kind='floor', rot=0))
    # Objects shares the original list with the standard exporter.
    model['objects'][:] = retained
    for w in model['chajjaRevision46']['windows']:
        if w['floor'] == 2:
            w['name'] = w['name'].replace('Home theatre', 'Open lounge')
    for g in model['chajjaRevision46']['groups']:
        if g['floor'] == 2:
            g['windows'] = [n.replace('Home theatre', 'Open lounge') for n in g['windows']]
    model['secondFloorRevision40']['homeTheatre'] = 'Superseded: theater seats/screen and full east partition with both door assemblies removed; now Open lounge. South stair-side partition and exterior walls/windows retained.'
    model['wallMaterialSpecification']['specifiedObjects'] = sum(bool(o.get('wallSpecification')) for o in retained)
    model['wallMaterialSpecification']['latestGeometryRevision'] = 'Second-floor east theater partition removed; remaining wall material/color specifications retained'
    model[KEY] = dict(status='implemented', removedObjects=removed,
                      removedCount=len(removed), renamedObjects=renamed,
                      eastPartitionLocalX=3.475, removedPartitionLocalZ=[6.097, 10.987],
                      floorInfills=2,
                      retained='South stair-side partition, exterior walls and windows with granite, structural RCC, stairs, lift, adjacent lounge/swing, other rooms and all other floors',
                      vastuReview='Internal northwest room opened to existing lounge/sit-out without changing exterior openings, room directions or approved exceptions; no new traditional directional exception identified. Traditional guidance is not scientific certification.')
    model['notes'].insert(0, 'Second-floor theater removed: nine seat/screen graphics, both east partition sections and their hinged/sliding door assemblies removed. Open lounge replaces room label; matching floor-finish strips fill former partition footprints. South stair-side partition and exterior windows/granite retained. No new traditional directional Vastu exception identified.')
