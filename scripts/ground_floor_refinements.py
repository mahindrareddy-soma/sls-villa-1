"""Ground-floor refinement package, 20 November 2026 (owner: "go ahead with everything").

Adds only new objects except one furniture move (living coffee table +200 mm north).
No wall, opening, column, slab, room or stair-member dimension is changed.

Items (numbering follows the owner-reviewed proposal list):
 1  Stair guards / handrails (black MS) on both flights and the landing
 2  Kitchen sink under the east window + buried waste to an east chamber reservation
 3  Utility washer, utility sink counter, drying rack + waste branch to south greywater stack
 4  Drawing-room seating and an indoor shoe bench west of the main door
 5  Living coffee table moved 200 mm north
 6  Guest-bed side table (east) and floating side shelf (west)
 7  P09 oak cladding
 8  Closed storage under the upper flight (low-headroom zone only)
 9  Electrical layer: fans, lights, exhausts, switches, sockets (kind 'electrical')
 10 Kitchen wall cabinets (east wall) and high cabinet over the south window
 11 Low stone entrance seat on the NE deck (shoe storage deliberately NOT placed in NE)
All coordinates below are building-local metres (x: + west, z: + north); y is site level.
"""
import math

KEY = 'groundFloorRefinements'
FFL = 0.6          # ground finished-floor datum used by all GF furniture
CEIL = 3.67        # GF ceiling = first-floor slab underside
R = 3.27 / 18      # stair riser
LOW_GOING = 0.318156
UP_GOING = 0.302


