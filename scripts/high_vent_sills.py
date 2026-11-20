"""Set finished vent sills before generating the granite recesses."""
from scripts.standard_opening_heads import change_top, close, edge, set_bottom, translate

SILL = 2.286
UPPER_HEIGHT = .500


def apply(model):
    objects = model['objects']
    levels = model['levels']
    pooja_frames = [o for o in objects if o['name'] == 'Pooja east vent frame']
    rails = sorted((o for o in pooja_frames if o['s'][1] < .1),
                   key=lambda o: o['p'][1])
    bottom_rail, top_rail = rails
    pooja_parts = pooja_frames + [o for o in objects if o['name'] == 'Pooja east vent louvre']
    records = []

    def set_opening(floor, label, old_name, x, z, width, old_sill, old_head, height, parts):
        sill = levels[floor] + SILL
        head = sill + height
        actual_name = old_name if floor == 0 else f'{label} • {width:.3f} × {height:.3f} m'
        wall_pieces = [o for o in objects if o['floor'] == floor
                       and o['kind'] in ('structure', 'exterior-finish')
                       and 'p' in o and abs(o['p'][0]-x) < .17
                       and close(o['p'][2], z) and close(o['s'][2], width)]
        below = [o for o in wall_pieces if close(edge(o, 1, 1), old_sill)]
        above = [o for o in wall_pieces if close(edge(o, 1, -1), old_head)]
        assert sum(o['kind'] == 'structure' for o in below) == 1, (floor, label, below)
        assert sum(o['kind'] == 'structure' for o in above) == 1, (floor, label, above)
        for obj in below:
            change_top(obj, sill-old_sill)
        for obj in above:
            set_bottom(obj, head)
        for obj in parts:
            if close(obj['p'][1], old_head):
                translate(obj, head-old_head)
            elif close(obj['p'][1], old_sill) or obj['name'].endswith('louvre'):
                translate(obj, sill-old_sill)
            else:
                assert close(edge(obj, 1, -1), old_sill), (floor, obj)
                translate(obj, sill-old_sill)
                change_top(obj, height-(old_head-old_sill))
            if obj['name'] == old_name:
                obj['name'] = actual_name

        side = 'east' if x < model['buildingOrigin'][0]+4 else 'west'
        shade_data = model['chajjaRevision46']
        row, = [r for r in shade_data['windows'] if r['floor'] == floor
                and r['name'] == old_name and r['side'] == side]
        row.update(name=actual_name, head=head)
        for group in shade_data['groups']:
            if group['floor'] != floor or group['side'] != side or old_name not in group['windows']:
                continue
            assert group['windows'] == [old_name]
            group.update(windows=[actual_name], head=head)
            if floor:
                shade, = [o for o in objects if o['floor'] == floor and o['kind'] == 'chajja'
                          and o['name'].startswith(f'R46 {side.title()} chajja')
                          and close(min(v[2] for v in o['vertices']), z-width/2-.15)
                          and close(max(v[2] for v in o['vertices']), z+width/2+.15)]
                translate(shade, head-old_head)
                group['undersideAtWall'] += head-old_head
        records.append(dict(floor=floor, name=label, facade=side, sill=SILL,
                            head=SILL+height, width=width, height=height))

    set_opening(0, 'Pooja east vent', 'Pooja east vent', bottom_rail['p'][0],
                bottom_rail['p'][2], bottom_rail['s'][2], bottom_rail['p'][1],
                top_rail['p'][1], .350, pooja_parts)
    for pane in [o for o in objects if o['name'].startswith('V1 •') and o['kind'] == 'opening']:
        f = pane['floor']
        x, _, z = pane['p']
        w = pane['s'][2]
        old_sill, old_head = edge(pane, 1, -1), edge(pane, 1, 1)
        frames = [o for o in objects if o['floor'] == f and o['name'] == 'V1 frame'
                  and close(o['p'][0], x) and abs(o['p'][2]-z) <= w/2+1e-6]
        assert len(frames) == 5
        set_opening(f, 'V1', pane['name'], x, z, w, old_sill, old_head, UPPER_HEIGHT, [pane, *frames])
    model['highVentSills'] = dict(sillAboveHouseFFL=SILL, openings=records)
    model['notes'].insert(0, 'Pooja and the three upper bathroom vents start 2286 mm above the respective FFL. The pooja vent remains 350 mm high and the 600 mm wide upper bathroom vents are 500 mm high to fit under the retained slabs.')
