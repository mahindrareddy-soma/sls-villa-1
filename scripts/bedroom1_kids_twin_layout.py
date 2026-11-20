"""Two-child furniture layout; retain all construction and opening geometry."""
KEY = 'bedroom1KidsTwinLayout'


def in_scope(o):
    return o['floor'] == 1 and (
        o['name'] in ['Bedroom 1 bed base', 'Bedroom 1 mattress',
                      'Bedroom 1 low west headboard', 'Bedroom 1 pillow',
                      'Bedroom 1 south cupboard', 'Bedroom 1 cupboard sliding front',
                      'Bedroom 1 cupboard recessed pull']
        or o['name'].startswith(('Bedroom 1 NE L study ', 'Bedroom 1 kids ')))


def apply(model):
    if model.get(KEY):
        return
    ox, oz = model['buildingOrigin']
    ffl = model['levels'][1]
    obs = model['objects']
    cupnames = ['Bedroom 1 south cupboard', 'Bedroom 1 cupboard sliding front', 'Bedroom 1 cupboard recessed pull']
    removed = [o for o in obs if in_scope(o) and o['name'] not in cupnames]
    obs[:] = [o for o in obs if o not in removed]
    # Fit the retained shallow south storage to the actual aligned west wall.
    start, end = 4.775, 7.5284
    length = end-start
    body = next(o for o in obs if o['floor']==1 and o['name']==cupnames[0])
    body['p'][0]=ox+(start+end)/2; body['s'][0]=length
    for name in cupnames[1:]:
        items=sorted([o for o in obs if o['floor']==1 and o['name']==name], key=lambda o:o['p'][0])
        for i,o in enumerate(items):
            o['p'][0]=ox+start+(i+.5)*length/len(items)+(.18 if name==cupnames[2] else 0)
            if name==cupnames[1]:o['s'][0]=length/len(items)-.008

    def add(name, x, z, w, h, d, y, mat):
        obs.append(dict(name='Bedroom 1 kids ' + name,
                        p=[ox+x, ffl+y, oz+z], s=[w, h, d],
                        mat=mat, floor=1, kind='furniture', rot=0))

    # 900 x 1900 mattresses; 900 x 2000 platforms plus 50 mm head panels.
    # Low mattress tops at 400 mm; head panels at 650 mm above FFL.
    # South bed: approved west head, below the solid wall south of west window.
    az = 8.0192 + .750 + .450
    add('west-head bed base', 6.4784, az, 2., .25, .90, .125, 'oak')
    add('west-head mattress', 6.4784, az, 1.9, .15, .9, .325, 'bed')
    add('west-head low headboard', 7.5034, az, .05, .65, .90, .325, 'oak')
    add('west-head pillow', 7.1534, az, .38, .10, .60, .45, 'white')

    # East-wall bed: head south; north foot close to existing window (see notes).
    bz = 10.8054 - 1.
    add('south-head bed base', 3.975, bz, .90, .25, 2., .125, 'oak')
    add('south-head mattress', 3.975, bz, .90, .15, 1.9, .325, 'fabric')
    add('south-head low headboard', 3.975, bz-1.025, .90, .65, .05, .325, 'oak')
    add('south-head pillow', 3.975, bz-.675, .60, .10, .38, .45, 'white')

    # Shared desk on solid north wall, west of north window, east of P12.
    # 20 mm clearance from window's west granite rebate, 50 mm from P12.
    xa, xb = 5.414, 7.325
    zfront, zback = 10.3754, 10.8254
    add('shared north desk top', (xa+xb)/2, (zfront+zback)/2,
        xb-xa, .035, zback-zfront, .7325, 'oak')
    for x in [xa+.04, xb-.04]:
        for z in [zfront+.04, zback-.04]:
            add('shared desk leg', x, z, .035, .715, .035, .3575, 'trim')
    for i, x in enumerate([5.90, 6.85], 1):
        z = 10.05
        add(f'chair {i} seat', x, z, .40, .06, .40, .40, 'fabric')
        add(f'chair {i} back', x, z-.18, .40, .36, .035, .55, 'fabric')
        for dx in [-.15, .15]:
            for dz in [-.15, .15]:
                add(f'chair {i} leg', x+dx, z+dz, .03, .37, .03, .185, 'wood')
        add(f'notebook {i}', x, 10.60, .25, .012, .30, .756, 'white')

    model[KEY] = dict(
        status='implemented furniture layout; age-specific products and window protection pending',
        children=2, ages='not supplied; school-age furniture assumption, not infant sleep furniture',
        beds=dict(arrangement='L-shaped, separate low singles',
                  mattressSizeMM=[900,1900], platformSizeMM=[900,2000],
                  headPanelThicknessMM=50, mattressTopAboveFFLMM=400,
                  headboardHeightMM=650,
                  westHeadCentreLocal=[6.4784,az], southHeadCentreLocal=[3.975,bz]),
        clearancesMM=dict(southCupboardToWestBed=750,
                          cupboardFrontToEastBedHead=736.2,
                          betweenBedEndsAndSide=1053.4,
                          deskFrontToWestBed=706.2,
                          deskChairUseReservation=700,
                          eastBedFootToNorthWall=30,
                          westBedToWestWindowSouthGranite=153.4,
                          entryPassage=1185),
        desk=dict(sizeMM=[1911,450,750], localX=[xa,xb],
                  localZ=[zfront,zback], seats=2, chairsFace='north',
                  note='Desk height is an adjustable-product target; fit chair/footrest to each child.'),
        fan=dict(existingPointOnly=True, localPoint=[7.5484-1.524,7.562+1.524],
                 reference='Owner: 5 ft from finished west/south faces; assumed datum, site confirmation pending',
                 above='west-head bed', geometryAdded=False,
                 note='Fan size, drop, blade sweep and airflow unknown. Equal cooling of east bed is not established; assess airflow on site.'),
        cupboards=dict(sizeMM=[2753.4,457.2,2400], localX=[start,end], reason='Full available south run with 20 mm west-wall allowance; former 2900 mm run overlapped aligned exterior wall.'),
        actualWallInnerFacesLocal=dict(westX=7.5484,northZ=10.8354,eastX=3.525,southZ=7.562),
        retained='All openings, walls, granite, vestibule cupboards, entrance/bathroom doors, RCC, stairs/lift and other rooms/floors exactly retained. Main cupboard depth/height/front retained; west end fitted to actual wall.',
        childDetails=['Low platforms; no bunks, ladders or overhead bed storage.',
                      'Specify rounded furniture edges, anti-tip fixing to a suitable substrate, soft-close anti-jump cupboard tracks and recessed pulls.',
                      'East bed foot is close to north window. Window guards/stops and cordless coverings must be resolved before child use; flyscreens do not provide fall protection.',
                      'Window hardware, anti-tip fixings and edge radii are specifications, not modeled or certified details.',
                      'Keep central route clear; no under-bed drawers opening into the 750 mm wardrobe aisle.'],
        safetySources=['https://www.cpsc.gov/s3fs-public/windows.pdf',
                       'https://www.cpsc.gov/safety-education/safety-guides/kids-and-babies/Childproofing-Your-Home?language=en'],
        vastuReview='West-head approval retained for west bed; south-head second bed and north-facing study introduce no new traditional directional exception identified. Belief-based preferences, not scientific certification.',
        removedFurnitureGraphics=len(removed), addedFurnitureGraphics=27)
    model['bedroom1SouthStorageWestBed']['status']='Furniture superseded by bedroom1KidsTwinLayout; south cupboard depth/height retained; width fitted to actual wall.'
    model['bedroom1FullSouthCupboards18in']['status']='Wall extent and cupboard depth/height retained; width fitted to aligned west wall; former bed position and 457.2 mm gap superseded by kids layout.'
    model['notes'].insert(0, 'Bedroom 1 redesigned for two children: L-shaped low twin beds with 900 x 1900 mattresses, 750 mm cupboard aisle, 1053.4 mm central gap and north two-seat desk. Existing fan point retained as a metadata datum; east-bed airflow and north-window child protection require site/product coordination. All construction/openings and vestibule cupboards retained. South cupboard run shortened 146.6 mm to fit aligned wall with 20 mm allowance.')
