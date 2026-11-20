"""Owner fixture layout for selected upper south/rear bathrooms."""
import math


def apply(model, floors):
    ox, oz = model["buildingOrigin"]
    levels = model["levels"]
    objects = model["objects"]
    rooms = []
    for floor in floors:
        ffl = levels[floor]
        south = next(o for o in objects if o["floor"] == floor and o["name"] == "Rear wall"
                     and o["p"][0]-o["s"][0]/2 < ox+1 < o["p"][0]+o["s"][0]/2)
        west = next(o for o in objects if o["floor"] == floor and o["name"] == "Rear bathroom side")
        north = next(o for o in objects if o["floor"] == floor and o["name"] == "Rear bathroom front")
        east = next(o for o in objects if o["floor"] == floor and o["name"] == "Left side wall"
                    and o["p"][2]-o["s"][2]/2 < oz+.3 < o["p"][2]+o["s"][2]/2)
        door = next(o for o in objects if o["floor"] == floor and o["name"].startswith("D2 •")
                    and abs(o["p"][2]-oz-1.925) < 1e-8)
        south_face = south["p"][2]+south["s"][2]/2-oz
        north_face = north["p"][2]-north["s"][2]/2-oz
        west_face = west["p"][0]-west["s"][0]/2-ox
        east_face = east["p"][0]+east["s"][0]/2-ox
        basin_x = door["p"][0]-ox
        wc_width, wc_depth = .380, .540
        wc_bay = (west_face-.9144, west_face)
        wc_x = sum(wc_bay)/2
        shower_edge = 1.12
        entry_width = .750
        shower_end = north_face-entry_width
        tap_x = (east_face+shower_edge)/2

        objects[:] = [o for o in objects if not (
            o["floor"] == floor and o["name"] in ("WC", "Vanity")
            and o["p"][0]-ox < west_face and o["p"][2]-oz < north_face
        )]

        def box(name, x, z, w, h, d, y, mat="white", kind="furniture"):
            objects.append(dict(name=f"Rear bathroom {name}", floor=floor, kind=kind, mat=mat,
                                p=[ox+x, ffl+y, oz+z], s=[w,h,d], rot=0))

        # Wall-mounted pan. The nested rim profiles leave an open bowl above the pan.
        pan_center = south_face+wc_depth/2
        ring_size = 24
        rings = [(.137,.193,.175), (wc_width/2,wc_depth/2,.414),
                 (.135,.196,.414), (.085,.124,.278)]
        vertices = [[ox+wc_x+rx*math.cos(i*math.tau/ring_size), ffl+y,
                     oz+pan_center+rz*math.sin(i*math.tau/ring_size)]
                    for rx,rz,y in rings for i in range(ring_size)]
        faces = [list(range(ring_size))]
        for level in range(len(rings)-1):
            for i in range(ring_size):
                a=level*ring_size+i
                b=level*ring_size+(i+1)%ring_size
                faces.append([a,a+ring_size,b+ring_size,b])
        faces.append(list(range(len(vertices)-1,len(vertices)-ring_size-1,-1)))
        objects.append(dict(name="Rear bathroom wall-hung toilet pan", floor=floor, kind="furniture",
                            mat="white", vertices=vertices, faces=faces))
        box("south-wall toilet mounting block",wc_x,south_face+.085,.300,.245,.170,.299)
        box("toilet flush plate",wc_x,south_face+.009,.215,.130,.018,1.02,"trim")
        box("handwash vanity",basin_x,south_face+.218,.550,.330,.436,.620)
        box("handwash countertop",basin_x,south_face+.222,.570,.042,.444,.806)
        box("handwash bowl inset",basin_x,south_face+.238,.385,.008,.258,.829,"floor")
        box("handwash tap",basin_x,south_face+.06,.05,.135,.050,.896,"stainless31")
        box("handwash mirror",basin_x,south_face+.017,.54,.64,.034,1.42,"glass")

        pillar = next(o for o in objects if o["floor"] == floor and o["kind"] == "pillar"
                      and o["name"].startswith("P01 "))
        pillar_west = pillar["p"][0]+pillar["s"][0]/2-ox
        pillar_north = pillar["p"][2]+pillar["s"][2]/2-oz
        for a, z0, z1 in [(pillar_west,south_face,pillar_north), (east_face,pillar_north,north_face)]:
            box("east shower floor",(a+shower_edge)/2,(z0+z1)/2,shower_edge-a,
                .005,z1-z0,.003,"floor","floor")
        box("fixed shower glass",shower_edge,(south_face+shower_end)/2,.012,2.0,
            shower_end-south_face,.01+1.0,"glass")
        box("shower glass edge rail",shower_edge,shower_end-.009,.023,2.0,.018,1.01,"trim")
        box("south-wall shower mixer",tap_x,south_face+.029,.178,.094,.058,1.08,"stainless31")
        box("south-wall shower riser",tap_x,south_face+.036,.028,.965,.028,1.596,"stainless31")
        box("shower head",tap_x,south_face+.168,.235,.026,.155,2.075,"stainless31")
        shower_drain = (tap_x,south_face+.540)
        box("shower floor drain",*shower_drain,.120,.006,.120,.008,"trim")

        rooms.append(dict(floor=floor, roomBoundsLocal=[east_face,west_face,south_face,north_face],
                          toiletBayLocalX=wc_bay, toiletOutletLocal=[wc_x,ffl+.225,south_face],
                          handwashLocalX=basin_x, handwashDrainLocalZ=south_face+.238,
                          showerLocalX=[east_face,shower_edge], showerNorthEntryWidth=entry_width,
                          showerEntryLocalZ=[shower_end,north_face], showerTapLocalX=tap_x,
                          showerDrainLocalXZ=shower_drain))
    model["rearBathroomLayout"] = dict(floors=rooms, scope="Bathroom fixtures and supply/drain outlets",
                                     coordination="Confirm wall-hung carrier, fittings, finishes and glazing hardware.")
