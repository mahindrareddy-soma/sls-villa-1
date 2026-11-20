"""Document the owner-selected 900 mm ordinary-window sill convention.

Geometry is generated at the corrected levels by build_model.wall; the open
entry casement uses the same sill in its separate sash construction.
"""
def update_metadata(model):
    model['kitchenRevision']['eastWindow']['sill'] = .9
    model['kitchenRevision']['southWindow']['sill'] = .9
    model['drawingWindow']['sillAboveFinishedFloorMetres'] = .9
    model['livingRevision']['westWindow']['sill'] = .9
    model['mainEntranceRevision45']['window']['sill'] = .9
    model['uniformWindowSills'] = {
        'date': '2026-10-20',
        'sillAboveFinishedFloorMetres': .9,
        'datum': 'Each window uses its own storey finished floor, not site ground.',
        'retained': 'Opening widths and heights; plan positions; stair windows; ventilators; doors; full-height glazing.',
        'changedWindows': ['Kitchen east', 'Kitchen south', 'Drawing east', 'Living west', 'Entrance north casement'],
        'vastuReview': 'Directions, opening sizes and approved exceptions retained; no new traditional directional exception identified. Traditional guidance is not scientific certification.',
        'coordination': 'Lintels remain to be designed above the revised heads; no sill/lintel reinforcement or beam sizing is specified.',
    }
    model['notes'].insert(0, '20 October 2026: ordinary window sills standardized to 900 mm above each storey FFL, preserving opening widths/heights. Five ground-floor windows moved with frames, surrounding masonry/finish openings and individual shades. Stair windows, ventilators, doors and full-height glazing retained. Supersedes historical sill values in earlier revision notes; lintel/structural detailing remains pending.')
