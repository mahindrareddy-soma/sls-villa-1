"""Owner-selected fixed stair glazing and black MS grills, without chajjas."""
KEY = 'stairFixedGlassBlackMSGrills'


def apply(model):
    if model.get(KEY):
        return
    objects = model['objects']
    groups = model['chajjaRevision46']['groups']
    removed = []
    for i, group in enumerate(groups, 1):
        if any('west stair window' in n for n in group['windows']):
            assert all('west stair window' in n for n in group['windows'])
            removed.append(f"R46 {group['side'].title()} chajja {i:02d}")
    assert len(removed) == 4
    assert sum(o['name'] in removed for o in objects) == 4
    objects[:] = [o for o in objects if o['name'] not in removed]
    model['chajjaRevision46']['groups'] = [g for g in groups if not any('west stair window' in n for n in g['windows'])]
    model['chajjaRevision46']['windows'] = [w for w in model['chajjaRevision46']['windows'] if 'west stair window' not in w['name']]
    model['materials']['stairBlackMS'] = [.025, .025, .025, 1]
    panes = [o for o in objects if o['name'].startswith('R43 W') and o['name'].endswith('west stair window')]
    assert len(panes) == 4
    for pane in panes:
        prefix = pane['name'].split(' west stair window')[0]
        pane['name'] = prefix + ' west stair fixed glass'
        pane['glazingType'] = 'fixed; non-opening'
        for frame in objects:
            if frame['name'].startswith(prefix + ' ') and frame['name'].endswith('frame'):
                frame['mat'] = 'stairBlackMS'
                frame['frameSpecification'] = 'Black MS fixed-glazing frame; section, glazing retention and anchors to be designed'
        x, y, z = pane['p']
        _, height, width = pane['s']
        # Separate grill on the external side of the retained wall centreline.
        # Graphic envelopes only: no fabrication or fall-protection rating.
        gx = x + .125
        def member(label, cy, cz, depth, ht, span):
            objects.append(dict(name=prefix + ' black MS grill ' + label,
                                p=[gx, cy, cz], s=[depth, ht, span],
                                mat='stairBlackMS', floor=pane['floor'],
                                kind='opening', rot=0, stairGlazingGrill=True,
                                specification='Black MS grill visual envelope; final sections, spacing, fixings and safety-glazing/guarding design pending'))
        for side in [-1, 1]:
            member('side frame', y, z + side*(width/2-.01), .025, height, .020)
            member('horizontal frame', y + side*(height/2-.01), z, .025, .020, width-.040)
        for j in range(1, 11):
            member(f'vertical bar {j:02d}', y, z-width/2+.020+j*(width-.040)/11,
                   .012, height-.040, .012)
        member('middle rail', y, z, .012, .012, width-.040)
    model[KEY] = dict(status='implemented', fixedGlassPanels=4,
                      blackMSGrillAssemblies=4, removedChajjas=removed,
                      retained='All opening sizes, sill/head levels, horizontal positions and stairs; other chajjas unchanged',
                      designStatus='Grill members are visual envelopes; final sections/spacing, corrosion protection, glass specification, anchors, weather seals and guarding performance require design.',
                      vastuReview='Existing west glazing and approved exception retained; no change to direction or opening size and no new traditional directional exception identified. Traditional guidance is not scientific certification.')
    model['stairWindowRevision43']['openingType'] = 'Fixed glass with black MS grills; no chajjas'
    model['notes'].insert(0, 'Stair glazing correction: four west stair openings are fixed glass with black MS frames/grills, not operable windows. Removed their four chajjas. Opening dimensions/levels/positions, ordinary 900 mm window sills and all other chajjas retained. Grill geometry is indicative, not a fabrication or fall-protection design.')
