"""Document the owner-selected 900 mm ordinary-window sill convention.

Geometry is generated at the corrected levels by build_model.wall; the open
entry casement uses the same sill in its separate sash construction.
"""
def update_metadata(model):
    model['kitchenRevision']['eastWindow']['sill'] = 1.1
    model['kitchenRevision']['southWindow']['sill'] = 1.1
    model['drawingWindow']['sillAboveFinishedFloorMetres'] = .9
    model['livingRevision']['westWindow']['sill'] = .9
    has_casement = model['mainEntranceRevision45']['window'].get('status') != 'removed'
    if has_casement:
        model['mainEntranceRevision45']['window']['sill'] = .9
    model['uniformWindowSills'] = {
        'date': '2026-10-20',
        'sillAboveFinishedFloorMetres': .9,
        'datum': 'Each window uses its own storey finished floor, not site ground.',
        'retained': 'Opening widths and heights; plan positions; stair windows; ventilators; doors; full-height glazing.',
        'changedWindows': ['Kitchen east', 'Kitchen south', 'Drawing east', 'Living west'] + (['Entrance north casement'] if has_casement else []),
        'vastuReview': 'Directions, opening sizes and approved exceptions retained; no new traditional directional exception identified. Traditional guidance is not scientific certification.',
        'coordination': 'Lintels remain to be designed above the revised heads; no sill/lintel reinforcement or beam sizing is specified.',
    }
    model['notes'].insert(0, '20 October 2026: ordinary window sills standardized to 900 mm above each storey FFL, preserving opening widths/heights. Five ground-floor windows moved with frames, surrounding masonry/finish openings and individual shades. Stair windows, ventilators, doors and full-height glazing retained. Supersedes historical sill values in earlier revision notes; lintel/structural detailing remains pending.')

    model['uniformWindowSills']['exceptions'] = {'kitchenEastAndSouth': 1.1}
    model['kitchenWindowCounterClearance'] = {'sillAboveFFL': 1.1, 'plannedCountertopAboveFFL': .95, 'nominalOpeningClearance': .15, 'lowestFrameClearance': .1275, 'countertopGeometryChanged': False, 'heightsAndWidthsRetained': True, 'vastuReview': 'Existing east/south directions, opening areas and approvals retained; no new traditional directional exception identified.'}
    model['notes'].insert(0, 'Kitchen east and south sills raised to 1100 mm above kitchen FFL for the owner-planned 950 mm countertop; nominal clearance 150 mm (127.5 mm to lowest modeled frame edge). Opening heights/widths retained; masonry/finish openings and individual chajjas follow. Other ordinary windows remain at 900 mm; stair glazing retained. Countertop geometry unchanged by this window-only revision.')
