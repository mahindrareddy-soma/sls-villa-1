"""Bathroom plumbing coordination envelopes. Local X increases west, Z north."""

import math


KEY = "bathroomPlumbing"
DIAMETERS = {"soil": .110, "waste": .050, "water": .032}
COLORS = {
    "bathSoil": [.33, .27, .23, 1],
    "bathWaste": [.33, .27, .23, 1],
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


def bent_pipe(points, radius, sides=12):
    """Join straight sections with shared mitred rings along a planar offset."""
    axes = [[(b-a)/math.dist(start, end) for a, b in zip(start, end)]
            for start, end in zip(points, points[1:])]
    dx, _, dz = [b-a for a, b in zip(points[0], points[-1])]
    width = math.hypot(dx, dz)
    normal = (-dz/width, 0, dx/width)
    vertices = []
    for i, point in enumerate(points):
        before = axes[max(0, i-1)]
        after = axes[min(i, len(axes)-1)]
        tangent = [a+b for a, b in zip(before, after)]
        length = math.hypot(*tangent)
        tangent = [value/length for value in tangent]
        tx, ty, tz = tangent
        nx, _, nz = normal
        in_plane = (ty*nz, tz*nx-tx*nz, -ty*nx)
        stretch = 1/sum(a*b for a, b in zip(tangent, after))
        for j in range(sides):
            theta = j*math.tau/sides
            vertices.append([p+radius*(math.cos(theta)*n+math.sin(theta)*v*stretch)
                             for p, n, v in zip(point, normal, in_plane)])
    last = (len(points)-1)*sides
    faces = [list(range(sides-1, -1, -1)), list(range(last, last+sides))]
    for ring in range(0, last, sides):
        for j in range(sides):
            k = (j+1)%sides
            faces.append([ring+j, ring+k, ring+k+sides, ring+j+sides])
    return vertices, faces


def apply(model):
    if KEY in model:
        return
    ox, oz = model["buildingOrigin"]
    objects = model["objects"]
    levels = model["levels"]
    model["materials"].update(COLORS)
    runs = []

    def run(name, system, floor, exposure, points, *, mitred=False):
        diameter = DIAMETERS[system]
        kind = "bath-plumbing-" + exposure
        runs.append(dict(name=name, system=system, floor=floor, exposure=exposure,
                         diameter=diameter, localPoints=points))
        world = [(x+ox, y, z+oz) for x, y, z in points]
        sections = [bent_pipe(world, diameter/2)] if mitred else [
            cylinder(start, end, diameter/2) for start, end in zip(world, world[1:])
        ]
        for i, (vertices, faces) in enumerate(sections, 1):
            objects.append(dict(name=f"Bathroom plumbing · {name} · {i}", floor=floor,
                                kind=kind, mat="bath"+system.title(), vertices=vertices, faces=faces))

    def fixture(name):
        obj = next(o for o in objects if o["floor"] == 0 and o["name"] == name)
        return obj["p"][0]-ox, obj["p"][2]-oz

    def south_roof_top(xz):
        """Intersect the drop centreline with the modeled tile top face."""
        x, z = xz[0]+ox, xz[1]+oz
        for tile in objects:
            if tile["name"] != "R25 South terracotta tile":
                continue
            px, py, pz = tile["p"]
            length, thickness, width = tile["s"]
            qx, qy, qz, qw = tile["quat"]
            normal_y = 1-2*(qx*qx+qz*qz)
            normal_z = 2*(qy*qz+qx*qw)
            axis_y = 2*(qx*qy+qz*qw)
            axis_z = 2*(qx*qz-qy*qw)
            y = py+(thickness/2-normal_z*(z-pz))/normal_y
            if abs(x-px) <= width/2 and abs(axis_y*(y-py)+axis_z*(z-pz)) <= length/2:
                return y
        raise ValueError(f"No south canopy tile at pipe drop {xz}")

    # Align the full pipe envelope on the south facade with the centre of
    # the rear bathroom partition segment west of its door.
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
    south_center = sum(west_wall)/2
    separation = .155
    water_x = south_center-(separation+(DIAMETERS["soil"]-DIAMETERS["water"])/2)/2
    south_soil = (water_x+separation, -.182)
    south_water = (water_x, -.262)
    south_offset_stub = .10
    south_soil_drop = (3.007, -.215)
    south_water_drop = (3.250, south_water[1])
    # West stack is directly outboard of P07. Both drops pass through the
    # nonstructural powder-room canopy zone, south of its sliding door.
    p07 = next(o for o in objects if o["floor"] == 1 and o["name"] == "P07 • traced pillar location")
    pillar_x, _, pillar_z = p07["p"]
    west_soil = (pillar_x-ox+p07["s"][0]/2+.175, pillar_z-oz+.050)
    west_water = (pillar_x-ox+p07["s"][0]/2+.150, pillar_z-oz-.078)

    def vertical(name, system, floor, exposure, xz, bottom, top):
        x, z = xz
        run(name, system, floor, exposure, [(x, bottom, z), (x, top, z)])

    for floor in (1, 2):
        y = levels[floor]
        x, z = south_soil
        wc = (1.05, y+.198, .85)
        junction = (1.05, y+.182, .34)
        run("SE rear bathroom WC", "soil", floor, "concealed",
            [wc, junction, (x-.145, y+.145, .34), (x, y+.138, .21), (x, y+.131, -.008)])
        run("SE rear bathroom wall outlet", "soil", floor, "exposed",
            [(x, y+.131, -.008), (x, y+.125, z)])
        run("SE rear bathroom basin drain", "waste", floor, "concealed",
            [(1.70, y+.74, .85), (1.70, y+.225, .85), (1.70, y+.16697, .34)])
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
    run("Bedroom 1 bathroom basin drain", "waste", 1, "concealed",
        [(7.45, y+.74, 6.65), (7.45, y+.22, 6.65), west_junction])
    run("Bedroom 1 bathroom supply through west wall", "water", 1, "exposed",
        [(xw, y+.45, zw), (xw, y+.45, 6.28), (7.755, y+.45, 6.28)])
    run("Bedroom 1 bathroom cold-water branches", "water", 1, "concealed",
        [(7.755, y+.45, 6.28), (6.80, y+.45, 6.28), (6.80, y+.45, 6.54)])
    run("Bedroom 1 bathroom basin cold water", "water", 1, "concealed",
        [(7.45, y+.45, 6.28), (7.45, y+.45, 6.57), (7.45, y+.74, 6.57)])

    for label, system, pos, start, stops in [
        ("South soil stack", "soil", south_soil, levels[1]+.125+south_offset_stub, [levels[2], levels[2]+.125, levels[3], 11.45]),
        ("South cold-water riser", "water", south_water, levels[1]+.45+south_offset_stub, [levels[2], levels[2]+.45]),
        ("West soil stack beside P07", "soil", west_soil, 3.55, [levels[1]+.125, levels[2], levels[3], 11.55]),
        ("West cold-water riser beside P07", "water", west_water, 3.55, [levels[1]+.45]),
    ]:
        for bottom, top in zip([start]+stops, stops):
            floor = 3 if bottom >= levels[3] else 2 if bottom >= levels[2] else 1
            vertical(label, system, floor, "exposed", pos, bottom, top)

    roof_drop_y = {}
    for system, upper, drop, branch_y, bottom in [
        ("soil", south_soil, south_soil_drop, levels[1]+.125, -.77),
        ("water", south_water, south_water_drop, levels[1]+.45, -.44),
    ]:
        x, z = upper
        dx, dz = drop
        roof_y = south_roof_top(drop)
        offset_y = roof_y+math.hypot(dx-x, dz-z)
        assert offset_y <= branch_y, "Keep the first-floor entry on the upper vertical stack"
        roof_drop_y[system] = roof_y
        run("South roof-level 45-degree offset and drop beside utility door",
            system, 0, "exposed",
            [(x, branch_y+south_offset_stub, z), (x, offset_y, z),
             (dx, roof_y, dz), (dx, .624, dz)], mitred=True)
        vertical("South drop through utility platform", system, 0, "concealed", drop, 0, .624)
        vertical("South drop below grade", system, 0, "buried", drop, bottom, 0)

    door = next(o for o in objects if o["floor"] == 0 and
                o["name"] == "D2 • 0.750 × 2.100 m" and abs(o["p"][2]-oz-.1) < 1e-8)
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
    vertical("West drop below grade", "soil", 0, "buried", west_soil, -.812, 0)
    vertical("West drop below grade", "water", 0, "buried", west_water, -.44, 0)

    # Ground bathroom branches connect below grade. Keep water and foul
    # collection at different levels and reserve separate site connection points.
    waste_junctions = [(9.98, -.725, 3.35), (9.98, -.690, 5.56)]
    water_junctions = [(10.62, -.44, 3.48), (10.62, -.44, 5.65)]
    for index, (title, wc_name, basin_name) in enumerate([
        ("Guest bathroom", "R26 Bathroom WC north-facing base", "R26 Bathroom east wall basin"),
        ("Powder room", "R26 Powder WC east-facing base", "R26 Powder compact north basin"),
    ]):
        wx, wz = fixture(wc_name)
        bx, bz = fixture(basin_name)
        sx, sy, sz = waste_junctions[index]
        ux, uy, uz = water_junctions[index]
        for name, system, x, z, top, depth, end in [
            ("WC soil", "soil", wx, wz, .78, -.57, (sx, sy, sz)),
            ("Basin waste", "waste", bx, bz, 1.30, -.55, (sx, sy, sz)),
            ("WC supply", "water", wx-.15, wz-.08, 1.03, uy, (ux, uy, uz)),
            ("Basin supply", "water", bx+.13, bz-.10, 1.29, uy, (ux, uy, uz)),
        ]:
            point = (x, z)
            vertical(f"{title} {name} fixture tail", system, 0, "concealed", point, 0, top)
            run(f"{title} {name} below grade", system, 0, "buried",
                [(x, 0, z), (x, depth, z), end])

    dx, dz = fixture("R26 Bathroom linear shower drain")
    shower = (dx, dz)
    vertical("Guest shower drain fixture tail", "waste", 0, "concealed", shower, 0, .624)
    run("Guest shower drain below grade", "waste", 0, "buried",
        [(dx, 0, dz), (dx, -.55, dz), waste_junctions[0]])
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
        [waste_junctions[1], west_buried, (9.98, -.88, 3.35), (9.98, -.99, -2.13)])
    run("Guest bathroom to west foul collector", "soil", 0, "buried",
        [waste_junctions[0], (9.98, -.88, 3.35)])
    sewer_join = (9.98, -.99, -2.13)
    sx, sz = south_soil_drop
    run("South buried foul collector", "soil", 0, "buried",
        [(sx, -.77, sz), (sx, -.81, -2.13), sewer_join])
    run("Foul outlet reservation", "soil", 0, "buried",
        [sewer_join, (9.98, -1.04, -4.17)])
    sx, sz = south_water_drop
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
        south=dict(soilStackLocalXZ=south_soil, coldWaterRiserLocalXZ=south_water,
                   alignmentWallLocalX=west_wall, pipeGroupCenterLocalX=south_center,
                   groundDoor="Kitchen / utility door", groundDropLocalXZ={"soil": south_soil_drop, "water": south_water_drop},
                   offsetBendsDegrees=[45, 45], verticalDropStartsAtCanopyTop=roof_drop_y, exposedDropBottom=.624),
        west=dict(soilStackLocalXZ=west_soil, coldWaterRiserLocalXZ=west_water,
                  reference="P07 west face", groundDoors=["Living garden door", "Powder north slider", "Guest / bathroom door"]),
        runs=runs,
        limits=["Pipe diameters and buried levels are coordination envelopes.",
                "Vent terminations, traps, access, sleeves, anchorage, waterproofing, supply design and outlet invert/authority connections require plumbing and structural coordination.",
                "South exposed drops continue through the raised utility platform to grade, with canopy and platform sleeves to coordinate. Ground bathroom fixture tails remain concealed.",
                "No second-floor west bathroom exists in the current layout. The west soil stack continues through that elevation as a vent."],
    )
    model["notes"].insert(0, "Bathroom plumbing: all five modeled bathrooms. South pipe group centered on the wall section west of the first/second rear bathroom doors; west stack directly beside P07. South drops turn vertical at the tiled canopy surface, pass west of the new utility-door chajja and continue through the raised platform to grade; ground bathroom branches are buried. Pipe routes and sleeves are coordination envelopes.")
