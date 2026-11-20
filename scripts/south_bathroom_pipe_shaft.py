"""South rear-bathroom service shaft between first FFL and the terrace slab."""

import math

from scripts.granite_opening_linings import subtract


def slab_pipe_footprint(pipe, bottom, top):
    """Return the pipe mesh projection within the horizontal cap thickness."""
    vertices = pipe["vertices"]
    points = [v for v in vertices if bottom <= v[1] <= top]
    for face in pipe["faces"]:
        for i, j in zip(face, face[1:] + face[:1]):
            a, b = vertices[i], vertices[j]
            for y in (bottom, top):
                if min(a[1], b[1]) < y < max(a[1], b[1]):
                    t = (y - a[1]) / (b[1] - a[1])
                    points.append([a[0] + t*(b[0]-a[0]), y, a[2] + t*(b[2]-a[2])])
    if not points:
        return None
    return [(min(p[k] for p in points), max(p[k] for p in points)) for k in (0, 2)]


def apply(model):
    ox, oz = model["buildingOrigin"]
    _, first, second, terrace = model["levels"]
    layouts = model["rearBathroomLayout"]["floors"]
    east, west = layouts[0]["toiletBayLocalX"]
    assert all(all(math.isclose(a, b) for a, b in zip(r["toiletBayLocalX"], (east, west))) for r in layouts)

    panel = .035
    sleeve_allowance = .012
    rear_face = next(o for o in model["objects"] if o["floor"] == 1 and o["name"] == "Rear wall"
                     and o["p"][0]-o["s"][0]/2 < ox+east and o["p"][0]+o["s"][0]/2 > ox+west)
    back = rear_face["p"][2]-rear_face["s"][2]/2-oz
    front = back-.450
    east_x, west_x = ox+east, ox+west
    front_z, back_z = oz+front, oz+back

    objects = model["objects"]
    model["materials"]["southShaftSlateBlue"] = [.255, .385, .515, 1]
    shade_slots = []
    for o in objects:
        if o["kind"] != "chajja" or o["floor"] not in (1, 2) or "South" not in o["name"]:
            continue
        bounds = [[min(v[k] for v in o["vertices"]), max(v[k] for v in o["vertices"])] for k in range(3)]
        if bounds[0][0] < west_x and east_x < bounds[0][1] and bounds[2][0] < back_z and front_z < bounds[2][1]:
            # Reserve the sloping shade's envelope at the return. Both shades stay in place.
            shade_slots.append((o["name"], bounds))

    def add_panel(name, floor, bounds, cuts=()):
        pieces = [bounds]
        for cut in cuts:
            pieces = [fragment for piece in pieces for fragment in subtract(piece, cut)]
        for i, piece in enumerate(pieces, 1):
            objects.append(dict(
                name=f"South pipe shaft · {name}" + (f" · {i}" if len(pieces) > 1 else ""),
                floor=floor, kind="south-pipe-shaft", mat="southShaftSlateBlue", rot=0,
                p=[(a+b)/2 for a,b in piece], s=[b-a for a,b in piece],
            ))

    cap_sleeves = {}
    for name, floor, bottom, top in [
        ("First-floor base", 1, first, first+panel),
        ("Top cap", 2, terrace-panel, terrace),
    ]:
        penetrations = []
        for o in objects:
            if o["kind"] != "bath-plumbing-exposed":
                continue
            footprint = slab_pipe_footprint(o, bottom, top)
            if not footprint:
                continue
            (x0,x1),(z0,z1) = footprint
            if east_x < x0 and x1 < west_x and front_z < z0 and z1 < back_z:
                opening = [[x0-sleeve_allowance, x1+sleeve_allowance], [bottom,top],
                           [z0-sleeve_allowance, z1+sleeve_allowance]]
                if opening not in penetrations:
                    penetrations.append(opening)
        assert len(penetrations) == (3 if name == "First-floor base" else 1), (name, penetrations)
        add_panel(name, floor, [[east_x,west_x],[bottom,top],[front_z,back_z]], penetrations)
        cap_sleeves[name] = len(penetrations)

    cuts = [bounds for _,bounds in shade_slots]
    for floor, bottom, top in [(1,first+panel,second), (2,second,terrace-panel)]:
        add_panel("East return", floor, [[east_x,east_x+panel],[bottom,top],[front_z+panel,back_z]], cuts)
        add_panel("West return", floor, [[west_x-panel,west_x],[bottom,top],[front_z+panel,back_z]], cuts)
        add_panel("South service panel", floor, [[east_x,west_x],[bottom,top],[front_z,front_z+panel]], cuts)

    model["southBathroomPipeShaft"] = dict(
        width=west-east, depth=back-front, panelEnvelopeThickness=panel,
        localX=[east,west], localZ=[front,back], bottomSiteY=first, topSiteY=terrace,
        covers=["soil","greywater","cold water"],
        capSleeveReservations=cap_sleeves,
        retainedShadeSlots=[name for name,_ in shade_slots],
        details="Facade-backed enclosure envelope. Confirm removable panel fixings, ventilation, weathering and pipe sleeves.",
    )
    model["notes"].insert(0, "South exterior pipe shaft aligns with the 914.4 mm toilet bay. The enclosure runs from first-floor FFL +3.870 m to the terrace slab level +10.170 m, with sleeve reservations at the base and the soil vent above the cap. Existing sunshades pass through reserved slots in the shaft return.")
