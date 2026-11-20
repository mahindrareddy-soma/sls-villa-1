"""Same-level west wet-room canopy with reserved penetrations for existing services."""
from scripts.granite_opening_linings import subtract
from scripts.south_bathroom_pipe_shaft import slab_pipe_footprint


def apply(model, east, west, south, north, thickness):
    top = model['levels'][1]
    bottom = top - thickness
    objects = model['objects']
    roof = [[east, west], [bottom, top], [south, north]]
    sleeves = []
    allowance = .012
    cells = [roof]
    for system, name in (
        ('soil', 'West soil stack beside P07'),
        ('cold water', 'West cold-water riser beside P07'),
        ('greywater', 'West greywater stack beside P07'),
    ):
        pipes = [o for o in objects if name in o['name'] and o['kind']=='bath-plumbing-exposed']
        footprints = [p for pipe in pipes if (p := slab_pipe_footprint(pipe, bottom, top))]
        assert footprints, name
        limits = [(min(p[i][0] for p in footprints)-allowance,
                   max(p[i][1] for p in footprints)+allowance) for i in range(2)]
        cut = [limits[0], (bottom, top), limits[1]]
        assert all(lo < a < b < hi for (lo, hi), (a, b) in zip((roof[0], roof[2]), limits))
        cells = [piece for cell in cells for piece in subtract(cell, cut)]
        sleeves.append(dict(system=system, boundsSiteXZ=limits, radialAllowance=allowance))
    for i, cell in enumerate(cells, 1):
        objects.append(dict(name=f'West wet-room canopy slab · {i:02d}', floor=0,
                            kind='exterior-canopy', mat='slab', rot=0,
                            p=[(lo+hi)/2 for lo, hi in cell], s=[hi-lo for lo, hi in cell]))
    model['westWetRoomCanopy'] = dict(
        top=top, soffit=bottom, thickness=thickness, boundsSiteXZ=[roof[0], roof[2]],
        sleeves=sleeves, guestVentPostShiftSouth=.350,
        coordination='Architectural slab and support envelope. Confirm support reactions, span, reinforcement, attachment, roof drainage, flashing and pipe sleeves.',
    )
    model['exteriorRevision25']['canopy'] = 'South terracotta canopy and flat west wet-room canopy'
    model['highVentSills']['openings'].extend(
        dict(floor=0, name=name, facade='west', sill=2.286, head=2.636, width=.55, height=.35)
        for name in ('Guest bathroom vent', 'Powder room vent'))
    model['notes'].insert(0, 'West guest-bath and powder-room canopy slab aligns with the roof slab above the house ground floor. The two west vents start 2286 mm above house FFL. Three stack sleeves and the greywater route below the slab are shown for coordination.')
