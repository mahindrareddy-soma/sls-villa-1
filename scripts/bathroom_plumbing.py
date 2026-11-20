"""Bathroom plumbing coordination envelopes. Local X increases west, Z north."""

import math


KEY = "bathroomPlumbing"
DIAMETERS = {"soil": .110, "waste": .050, "greywater": .075, "water": .032}
COLORS = {
    "bathSoil": [.33, .27, .23, 1],
    "bathWaste": [.49, .25, .66, 1],
    "bathGreywater": [.49, .25, .66, 1],
    "bathWater": [.10, .42, .73, 1],
}


def cylinder(start, end, radius, sides=12):
    """Create an outward-facing pipe envelope for the viewer and GLB exporter."""
    length = math.dist(start, end)
    axis = [(b - a) / length for a, b in zip(start, end)]
    ref = (0, 1, 0) if abs(axis[1]) < .9 else (1, 0, 0)
    u = (ref[1]*axis[2] - ref[2]*axis[1],
         ref[2]*axis[0] - ref[0]*axis[2],
         ref[0]*axis[1] - ref[1]*axis[0])
    u_length = math.hypot(*u)
    u = [value / u_length for value in u]
    v = (axis[1]*u[2] - axis[2]*u[1],
         axis[2]*u[0] - axis[0]*u[2],
         axis[0]*u[1] - axis[1]*u[0])
    offsets = [
        [radius * (a*math.cos(t) + b*math.sin(t)) for a, b in zip(u, v)]
        for t in (i*math.tau/sides for i in range(sides))
    ]
    vertices = [[a+b for a, b in zip(point, offset)] for point in (start, end) for offset in offsets]
    faces = [list(range(sides-1, -1, -1)), list(range(sides, 2*sides))]
    faces += [[i, (i+1)%sides, (i+1)%sides+sides, i+sides] for i in range(sides)]
    return vertices, faces