def apply(model):
    if model.get(KEY):
        return
    ox, oz = model['buildingOrigin']
    objs = model['objects']
    mats = model['materials']
    mats.setdefault('electricPlate', [0.96, 0.96, 0.94, 1])
    mats.setdefault('electricFan', [0.86, 0.85, 0.81, 1])
    mats.setdefault('electricLight', [1.0, 0.95, 0.78, 1])
    mats.setdefault('fabricSofa', [0.55, 0.5, 0.44, 1])
    added = []

    def box(name, kind, mat, x0, x1, y0, y1, z0, z1, rot=0, **extra):
        o = dict(name=name, p=[ox + (x0 + x1) / 2, (y0 + y1) / 2, oz + (z0 + z1) / 2],
                 s=[x1 - x0, y1 - y0, z1 - z0], mat=mat, floor=0, kind=kind, rot=rot,
                 gfRefinement=True)
        o.update(extra)
        objs.append(o)
        added.append(o)
        return o

    def cbox(name, kind, mat, cx, cy, cz, sx, sy, sz, rot=0):
        return box(name, kind, mat, cx - sx / 2, cx + sx / 2, cy - sy / 2, cy + sy / 2,
                   cz - sz / 2, cz + sz / 2, rot)

    def beam(name, kind, mat, a, b, w, h):
        """Sloped member between local points a=(x,y,z) and b, constant z; w across, h vertical."""
        v = []
        for (x, y, z) in (a, b):
            for dy, dz in ((-h / 2, -w / 2), (h / 2, -w / 2), (h / 2, w / 2), (-h / 2, w / 2)):
                v.append([ox + x, y + dy, oz + z + dz])
        faces = [[0, 1, 2, 3], [4, 7, 6, 5], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3], [3, 7, 4, 0]]
        o = dict(name=name, vertices=v, faces=faces, mat=mat, floor=0, kind=kind, gfRefinement=True)
        objs.append(o)
        added.append(o)
        return o

    # ------------------------------------------------------------------ 1 stair guards
    def low_level(x):          # lower flight nosing line (rises westward, +x)
        if x <= 5.0898:
            return R + (x - 4.5644) / (5.0898 - 4.5644) * R
        return 2 * R + (x - 5.0898) / LOW_GOING * R

    def up_level(x):           # upper flight nosing line (rises eastward, -x)
        return 8 * R + (6.6806 - x) / UP_GOING * R

    guard = []

    def balustrade(label, z, xs, level, top_add):
        """Handrail + newel posts + 16 mm balusters at <=110 mm centres."""
        pts = [(x, FFL + level(x) + top_add, z) for x in xs]
        for a, b in zip(pts, pts[1:]):
            guard.append(beam(f'GF stair guard {label} handrail 50 x 40 black MS', 'stair-guard', 'stairBlackMS', a, b, .05, .04))
        x0, x1 = min(xs), max(xs)
        n = max(2, math.ceil((x1 - x0) / 1.2) + 1)
        posts = [x0 + i * (x1 - x0) / (n - 1) for i in range(n)]
        for x in posts:
            lv = level(x)
            guard.append(box(f'GF stair guard {label} post 40 x 40 black MS', 'stair-guard', 'stairBlackMS',
                             x - .02, x + .02, FFL + lv - .10, FFL + lv + top_add - .02, z - .02, z + .02))
        bars = max(1, math.ceil((x1 - x0) / .11))
        for i in range(1, bars):
            x = x0 + i * (x1 - x0) / bars
            if min(abs(x - p) for p in posts) < .03:
                continue
            lv = level(x)
            guard.append(box(f'GF stair guard {label} baluster 16 x 16 black MS', 'stair-guard', 'stairBlackMS',
                             x - .008, x + .008, FFL + lv - .10, FFL + lv + top_add - .02, z - .008, z + .008))

    low_x = [4.5644, 5.0898, 6.65]
    up_x = [3.6606, 6.65]
    balustrade('lower flight north (between flights)', 4.773, low_x, low_level, .9)
    balustrade('upper flight south (between flights)', 4.856, up_x, up_level, .9)
    balustrade('upper flight north (hall side)', 5.912, up_x, up_level, .9)
    balustrade('landing north edge to P07', 5.912, [6.71, 7.355], lambda x: 7 * R, 1.0)
    # wall handrail on the guest-bedroom north wall along the lower flight
    for a, b in zip([4.5644, 5.0898, 6.6806], [5.0898, 6.6806]):
        guard.append(beam('GF stair wall handrail 40 dia equivalent black MS', 'stair-guard', 'stairBlackMS',
                          (a, FFL + low_level(a) + .9, 3.82), (b, FFL + low_level(b) + .9, 3.82), .04, .04))
    for x in (4.75, 5.75, 6.55):
        guard.append(box('GF stair wall handrail bracket', 'stair-guard', 'stairBlackMS',
                         x - .01, x + .01, FFL + low_level(x) + .86, FFL + low_level(x) + .88, 3.745, 3.80))

    # ------------------------------------------------------------------ 2 kitchen sink
    top = 1.50                                                    # existing worktop top
    box('Kitchen sink · stainless rim 800 x 480', 'furniture', 'stainless31', .25, .73, top, top + .006, 2.35, 3.15)
    box('Kitchen sink · bowl 740 x 420 x 200', 'furniture', 'bowl26', .28, .70, top - .20, top + .004, 2.38, 3.12)
    box('Kitchen sink · low-profile tap body (fits below 1100 sill)', 'furniture', 'stainless31', .215, .255, top, top + .165, 2.73, 2.77)
    box('Kitchen sink · tap spout', 'furniture', 'stainless31', .215, .40, top + .145, top + .165, 2.74, 2.76)
    pipe_k = []
    pipe_k.append(box('Kitchen sink waste · bottle trap and drop (concealed in base cupboard)', 'bath-plumbing-concealed', 'bathGreywater',
                      .465, .515, -.25, top - .20, 2.725, 2.775))
    pipe_k.append(box('Kitchen sink waste · buried run east to chamber', 'bath-plumbing-buried', 'bathGreywater',
                      -.70, .515, -.30, -.25, 2.725, 2.775))
    pipe_k.append(box('Kitchen sink waste · grease-trap / inspection chamber reservation', 'bath-plumbing-buried', 'reserve',
                      -1.15, -.70, -.60, 0.0, 2.525, 2.975))

    # ------------------------------------------------------------------ 3 utility
    uf = .624                                                     # utility floor finish top
    box('Utility front-load washing machine 600 x 600 x 850', 'furniture', 'white', .10, .70, uf, uf + .85, -.66, -.06)
    box('Utility washing machine door ring', 'furniture', 'trim', .22, .58, uf + .30, uf + .66, -.667, -.66)
    box('Utility sink counter body', 'furniture', 'panel26', .78, 1.78, uf, uf + .82, -.66, -.06)
    box('Utility sink counter granite top', 'furniture', 'graniteOpening', .78, 1.78, uf + .82, uf + .86, -.66, -.06)
    box('Utility sink · stainless bowl 450 x 400', 'furniture', 'stainless31', 1.05, 1.50, uf + .66, uf + .865, -.56, -.16)
    box('Utility sink · wall tap below window sill', 'furniture', 'stainless31', 1.255, 1.295, uf + .88, uf + 1.02, -.12, -.055)
    for i in range(5):
        z = -1.25 + i * .1
        box('Utility ceiling-hung drying rack rail', 'furniture', 'stainless31', .25, 1.75, 2.74, 2.76, z - .01, z + .01)
    for x in (.30, 1.70):
        box('Utility drying rack end frame', 'furniture', 'trim', x - .01, x + .01, 2.72, 2.78, -1.28, -.82)
        box('Utility drying rack pulley cord', 'furniture', 'trim', x - .003, x + .003, 2.78, 3.14, -1.053, -1.047)
    pipe_k.append(box('Utility waste · washer standpipe + sink trap drop', 'bath-plumbing-exposed', 'bathGreywater',
                      .70, .75, -.25, uf + .60, -.29, -.24))
    pipe_k.append(box('Utility waste · buried branch west to south greywater stack base (verify invert)', 'bath-plumbing-buried', 'bathGreywater',
                      .70, 2.86, -.30, -.25, -.29, -.24))

    # ------------------------------------------------------------------ 4 drawing seating + shoe bench
    box('Drawing 2-seater sofa base (faces north)', 'furniture', 'fabricSofa', .40, 1.80, FFL, FFL + .42, 7.90, 8.65)
    box('Drawing 2-seater sofa back', 'furniture', 'fabricSofa', .40, 1.80, FFL + .42, FFL + .80, 7.90, 8.08)
    for x0, x1 in ((.40, .52), (1.68, 1.80)):
        box('Drawing 2-seater sofa arm', 'furniture', 'fabricSofa', x0, x1, FFL + .42, FFL + .62, 8.08, 8.65)
    box('Drawing armchair base (faces east)', 'furniture', 'fabricSofa', 1.45, 2.15, FFL, FFL + .42, 8.85, 9.55)
    box('Drawing armchair back', 'furniture', 'fabricSofa', 1.97, 2.15, FFL + .42, FFL + .80, 8.85, 9.55)
    box('Drawing round side table (shown square) 450', 'furniture', 'oak', .55, 1.00, FFL, FFL + .45, 8.92, 9.37)
    box('Entry shoe bench · closed shoe storage below seat', 'furniture', 'oak', 3.175, 3.475, FFL, FFL + .42, 9.40, 10.60)
    box('Entry shoe bench · seat cushion', 'furniture', 'fabric', 3.18, 3.47, FFL + .42, FFL + .46, 9.42, 10.58)
    for z in (9.70, 10.00, 10.30):
        box('Entry shoe bench · drawer pull', 'furniture', 'trim', 3.168, 3.175, FFL + .28, FFL + .30, z - .05, z + .05)

    # ------------------------------------------------------------------ 5 coffee table
    moved = 0
    for o in objs:
        if o.get('floor') == 0 and o['name'] in ('Living coffee table', 'Living coffee table leg'):
            o['p'][2] += .20
            moved += 1
    assert moved == 3, moved

    # ------------------------------------------------------------------ 6 guest bed sides
    box('Guest bedside table east 450 x 400 x 500', 'furniture', 'oak', 4.15, 4.60, FFL, FFL + .50, .36, .76)
    box('Guest bedside table drawer front', 'furniture', 'line', 4.17, 4.58, FFL + .36, FFL + .46, .76, .765)
    box('Guest floating side shelf west 240 x 300', 'furniture', 'oak', 6.52, 6.76, FFL + .52, FFL + .55, .36, .66)

    # ------------------------------------------------------------------ 7 P09 cladding
    px0, px1, pz0, pz1 = 3.36, 3.59, 7.287, 7.737
    t = .018
    box('P09 oak cladding east face', 'furniture', 'oak', px0 - t, px0, .624, CEIL, pz0 - t, pz1 + t)
    box('P09 oak cladding west face', 'furniture', 'oak', px1, px1 + t, .624, CEIL, pz0 - t, pz1 + t)
    box('P09 oak cladding south face', 'furniture', 'oak', px0, px1, .624, CEIL, pz0 - t, pz0)
    box('P09 oak cladding north face', 'furniture', 'oak', px0, px1, .624, CEIL, pz1, pz1 + t)

    # ------------------------------------------------------------------ 8 under-stair storage
    box('Under-stair storage A (closed, low-headroom zone)', 'furniture', 'oak', 5.30, 5.95, FFL, FFL + 1.45, 4.95, 5.85)
    box('Under-stair storage B (closed, low-headroom zone)', 'furniture', 'oak', 5.95, 6.60, FFL, FFL + 1.00, 4.95, 5.85)
    for x0, x1, h in ((5.30, 5.95, 1.45), (5.95, 6.60, 1.00)):
        box('Under-stair storage shutter line', 'furniture', 'line', (x0 + x1) / 2 - .002, (x0 + x1) / 2 + .002, FFL + .05, FFL + h - .05, 5.85, 5.855)

    # ------------------------------------------------------------------ 10 kitchen wall cabinets
    for z0, z1 in ((.47, .78), (1.72, 2.11)):
        box('Kitchen upper wall cabinet (east wall) 350 deep', 'furniture', 'white', .202, .552, FFL + 1.45, FFL + 2.15, z0, z1)
    box('Kitchen high cabinet over south window 350 deep', 'furniture', 'white', .75, 1.80, FFL + 2.33, FFL + 2.93, .202, .552)

    # ------------------------------------------------------------------ 11 entrance seat (NE deck)
    box('Entrance low granite seat on NE deck (no shoe storage in NE)', 'exterior-deck', 'graniteOpening', .85, 1.85, .624, .624 + .45, 11.22, 11.62)

    # ------------------------------------------------------------------ 9 electrical layer
    E = []

    def el(name, mat, x0, x1, y0, y1, z0, z1, rot=0):
        E.append(box(name, 'electrical', mat, x0, x1, y0, y1, z0, z1, rot))

    def fan(label, x, z):
        el(f'{label} ceiling fan canopy', 'electricFan', x - .07, x + .07, CEIL - .06, CEIL, z - .07, z + .07)
        el(f'{label} ceiling fan downrod', 'electricFan', x - .015, x + .015, CEIL - .32, CEIL - .06, z - .015, z + .015)
        el(f'{label} ceiling fan motor', 'electricFan', x - .11, x + .11, CEIL - .40, CEIL - .32, z - .11, z + .11)
        for k in range(3):
            a = k * 2 * math.pi / 3
            cx, cz = x + .38 * math.cos(a), z - .38 * math.sin(a)
            el(f'{label} ceiling fan blade (1200 sweep)', 'electricFan', cx - .28, cx + .28, CEIL - .37, CEIL - .36, cz - .05, cz + .05, rot=a)

    def light(label, x, z):
        el(f'{label} ceiling downlight', 'electricLight', x - .08, x + .08, CEIL - .02, CEIL, z - .08, z + .08)

    def wall_x(label, x_face, sign, z, y_ffl, w=.15, h=.09, mat='electricPlate'):
        """Plate on a wall whose face is at x_face; sign=+1 if room is on +x side."""
        x0, x1 = (x_face, x_face + .01) if sign > 0 else (x_face - .01, x_face)
        el(label, mat, x0, x1, FFL + y_ffl - h / 2, FFL + y_ffl + h / 2, z - w / 2, z + w / 2)

    def wall_z(label, z_face, sign, x, y_ffl, w=.15, h=.09, mat='electricPlate'):
        z0, z1 = (z_face, z_face + .01) if sign > 0 else (z_face - .01, z_face)
        el(label, mat, x - w / 2, x + w / 2, FFL + y_ffl - h / 2, FFL + y_ffl + h / 2, z0, z1)

    fan('Living', 5.60, 8.60)
    fan('Drawing', 1.10, 8.75)
    fan('Dining', 2.55, 5.60)
    fan('Guest bedroom', 5.60, 1.90)
    for xz in ((4.40, 7.20), (6.70, 7.20), (4.40, 9.90), (6.70, 9.90)):
        light('Living', *xz)
    light('Drawing', 2.55, 9.40)
    light('Pooja', .76, 10.30)
    light('Kitchen', 1.80, 1.00)
    light('Kitchen', 1.80, 2.70)
    light('Guest bedroom', 4.20, 2.80)
    light('Guest bedroom', 7.00, 2.00)
    light('Guest bathroom', 8.70, 3.60)
    light('Powder room', 8.70, 5.60)
    for z in (5.25, 6.15):   # dining pendants over the table (centre x 1.15)
        el('Dining pendant cord', 'electricFan', 1.145, 1.155, FFL + 1.75, CEIL, z - .005, z + .005)
        el('Dining pendant shade', 'electricLight', 1.03, 1.27, FFL + 1.55, FFL + 1.75, z - .12, z + .12)
    # exhausts
    el('Kitchen exhaust fan 300 (south wall above utility door)', 'electricFan', 2.10, 2.40, 3.15, 3.45, .202, .262)
    el('Guest bathroom ceiling exhaust fan', 'electricFan', 9.05, 9.30, CEIL - .10, CEIL, 2.90, 3.15)
    el('Powder room ceiling exhaust fan', 'electricFan', 9.05, 9.30, CEIL - .10, CEIL, 5.45, 5.70)
    # wall lights
    el('Stair landing wall light', 'electricLight', 7.57, 7.599, FFL + 7 * R + 1.45, FFL + 7 * R + 1.60, 4.75, 4.95)
    el('Main entrance porch wall light (outside)', 'electricLight', 1.76, 1.84, 3.00, 3.20, 11.039, 11.10)
    el('Utility wall light (outside, above door)', 'electricLight', 2.17, 2.33, 2.93, 3.03, -.11, -.055)
    # switch boards (1.2 m) and sockets
    wall_z('Switch board · main door (inside, west of door)', 10.835, -1, 3.25, 1.2)
    wall_z('Switch board · porch light (inside, east of door)', 10.835, -1, 1.80, 1.2, w=.09)
    wall_z('Switch board · guest bedroom door (inside)', 3.594, -1, 4.80, 1.2)
    wall_x('Switch board · guest bathroom (bedroom side)', 7.548, -1, 2.25, 1.2)
    wall_z('Switch board · powder room (outside door)', 6.25, 1, 8.97, 1.2, w=.09)
    wall_x('Switch board · living / garden door', 7.548, -1, 6.20, 1.2)
    wall_z('Switch board · stair two-way (bottom)', 3.744, 1, 4.45, 1.2)
    wall_z('Switch board · kitchen (by utility door)', .202, 1, 2.735, 1.2, w=.09)
    wall_x('Switch board · drawing / dining (east wall)', .202, 1, 8.00, 1.2)
    wall_z('Socket · guest bedside east', .202, 1, 4.35, .75, w=.09)
    wall_z('Socket · guest bedside west', .202, 1, 6.64, .75, w=.09)
    wall_z('Socket · guest TV', 3.594, -1, 4.65, .75, w=.15)
    wall_z('Socket · living TV', 10.835, -1, 6.95, .75, w=.15)
    wall_x('Socket · kitchen counter south', .202, 1, .55, 1.05, w=.09)
    wall_x('Socket · kitchen counter by sink', .202, 1, 2.00, 1.05, w=.09)
    wall_x('Socket · chimney', .202, 1, 1.55, 2.20, w=.09)
    wall_z('Socket · kitchen rear counter', .202, 1, 1.75, 1.05, w=.09)
    wall_x('Socket · refrigerator (above fridge)', 3.425, -1, 3.10, 2.00, w=.09)
    wall_x('Socket · drawing sofa', .202, 1, 7.95, .30, w=.09)
    el('Socket · washing machine (outside wall, IP-rated)', 'electricPlate', .575, .665, uf + 1.15, uf + 1.24, -.065, -.055)

    # ------------------------------------------------------------------ metadata
    model[KEY] = dict(
        date='2026-11-20', status='owner approved all eleven proposals ("go ahead with everything"); dimensions of rooms, walls, openings, columns and stair members unchanged',
        ownerInstruction='Do not change dimensions without approval.',
        items={
            '1 stairGuards': 'Black MS guards: lower-flight inner guard and upper-flight inner guard 900 mm above pitch line (two parallel guards in the 139 mm gap between flights), upper-flight hall-side guard 900 mm, landing north edge 1000 mm to P07, wall handrail on guest north wall. 16 mm balusters at <=110 mm centres (<100 mm clear), no horizontal climbable rails. Stair geometry unchanged. Fixings/loads pending.',
            '2 kitchenSink': 'Stainless sink 800 x 480 under east window at local z 2.35-3.15, 755 mm clear of hob; 165 mm low-profile tap below the 1100 mm sill. Waste trap, buried run east to grease-trap/inspection chamber reservation at local x -1.15..-0.70. Supply line, invert and outfall connection pending.',
            '3 utility': 'Front-load washer, 1.0 m sink counter with wall tap below the kitchen window sill, ceiling-hung drying rack at +2.75 m site (cords to the canopy frame) under the south canopy; washer/sink waste branch buried west to south greywater stack base (invert to verify). Door D2 swing and backyard steps kept clear. Owner accepted south-zone washing (traditional preference NW).',
            '4 drawing': 'Compact 2-seater facing north (back to dining), armchair facing east, 450 side table; keeps 750 mm entrance-utility route (x 2.175-2.925) and pooja door swing clear. Indoor shoe bench 300 x 1200 x 460 at x 3.175-3.475 west of the main door (north zone, not NE).',
            '5 livingCoffeeTable': 'Moved 200 mm north: about 410 mm to south sofa, about 1.1 m to TV console.',
            '6 guestBedSides': 'East bedside 450 x 400 x 500 (bed gap 90 mm); west 240 mm floating shelf at 520-550 mm (35 mm clear of south cupboard).',
            '7 P09': '18 mm oak cladding on all four faces, floor to ceiling.',
            '8 underStair': 'Two closed cabinets under the upper flight where headroom is below about 2.0 m (x 5.30-6.60); guest-door route under the higher part of the flight unchanged.',
            '9 electrical': 'Indicative layer: 4 ceiling fans, 13 ceiling lights/pendants, 3 exhausts, 3 wall lights, 9 switch boards, 12 sockets. Viewer toggle "Electrical". Loads, circuits and exact switch sides pending electrical design.',
            '10 kitchenCabinets': 'Two 350 mm upper cabinets on the east wall either side of the hood; 600 mm high cabinet above the south window head.',
            '11 entranceSeat': 'Low 450 mm granite seat on the NE deck east of the entrance landing. Shoe storage was NOT put outside: the only free spot is NE, which traditional guidance keeps free of shoes; shoe storage is provided by the indoor bench (item 4).',
        },
        vastuReview='Kitchen sink in kitchen NE (water) with stove retained SE (fire): favoured. Drawing seats face north/east: favoured. Shoe storage kept out of NE. Under-stair storage only (no pooja/toilet). Washing in the south utility is a minor traditional deviation, approved by the owner with this package. Traditional guidance, not scientific certification.',
        addedObjects=len(added), movedObjects=moved)
    model['notes'].insert(0, 'Ground-floor refinements (20 Nov 2026): stair guards/handrails, kitchen sink, utility washer/sink/drying rack, drawing seating, indoor shoe bench, coffee table +200 mm north, guest bedside table/shelf, P09 cladding, under-stair storage, kitchen wall cabinets, NE entrance seat and an indicative electrical layer. No room, wall, opening, column or stair dimension changed.')
    return added