def apply(model):
    if KEY in model:
        return
    ox, oz = model["buildingOrigin"]
    objects = model["objects"]
    levels = model["levels"]
    model["materials"].update(COLORS)
    runs = []

    def run(name, system, floor, exposure, points):
        diameter = DIAMETERS[system]
        kind = "bath-plumbing-" + exposure
        runs.append(dict(name=name, system=system, floor=floor, exposure=exposure,
                         diameter=diameter, localPoints=points))
        world = [(x+ox, y, z+oz) for x, y, z in points]
        for i, (start, end) in enumerate(zip(world, world[1:]), 1):
            vertices, faces = cylinder(start, end, diameter/2)
            objects.append(dict(name=f"Bathroom plumbing · {name} · {i}", floor=floor,
                                kind=kind, mat="bath"+system.title(), vertices=vertices, faces=faces))

    def fixture(name):
        obj = next(o for o in objects if o["floor"] == 0 and o["name"] == name)
        return obj["p"][0]-ox, obj["p"][2]-oz

    door = next(o for o in objects if o["floor"] == 0 and
                o["name"] == "D2 • 0.750 × 2.100 m" and abs(o["p"][2]-oz-.1) < 1e-8)
    door_west_edge = door["p"][0]-ox+door["s"][0]/2
    # Keep the drops west of the door frame, within the upper bathroom wall
    # bay and clear of the upper south-window chajjas.
    south_water = (door_west_edge+.083, -.262)
    south_soil = (door_west_edge+.188, -.207)
    rear_layout = {r["floor"]:r for r in model.get("rearBathroomLayout", {}).get("floors", [])}
    # Keep the greywater envelope east of the upper south chajja edge.
    south_grey = (2.85, -.324) if rear_layout else (south_soil[0]+.125, -.245)
    common_aligned_stack = set(rear_layout) == {1, 2}
    upper_south_soil = (rear_layout[1]["toiletOutletLocal"][0], -.170) if common_aligned_stack else south_soil
    soil_offset_bottom = 3.565
    soil_offset_top = 3.932

    def rear_bathroom_west_wall(floor):
        segments = [o for o in objects if o["floor"] == floor and
                    o["name"] == "Rear bathroom front" and
                    abs(o["p"][1]-o["s"][1]/2-levels[floor]) < 1e-8]
        west = max(segments, key=lambda o: o["p"][0])
        x = west["p"][0]-ox
        half_width = west["s"][0]/2
        return x-half_width, x+half_width

    west_wall = rear_bathroom_west_wall(1)
    assert all(math.isclose(a, b) for a, b in zip(west_wall, rear_bathroom_west_wall(2)))
    water_edge = south_water[0]-DIAMETERS["water"]/2
    grey_edge = south_grey[0]+DIAMETERS["greywater"]/2
    assert west_wall[0] < min(water_edge, upper_south_soil[0]-DIAMETERS["soil"]/2)
    assert max(south_soil[0]+DIAMETERS["soil"]/2, grey_edge) < west_wall[1]
    south_center = (min(water_edge, upper_south_soil[0]-DIAMETERS["soil"]/2)+grey_edge)/2
    # West stack is directly outboard of P07. The drops pass through the
    # powder-room canopy beside the house wall, south of its hinged door.
    p07 = next(o for o in objects if o["floor"] == 1 and o["name"] == "P07 • traced pillar location")
    pillar_x, _, pillar_z = p07["p"]
    west_soil = (pillar_x-ox+p07["s"][0]/2+.175, pillar_z-oz+.050)
    west_water = (pillar_x-ox+p07["s"][0]/2+.150, pillar_z-oz-.078)
    west_grey = (west_soil[0]+.030, west_water[1]-.129)

    def vertical(name, system, floor, exposure, xz, bottom, top):
        x, z = xz
        run(name, system, floor, exposure, [(x, bottom, z), (x, top, z)])

    for floor in (1, 2):
        y = levels[floor]
        if floor in rear_layout:
            r = rear_layout[floor]
            wc_x, wc_y, south_face = r["toiletOutletLocal"]
            soil_x, soil_z = upper_south_soil
            run("SE rear wall-hung WC outlet through south wall", "soil", floor, "concealed",
                [(wc_x, wc_y, south_face), (wc_x, wc_y, -.008)])
            soil_points = [(wc_x, wc_y, -.008), (wc_x, wc_y-.005, soil_z)]
            if not common_aligned_stack:
                soil_points.append((soil_x, wc_y-.012, soil_z))
            run("SE rear WC exterior outlet into soil stack", "soil", floor, "exposed", soil_points)
            xg, zg = south_grey
            bx, bz = r["handwashLocalX"], r["handwashDrainLocalZ"]
            dx, dz = r["showerDrainLocalXZ"]
            junction = (bx, y-.051, .59)
            run("SE rear bathroom handwash waste", "waste", floor, "concealed",
                [(bx, y+.785, bz), (bx, y-.039, bz), junction])
            run("SE rear bathroom shower drain", "waste", floor, "concealed",
                [(dx, y+.004, dz), (dx, y-.035, dz), (dx, y-.039, .59), junction])
            run("SE rear bathroom combined greywater branch", "greywater", floor, "concealed",
                [junction, (xg, y-.061, .59), (xg, y-.074, -.008)])
            run("SE rear bathroom greywater wall outlet", "greywater", floor, "exposed",
                [(xg, y-.074, -.008), (xg, y-.085, zg)])
            xw, zw = south_water
            tap_x = r["showerTapLocalX"]
            run("SE rear bathroom supply through south wall", "water", floor, "exposed",
                [(xw, y+.45, zw), (xw, y+.45, -.008)])
            run("SE rear shower cold-water branch", "water", floor, "concealed",
                [(xw, y+.45, -.008), (xw, y+.45, .255), (tap_x, y+.45, .255),
                 (tap_x, y+1.08, .231)])
            run("SE rear handwash cold-water branch", "water", floor, "concealed",
                [(bx, y+.45, .255), (bx, y+.896, .255)])
            run("SE rear wall-hung toilet cold-water branch", "water", floor, "concealed",
                [(wc_x, y+.45, .255), (wc_x, y+1.02, .219)])
            continue
        x, z = south_soil
        wc = (1.05, y+.198, .85)
        junction = (1.05, y+.182, .34)
        run("SE rear bathroom WC", "soil", floor, "concealed",
            [wc, junction, (x-.145, y+.145, .34), (x, y+.138, .21), (x, y+.131, -.008)])
        run("SE rear bathroom wall outlet", "soil", floor, "exposed",
            [(x, y+.131, -.008), (x, y+.125, z)])
        xg, zg = south_grey
        grey_junction = (2.66, y-.056, .61)
        run("SE rear bathroom handwash waste", "waste", floor, "concealed",
            [(1.70, y+.74, .85), (1.70, y-.037, .85), grey_junction])
        run("SE rear bathroom shower drain reservation", "waste", floor, "concealed",
            [(2.65, y+.024, 1.43), (2.65, y-.039, 1.43), grey_junction])
        run("SE rear bathroom combined greywater branch", "greywater", floor, "concealed",
            [grey_junction, (xg, y-.062, .38), (xg, y-.070, -.008)])
        run("SE rear bathroom greywater wall outlet", "greywater", floor, "exposed",
            [(xg, y-.070, -.008), (xg, y-.085, zg)])
        xw, zw = south_water
        run("SE rear bathroom supply through south wall", "water", floor, "exposed",
            [(xw, y+.45, zw), (xw, y+.45, -.008)])
        run("SE rear bathroom cold-water branches", "water", floor, "concealed",
            [(xw, y+.45, -.008), (xw, y+.45, .47), (1.05, y+.45, .47), (1.05, y+.45, .71)])
        run("SE rear bathroom basin cold water", "water", floor, "concealed",
            [(1.70, y+.45, .47), (1.70, y+.45, .78), (1.70, y+.74, .78)])

    x, z = west_soil
    xw, zw = west_water
    y = levels[1]
    west_junction = (7.38, y+.153, 6.22)
    run("Bedroom 1 bathroom WC", "soil", 1, "concealed",
        [(6.80, y+.195, 6.65), (6.80, y+.182, 6.22), west_junction, (7.755, y+.136, 6.22)])
    run("Bedroom 1 bathroom west outlet", "soil", 1, "exposed",
        [(7.755, y+.136, 6.22), (x, y+.128, 6.22), (x, y+.125, z)])
    xg, zg = west_grey
    west_grey_junction = (7.55, y-.075, 6.67)
    run("Bedroom 1 bathroom handwash waste", "waste", 1, "concealed",
        [(7.45, y+.74, 6.65), (7.45, y-.069, 6.65), west_grey_junction])
    run("Bedroom 1 bathroom shower drain reservation", "waste", 1, "concealed",
        [(5.40, y+.024, 7.18), (5.40, y-.035, 7.18),
         (5.40, y-.045, 6.67), west_grey_junction])
    run("Bedroom 1 bathroom combined greywater branch", "greywater", 1, "concealed",
        [west_grey_junction, (7.755, y-.081, 6.67)])
    run("Bedroom 1 bathroom west greywater outlet", "greywater", 1, "exposed",
        [(7.755, y-.081, 6.67), (xg+.110, y-.088, 6.67),
         (xg+.110, y-.380, 6.67), (xg+.110, y-.397, zg), (xg, y-.404, zg)])
    run("Bedroom 1 bathroom supply through west wall", "water", 1, "exposed",
        [(xw, y+.45, zw), (xw, y+.45, 6.28), (7.755, y+.45, 6.28)])
    run("Bedroom 1 bathroom cold-water branches", "water", 1, "concealed",
        [(7.755, y+.45, 6.28), (6.80, y+.45, 6.28), (6.80, y+.45, 6.54)])
    run("Bedroom 1 bathroom basin cold water", "water", 1, "concealed",
        [(7.45, y+.45, 6.28), (7.45, y+.45, 6.57), (7.45, y+.74, 6.57)])

    for label, system, pos, start, stops in [
        ("South soil stack", "soil", upper_south_soil,
         soil_offset_top if common_aligned_stack else levels[1], [levels[2], levels[2]+.220, levels[3], 11.45]),
        ("South cold-water riser", "water", south_water, levels[1], [levels[2], levels[2]+.45]),
        ("South greywater stack", "greywater", south_grey, levels[1],
         [levels[2]-.085, levels[2], levels[2]+.18]),
        ("West soil stack beside P07", "soil", west_soil, 3.55, [levels[1]+.125, levels[2], levels[3], 11.55]),
        ("West cold-water riser beside P07", "water", west_water, 3.55, [levels[1]+.45]),
        ("West greywater stack beside P07", "greywater", west_grey, 3.55,
         [levels[1]-.112, levels[1]+.18]),
    ]:
        for bottom, top in zip([start]+stops, stops):
            floor = 3 if bottom >= levels[3] else 2 if bottom >= levels[2] else 1
            vertical(label, system, floor, "exposed", pos, bottom, top)

    for system, drop, bottom in [
        ("soil", south_soil, -.77),
        ("greywater", south_grey, -.60),
        ("water", south_water, -.44),
    ]:
        top = soil_offset_bottom if common_aligned_stack and system == "soil" else levels[1]
        vertical("South straight drop beside utility door", system, 0, "exposed", drop, .624, top)
        vertical("South drop through utility platform", system, 0, "concealed", drop, 0, .624)
        vertical("South drop below grade", system, 0, "buried", drop, bottom, 0)

    if common_aligned_stack:
        x0, z0 = upper_south_soil
        x1, z1 = south_soil
        run("South soil offset above the utility canopy", "soil", 0, "exposed",
            [(x0, soil_offset_top, z0), (x1, soil_offset_top-abs(x1-x0), z0),
             (x1, soil_offset_bottom, z1)])

    x, y, _ = door["p"]
    width, height, _ = door["s"]
    window_chajja = next(o for o in objects if o["name"] == "R46 South chajja 04")
    back = max(v[2] for v in window_chajja["vertices"])
    left, right = x-width/2-.05, x+width/2+.005
    projection, thickness, fall = .60, .075, .015
    soffit = y+height/2+.19
    base = [[left, soffit, back], [right, soffit, back],
            [right, soffit-fall, back-projection], [left, soffit-fall, back-projection]]
    objects.append(dict(name="South utility door chajja", floor=0, kind="chajja",
                        mat=window_chajja["mat"], vertices=base+[[x,y+thickness,z] for x,y,z in base],
                        faces=window_chajja["faces"]))
    model["southUtilityDoorChajja"] = dict(width=right-left, projection=projection, thickness=thickness,
                                           soffitAtWall=soffit, fall=fall,
                                           status="Coordination envelope. Supports and weathering require site design.")

    vertical("West concealed drop through powder-room canopy zone", "soil", 0, "concealed", west_soil, 0, 3.55)
    vertical("West concealed drop through powder-room canopy zone", "water", 0, "concealed", west_water, 0, 3.55)
    vertical("West concealed greywater drop through powder-room canopy zone", "greywater", 0, "concealed",
             west_grey, 0, 3.55)
    vertical("West drop below grade", "soil", 0, "buried", west_soil, -.812, 0)
    vertical("West drop below grade", "water", 0, "buried", west_water, -.44, 0)
    vertical("West greywater drop below grade", "greywater", 0, "buried", west_grey, -.60, 0)

    # Ground fixture branches keep their drainage systems separate below grade.
    soil_junctions = [(9.98, -.725, 3.35), (9.98, -.690, 5.56)]
    grey_junctions = [(10.31, -.705, 3.35), (10.31, -.665, 5.56)]
    water_junctions = [(10.62, -.44, 3.48), (10.62, -.44, 5.65)]
    for index, (title, wc_name, basin_name) in enumerate([
        ("Guest bathroom", "R26 Bathroom WC north-facing base", "R26 Bathroom east wall basin"),
        ("Powder room", "R26 Powder WC east-facing base", "R26 Powder compact north basin"),
    ]):
        wx, wz = fixture(wc_name)
        bx, bz = fixture(basin_name)
        ux, uy, uz = water_junctions[index]
        for name, system, x, z, top, depth, end in [
            ("WC soil", "soil", wx, wz, .78, -.57, soil_junctions[index]),
            ("Handwash waste", "waste", bx, bz, 1.30, -.55, grey_junctions[index]),
            ("WC supply", "water", wx-.15, wz-.08, 1.03, uy, (ux, uy, uz)),
            ("Basin supply", "water", bx+.13, bz-.10, 1.29, uy, (ux, uy, uz)),
        ]:
            point = (x, z)
            vertical(f"{title} {name} fixture tail", system, 0, "concealed", point, 0, top)
            route = [(x, 0, z), (x, depth, z)]
            if index == 0 and system == "waste":
                # Cross above the foul collector before dropping to the separate tee.
                route.append((10.12, -.60, z))
            run(f"{title} {name} below grade", system, 0, "buried", [*route, end])

    dx, dz = fixture("R26 Bathroom linear shower drain")
    shower = (dx, dz)
    vertical("Guest shower drain fixture tail", "waste", 0, "concealed", shower, 0, .624)
    run("Guest shower drain below grade", "waste", 0, "buried",
        [(dx, 0, dz), (dx, -.55, dz), grey_junctions[0]])
    dx, dz = fixture("R26 Bathroom shower north wall riser")
    vertical("Guest shower supply fixture tail", "water", 0, "concealed", (dx, dz), 0, 1.25)
    run("Guest shower supply below grade", "water", 0, "buried",
        [(dx, 0, dz), (dx, -.44, dz), water_junctions[0]])

    west_buried = (9.98, -.829, 5.56)
    water_join = (10.62, -.44, -1.95)
    run("West stack to buried foul collector", "soil", 0, "buried",
        [(west_soil[0], -.812, west_soil[1]), (9.55, -.824, west_soil[1]),
         west_buried])
    run("West buried foul collector", "soil", 0, "buried",
        [soil_junctions[1], west_buried, (9.98, -.88, 3.35), (9.98, -.99, -2.13)])
    run("Guest bathroom to west foul collector", "soil", 0, "buried",
        [soil_junctions[0], (9.98, -.88, 3.35)])
    sewer_join = (9.98, -.99, -2.13)
    sx, sz = south_soil
    run("South buried foul collector", "soil", 0, "buried",
        [(sx, -.77, sz), (sx, -.81, -2.13), sewer_join])
    run("Foul outlet reservation", "soil", 0, "buried",
        [sewer_join, (9.98, -1.04, -4.17)])
    grey_join = (10.31, -.81, -2.35)
    xg, zg = west_grey
    run("West stack to buried greywater collector", "greywater", 0, "buried",
        [(xg, -.60, zg), (9.65, -.632, zg), grey_junctions[1]])
    run("West buried greywater collector", "greywater", 0, "buried",
        [grey_junctions[1], grey_junctions[0], grey_join])
    xg, zg = south_grey
    run("South buried greywater collector", "greywater", 0, "buried",
        [(xg, -.60, zg), (xg, -.64, -2.35), grey_join])
    run("Greywater outlet reservation", "greywater", 0, "buried",
        [grey_join, (10.31, -.85, -4.17)])
    sx, sz = south_water
    run("South buried cold-water feed", "water", 0, "buried",
        [(sx, -.44, sz), (sx, -.44, -1.95), water_join])
    run("West buried cold-water feed", "water", 0, "buried",
        [water_join, *water_junctions, (west_water[0], -.44, west_water[1])])
    run("Cold-water inlet reservation", "water", 0, "buried",
        [water_join, (10.62, -.44, -4.17)])

    model[KEY] = dict(
        status="Concept routing and pipe envelopes",
        bathrooms={"0": ["Guest bathroom", "Powder room"], "1": ["SE rear bathroom", "Bedroom 1 bathroom"],
                   "2": ["SE rear bathroom"]},
        south=dict(soilStackLocalXZ=upper_south_soil, greywaterStackLocalXZ=south_grey, coldWaterRiserLocalXZ=south_water,
                   alignmentWallLocalX=west_wall, pipeGroupCenterLocalX=south_center,
                   groundDoor="Kitchen / utility door",
                   groundDropLocalXZ={"soil": south_soil, "greywater": south_grey, "water": south_water},
                   soilOffsetAboveCanopy=common_aligned_stack, straightVerticalDrop=True, exposedDropBottom=.624),
        west=dict(soilStackLocalXZ=west_soil, greywaterStackLocalXZ=west_grey, coldWaterRiserLocalXZ=west_water,
                  reference="P07 west face", groundDoors=["Living garden door", "Powder north hinged door", "Guest / bathroom door"]),
        runs=runs,
        drainage={"soil":"WC only", "greywater":"Shower and handwash", "separateBelowGrade":True},
        limits=["Pipe diameters and buried levels are coordination envelopes.",
                "Upper shower drains use the modeled rear shower placement and a Bedroom 1 bathroom reservation.",
                "Vent terminations, traps, access, sleeves, anchorage, waterproofing, supply design and outlet invert/authority connections require plumbing and structural coordination.",
                "South exposed drops continue through the raised utility platform to grade, with canopy and platform sleeves to coordinate. Ground bathroom fixture tails remain concealed.",
                "No second-floor west bathroom exists in the current layout. The west soil stack continues through that elevation as a vent."],
    )
    model["notes"].insert(0, "Bathroom plumbing: separate toilet, shower/handwash and cold-water routes. The rear wall-hung WC outlets pass straight through the south wall into the soil stack, which offsets above the canopy to the retained utility-side drop. The west ground drops remain concealed. Confirm wall-hung fittings, sleeves and final connections.")
