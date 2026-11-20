"""Separate architectural RCC/AAC alternative derived from the frozen P12 study."""
from pathlib import Path
import copy, json, hashlib, zipfile, math

R = Path(__file__).resolve().parent.parent
S = R / 'revisions/rcc-steel-options-before-full-assembly-update/lift-p12-reuse-study'
O = R / 'output/lift-rcc-aac-p12-option'
O.mkdir(exist_ok=True)
source_paths = [S/'p12-reuse-model.json', S/'p12-reuse-viewer.html']
source_hashes = {str(p.relative_to(R)): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
src = json.loads(source_paths[0].read_text())
bx, bz = src['buildingOrigin']
levels = [.624, 3.87, 7.02, 10.17, 14.67]
objects = []
for o in src['objects']:
    if o['role'] in ['house', 'balconies', 'ground', 'slabs']:
        q = copy.deepcopy(o)
        q['note'] = ('Owner-confirmed existing RCC. Geometry is a survey/drawing reference; section, reinforcement and capacity unverified.'
                     if o['role']=='house' else 'Retained original slab/deck outline from P12 study; source registration and capacity unverified.')
        if o['role']=='house' and 'beam' in o['name']:
            top=o['p'][1]+o['s'][1]/2
            q['s'][1]=.452; q['p'][1]=top-.226
            q['name']='Existing P11–P12 RCC beam | owner-confirmed 452 mm overall (including 150 mm slab) vertical depth'
            q['note']='Owner confirmed 452 mm overall (including 150 mm slab) VERTICAL depth. Existing top and beam plan line retained; 230 mm width remains provisional. Reinforcement, concrete and capacity unverified.'
        if o['role'] in ['balconies','slabs']:
            if 'poly' in q:
                top=q['y']+q['h'];q['h']=.150;q['y']=top-.150
            elif 's' in q:
                top=q['p'][1]+q['s'][1]/2;q['s'][1]=.150;q['p'][1]=top-.075
        objects.append(q)
    elif o['role']=='concrete' and ('pit ' in o['name'] or 'pit wall' in o['name']):
        q = copy.deepcopy(o); q['role']=q['mat']='pit'
        q['note']='Inherited provisional pit shell; not a footing design. Pit/soil/P12 footing interference and waterproofing unresolved.'
        objects.append(q)
    elif o['name'].startswith(('R90 source north guard','R90 source east guard','R90 ground north guard')):
        q=copy.deepcopy(o);q['role']=q['mat']='guards'
        q['note']='Retained original balcony/deck guard graphic; loads, anchorage and code dimensions unverified.'
        objects.append(q)

def box(n, bounds, role, f, note='Visual coordination envelope only. Structural design required.'):
    x0,y0,z0,x1,y1,z1=bounds
    assert x1>x0 and y1>y0 and z1>z0, (n,bounds)
    q=dict(name=n,p=[bx+(x0+x1)/2,(y0+y1)/2,bz+(z0+z1)/2],s=[x1-x0,y1-y0,z1-z0],rot=0,
           role=role,mat=role,floor=f,kind='separate-rcc-aac-option',note=note)
    objects.append(q); return q

joint_note='Proposed new-to-existing RCC interface: survey/rebar scan, design moment/shear transfer and developed reinforcement or designed strengthening. No drill/bar/anchorage specification supplied.'
# Same outside envelope as the steel study; 230 mm RCC visual envelopes replace 200 mm steel.
# Inner faces stay outside the finished-clear box, with only 5 mm nominal reserve at plastered columns.
for n,x,z in [('C1',5.940,11.022),('C2',5.940,13.352),('C3',7.710,13.352)]:
    for f in range(4):
        lo=levels[f] if f else -.726
        hi=levels[f+1]-.452 if n=='C1' and f<3 else levels[f+1]
        box(n+' new RCC column'+(' / joints at existing beam' if n=='C1' else ''),
            (x-.115,lo,z-.115,x+.115,hi,z+.115),'rcc',f,
            '230 × 230 mm assumed visual section; NOT a designed size. C1 follows the previous S1 house-beam line with a 15 mm east axis adjustment to preserve outer bounds. Existing beams are retained, not cut; joints and axial/lateral transfer unresolved.' if n=='C1' else '230 × 230 mm assumed visual section; NOT a designed size. New foundation and column/beam reinforcement require design.')
        if n=='C1' and f<3:
            box('C1 RCC continuity interface at existing P11–P12 beam',
                (x-.115,levels[f+1]-.452,z-.115,x+.115,levels[f+1],z+.115),'joints',f,joint_note)
box('New RCC extension above existing P12', (7.375,10.17,10.907,7.825,14.67,11.137),'rcc',3,
    'Retains existing P12 footprint (450 × 230 mm reference) above terrace. New-to-existing reinforcement continuity, P12/foundation capacity and eccentric lift-beam loads require design.')
box('P12 terrace extension joint', (7.375,10.16,10.907,7.825,10.18,11.137),'joints',3,joint_note)
for f,y in enumerate(levels):
    fl=min(f,3)
    for n,x in [('East',5.940),('West to P12',7.710)]:
        box(n+' RCC shaft ring beam', (x-.115,y-.3,11.137,x+.115,y,13.237),'rcc',fl,
            '230 W × 300 H mm visual section only. West beam is straight and bears within P12 footprint, offset 110 mm from P12 centre; eccentricity/torsion and RCC connections need design.')
        if f<4:
            box(n+' new-to-existing house-beam joint', (x-.115,y-.3,11.132,x+.115,y,11.142),'joints',fl,joint_note)
    box('North RCC shaft ring beam', (5.825,y-.3,13.237,7.825,y,13.467),'rcc',fl,
        '230 W × 300 H mm visual envelope only; new RCC frame action, AAC support and lift loads uncalculated.')
    if f==4:
        box('Top-only C1–P12 RCC south tie', (5.825,y-.3,10.907,7.825,y,11.137),'rcc',3,
            'New overhead RCC tie. Existing P11–P12 RCC beams serve house-facing connections at lower floors; no duplicate south beam added there.')
box('RCC overhead roof slab', (5.825,14.67,10.907,7.825,14.82,13.467),'rcc',3,
    '150 mm roof visual envelope only; lifting hook/machine reactions, ventilation, waterproofing and roof reinforcement require lift supplier/engineer coordination.')

# AAC infill is non-loadbearing. Plaster 15 mm inner face is explicitly reserved.
# Wall panels avoid columns/rings and leave centred 800 x 2100 mm landing openings.
door0,door1=11.927,12.727
for f in range(4):
    lo,hi=levels[f],levels[f+1]-.3
    note='200 mm AAC non-loadbearing infill + 15 mm inner plaster visual assumptions. No lift-rail/machine reactions assigned to AAC. Engineer/supplier to detail restraints, ties, tall-panel stability and fire enclosure.'
    for side,b in [('North',(6.055,lo,13.267,7.595,hi,13.467)),('West',(7.625,lo,11.137,7.825,hi,13.237))]:
        box(side+' AAC infill',b,'aac',f,note)
    box('North inner plaster', (6.055,lo,13.252,7.595,hi,13.267),'finish',f,note)
    box('West inner plaster', (7.610,lo,11.137,7.625,hi,13.237),'finish',f,note)
    for a,b in [(11.137,door0),(door1,13.237)]:
        box('East AAC door-side infill',(5.825,lo,a,6.025,hi,b),'aac',f,note)
        box('East inner plaster',(6.025,lo,a,6.040,hi,b),'finish',f,note)
    box('East RCC door lintel',(5.825,lo+2.1,door0,6.025,lo+2.25,door1),'rcc',f,
        '200 W × 150 H mm lintel visual envelope only, not structural specification. Frame anchors, door clear opening and bearing details TBD.')
    box('East AAC above door',(5.825,lo+2.25,door0,6.025,hi,door1),'aac',f,note)
    box('East inner plaster above door',(6.025,lo+2.25,door0,6.040,hi,door1),'finish',f,note)
    box('800 × 2100 east-facing landing door reference',(5.808,lo,door0,5.823,lo+2.1,door1),'doors',f,
        'Reference opening centred on reserved shaft width at Z12.327. Actual clear leaf/frame/sill and supplier product not verified.')
    box('1780 W × 1500 D finished-clear reservation',(6.075,lo,11.437,7.575,min(hi,lo+2.75),13.217),'clear',f,
        'Reference width north–south, depth east–west; not a cabin. Supplier rails, equipment, door tracks and installation tolerances must be validated.')
    # Added slabs/infill envelopes retained from study; replace grating concept in this alternative only.
    for old in src['objects']:
        if old.get('floor')!=f or old['role'] not in ['adjustment','connections'] or 'J6' in old['name']:continue
        q=copy.deepcopy(old)
        q['role']=q['mat']='additions'
        q['name']='New RCC '+old['name'].removeprefix('R90 ').removeprefix('R88 ')
        q['note']='Proposed cast RCC addition; original slab remains. 150 mm slab matches the confirmed existing slab thickness; new slab reinforcement/build-up is unverified; reinforcement, root continuity, drainage, guarding and loads need design.'
        q['kind']='separate-rcc-aac-option'
        if 'poly' in q:q['h']=.15; q['y']=lo-.15
        elif 'threshold' in old['name'].lower():
            # Bridge extends to wall face; no landing slab crosses the clear shaft.
            q['p']=[bx+5.8125,lo-.1,bz+12.327];q['s']=[.025,.2,.8]
        else:q['p'][1]=lo-.075;q['s'][1]=.15
        objects.append(q)
    # Upper slabs supported by proposed RCC cantilever beams from lift-side RCC frame.
    # Cross beams sit below slab, hence do not block east-facing openings.
    if f:
        for i,z in enumerate([12.337,12.902,13.352]):
            box(f'Landing RCC cantilever K{i+1}',(4.625,lo-.60,z-.115,5.825,lo-.15,z+.115),'cantilever',f,
                '230 W × 450 H mm visual assumption. Approximately 1200 mm projection from lift RCC frame to landing east edge. Combined lift/walkway loads, root moment/torsion, deflection and frame/foundation capacities require design.')
        for x in [4.625,5.710]:
            box('Landing RCC edge beam',(x-.115,lo-.60,12.222,x+.115,lo-.15,13.467),'cantilever',f)
        xs=[.8,2.2,3.585,4.625,5.45] if f==1 else [4.625,5.45]
        for i,x in enumerate(xs):
            role='pending' if x<3.36 else 'cantilever'
            box(f'Balcony RCC cantilever A{i+1}',(x-.115,lo-.60,11.137,x+.115,lo-.15,12.337),role,f,
                '230 mm width × 450 mm downstand WEB visual envelope plus retained/new 150 mm slab zone (600 mm overall). Assembly TOP aligns with existing P11–P12 beam TOP at floor level; existing beam depth is 452 mm overall (including 150 mm slab). Retained cast slab is not replaced by a solid new beam. '+
                ('Eastern house root is NOT confirmed: beam/support to be established from owner structural drawings; not a connection to the known P11–P12 beam.' if role=='pending' else 'Root at owner-confirmed P11–P12 beam face; moment/shear transfer into existing RCC unresolved.'))
            box('Balcony cantilever root joint',(x-.115,lo-.452,11.132,x+.115,lo,11.142),'joints',f,joint_note)
        if f==1:
            box('First-floor RCC widening edge beam',(.52,lo-.60,12.222,4.625,lo-.15,12.337),'cantilever',f,
                'RCC alternative uses cantilever proposal, replacing grating/B1 steel scheme ONLY in this separate option. No canopy-post capacity is assumed. East roots require survey/drawings; strengthening or a different support scheme may be necessary.')
    else:
        box('Ground landing RCC bearing/plinth reference',(4.625,.224,12.337,5.825,.424,13.467),'pit',0,
            'Visual ground bearing concept only, no footing designed. Coordinate existing deck/car conflict, pit and P12 footings.')
    for a,b in [(4.645,13.447),(5.805,13.447)]:
        box('Landing open guard post',(a-.02,lo,b-.02,a+.02,lo+1.1,b+.02),'guards',f)
    box('Landing north guard top rail',(4.625,lo+1.06,13.427,5.825,lo+1.1,13.467),'guards',f)
    for i in range(12):
        x=4.65+i*.104
        box('Landing north guard vertical',(x-.008,lo,13.439,x+.008,lo+1.06,13.455),'guards',f)
    box('Landing east return guard top rail',(4.625,lo+1.06,12.337,4.665,lo+1.1,13.447),'guards',f)
    for i in range(11):
        z=12.37+i*.102
        box('Landing east return guard vertical',(4.637,lo,z-.008,4.653,lo+1.06,z+.008),'guards',f)

materials={
 'house':[.62,.64,.66,1], 'balconies':[.77,.79,.81,1], 'ground':[.77,.79,.81,1], 'slabs':[.77,.79,.81,.25],
 'rcc':[.08,.32,.94,1], 'aac':[.96,.85,.57,1], 'finish':[.98,.96,.90,1], 'pit':[.46,.49,.50,1],
 'cantilever':[.00,.70,.40,1], 'pending':[.96,.45,.04,1], 'joints':[.91,.04,.43,1],
 'additions':[.36,.86,.67,1], 'doors':[.18,.36,.59,.70], 'clear':[.23,.73,.92,.10], 'guards':[.33,.38,.42,1]}
notes=[
 'Owner confirmed existing P11–P12 beam vertical depth452 mm overall (including 150 mm slab). Existing beam top levels and plan line are retained, with provisional230 mm width. C1 segments now stop below the deeper beams; full-depth continuity interfaces are shown without cutting existing RCC.',
 'New RCC cantilever/slab assembly tops align with existing P11–P12 beam tops at first/second/terrace levels. New visual cantilever web remains450 mm below a150 mm slab zone (600 mm overall); 452 mm overall (including 150 mm slab) is NOT assigned to new beams. Retained original slab is the upper zone over its footprint; composite continuity is not structurally verified.',
 'Separate alternative: source P12 steel study and main villa are not changed.',
 'Reuse existing P12/P11 and the owner-confirmed P11–P12 beams at ground/first/second/terrace. No S4 column. New C1/C2/C3 RCC frame and RCC P12 upper extension replace steel supports.',
 'North/east/west AAC infill is non-loadbearing, split at landing doors and RCC rings. House-facing south enclosure is not asserted as as-built: fire separation/closure/ventilation and supplier requirements remain to be coordinated.',
 'RCC frame/slab/cantilever sizes and 200 mm AAC + 15 mm internal plaster are modeling assumptions, not engineering selections. Column finished faces retain only 5 mm nominal geometric reserve to the clear rectangle, insufficient to claim real construction tolerance.',
 'New balconies and landings are cast RCC in this alternative. Existing balcony footprints remain grey. All new RCC is green, with teal downstand cantilevers; pink marks new-to-existing joints. Amber eastern first-floor roots have no confirmed existing support.',
 'Casting against existing RCC does not by itself create continuity. Engineer must assess developed reinforcement, moment/shear transfer, construction joint, existing reinforcement/beam torsion and foundation loads; strengthening or revised geometry may be necessary.',
 'Prior parking/car positions remain unchanged. Known car-1/enlarged ground-landing clash is inherited; no parking relocation applied. Full-villa/canopy coordination is outside this isolated view.',
 'Retains approved enlarged northern shaft and east-facing entry. No new traditional directional Vastu exception identified. Traditional guidance is not scientifically established structural evidence; no universal certification claimed.'
]
D=dict(title='Separate RCC + AAC lift / P12 reuse option',units='metres',buildingOrigin=[bx,bz],materials=materials,objects=objects,
       levels=levels,doors={'width':.8,'height':2.1,'centreZ':12.327},notes=notes,
       source=str((S/'p12-reuse-model.json').relative_to(R)),sourceSHA256=source_hashes,
       shaft={'requiredFinishedClearMM':[1780,1500],'clearLocalBounds':[6.075,11.437,7.575,13.217],
              'supportEnvelopeIncludingP12MM':[2560,2000],'outerLocalBounds':[5.825,10.907,7.825,13.467],
              'pitDepthMM':1350,'overheadUnderRingMM':4200,'topRoofMM':14820,
              'columns':'3 proposed RCC columns + existing P12 extended in RCC; no S4',
              'sizesStatus':'Illustrative, uncalculated; not construction specifications'},
       mainModelModified=False,steelStudyModified=False)
D['existingBeamDepthUpdate']={'ownerConfirmedVerticalDepthMM':452,'includesSlabMM':150,'downstandBelowSlabMM':302,'provisionalWidthMM':230,
 'topLevelsM':[.600,3.870,7.020,10.170],'planCentreLocalZ':11.022,
 'cantileverAlignment':'Upper floor cantilever + slab assembly tops coincide with retained existing beam tops. 450 mm downstand web plus150 mm slab zone; new depth not owner specified.',
 'C1SegmentsShortenedForDeeperExistingBeams':True,'steelProcurementReferenceModified':False}

# Model-only clear-space audit for all opaque shaft walls/columns/beams, including plaster allowance at RCC faces.
clear=(6.075,-.726,11.437,7.575,14.37,13.217)
clashes=[]
for o in objects:
    if o['role'] not in ['rcc','aac','finish','house','pit','cantilever','pending','additions']: continue
    if 's' not in o: continue
    x,y,z=o['p'];w,h,d=o['s'];b=(x-bx-w/2,y-h/2,z-bz-d/2,x-bx+w/2,y+h/2,z-bz+d/2)
    if all(min(b[i+3],clear[i+3])-max(b[i],clear[i])>1e-7 for i in range(3)):clashes.append(o['name'])
assert not clashes,clashes
D['checks']={'positiveVolumeIntersectionsWithClearReservation':clashes,'sourceUnchanged':True,
             'smallestColumnPlasterReserveMM':5,'manufacturerValidated':False,'structurallyDesigned':False}
(O/'rcc-aac-model.json').write_text(json.dumps(D,separators=(',',':')))
(O/'README.md').write_text('# Separate RCC + AAC lift option with P12 reuse\n\n'+'\n\n'.join(notes)+
 '\n\n## Coordinates and reference sizes\n\n'+
 'Model +Z north, −X east. Shaft finished-clear rectangle X6.075–7.575, Z11.437–13.217 m; W1780 north–south × D1500 east–west. Doors800 ×2100 mm centred Z12.327. C1(5.940,11.022), C2(5.940,13.352), C3(7.710,13.352) m. Changes to axes are15 mm to accommodate230 mm visual RCC sections within unchanged outer support bounds. P12 remains centre(7.600,11.022),450 ×230 mm reference. Clear space passes model-only volume check; only5 mm reserve after assumed15 mm plaster at columns, so actual tolerance/supplier fit may demand redesign.\n\n'+
 'Levels: ground+0.624, first+3.870, second+7.020, terrace+10.170 m; ring underside+14.370, roof top+14.820 m. Pit floor−0.726 m; pit depth1350, overhead4200 mm inherited. Existing GF house beam top+0.600 versus deck+0.624 must be coordinated. Existing drawing-based travel9546 mm versus offer10500 remains unresolved.\n\n'+
 'Visual assumptions: new columns230×230; shaft beams230×300; balcony cantilever beams230×450; new slabs150; roof150; AAC200 with inner plaster15; lintel200×150 mm. No reinforcement, concrete grade, bar development, embedment, foundation dimensions, fire rating, or permissible loads are specified. AAC panels are NOT structural shear walls. No existing RCC cutting or rebar drilling pattern is shown. Rails/machine reactions require designed RCC anchorage/supports, not assumed AAC anchorage.\n\n'+
 'Existing P11–P12 RCC beams now have owner-confirmed452 mm overall (including 150 mm slab) VERTICAL depth, tops retained at+0.600/+3.870/+7.020/+10.170 m. Beam width230 mm is still provisional. C1 column segments terminate beneath the452 mm overall (including 150 mm slab) beam zones; pink full-depth joint markers denote unresolved continuity, not concrete replacement.\n\n'+
 'Balcony downstand webs remain450 mm below the150 mm slab zone; total conceptual beam/slab assembly600 mm. Assembly tops align with existing beam tops at upper floors. Upper150 mm over original balcony is retained existing slab, not new concrete passing through it. Developed reinforcement/composite transfer must be engineered. Landing cross-cantilevers project1200 mm from east RCC line. New slabs meet retained original outlines; continuity and differential movement need engineering. No former steel/grating member is imported. Existing slab-edge capacity and eastern first-floor beam continuation are not assumed. New guard graphic is indicative and not a code compliance check.\n\n'+
 'Engineering reference: [Hilti India post-installed rebar](https://www.hilti.in/content/hilti/A2/IN/en/engineering/design-center/post-installed-rebar1.html) and [designing post-installed rebar](https://www.hilti.com/engineering/articles/designing-post-installed-rebar) discuss designed connections between existing and new concrete; neither validates the depicted arrangement. Applicable local engineering design and lift supplier GA/reactions are required.\n')

# Reuse offline Three.js payload, supply a dedicated viewer without historical steel labels.
html=source_paths[1].read_text()
lib=html[html.index('<script>')+8:html.rindex('\nconst D=')]
controls=[('house','Existing RCC pillars / beams',True),('balconies','Original balcony slabs',True),('ground','Existing ground deck',True),
          ('rcc','New RCC columns / shaft beams',True),('aac','AAC north / east / west',True),('finish','Inner plaster',False),
          ('additions','New RCC balcony / landing slabs',True),('cantilever','New RCC cantilever / edge beams',True),
          ('pending','Unconfirmed eastern root beams',True),('joints','RCC connection interfaces',True),('pit','Conceptual RCC pit / ground base',True),
          ('doors','East-facing door references',True),('guards','Landing guards',True),('clear','Finished-clear reservation',False),('slabs','Adjacent house slab reference',False)]
sw=lambda v:'#'+''.join(f'{round(c*255):02x}' for c in v[:3])
checks=''.join(f'<label><input type="checkbox" id="{r}" {"checked" if on else ""}><i style="background:{sw(materials[r])}"></i>{label}</label>' for r,label,on in controls)
head='''<!doctype html><html><head><meta charset="utf-8"><title>RCC + AAC lift — separate P12 option</title><style>
*{box-sizing:border-box}body{margin:0;background:#eef2f5;color:#243442;font:14px system-ui}canvas{display:block}aside{position:absolute;z-index:3;top:16px;left:16px;width:320px;max-height:calc(100vh - 32px);overflow:auto;background:#fffffff2;border:1px solid #dce3e8;border-radius:14px;padding:20px;box-shadow:0 8px 30px #20304012}h1{font-size:23px;margin:0 0 10px}p{line-height:1.5;color:#536575}label{display:flex;align-items:center;font-size:13px;margin:10px 0}input{margin-right:8px}i{width:11px;height:11px;border-radius:2px;margin-right:8px}button,select{background:#f3f6f8;border:1px solid #ccd7df;padding:8px 10px;border-radius:7px;margin:3px;cursor:pointer}#detail{border-top:1px solid #dfe5ea;padding-top:12px;font-size:12px;line-height:1.6}.tag{position:absolute;pointer-events:none;background:#ffffffe8;border:1px solid #d8e0e7;padding:3px 6px;border-radius:4px;font-size:11px}.foot{position:absolute;bottom:14px;right:18px;max-width:500px;font-size:12px;color:#5e7080;background:#ffffffe6;padding:10px;border-radius:8px}a{color:#21597b}.warning{color:#a24b2e;font-size:12px}.badge{font-size:11px;letter-spacing:1px;color:#416783}
</style></head><body><aside><div class="badge">SEPARATE OPTION · CONCEPT ONLY</div><h1>RCC + AAC lift</h1><p>Reuse P12 and existing RCC house beams.<br><b>Existing beams: 452 mm overall (including 150 mm slab) deep</b><br>Cantilever/slab tops aligned at floors.<br><b>1780 × 1500 mm</b> finished-clear reference.<br>AAC north / east / west; east entry retained.</p><select id="floor"><option value="all">All floors</option><option value="0">Ground</option><option value="1">First floor</option><option value="2">Second floor</option><option value="3">Terrace / overhead</option></select>
'''+checks+'''<label><input id="labels" type="checkbox" checked>Labels</label><button id="iso">Perspective</button><button id="east">Entrance</button><button id="plan">Plan</button><button id="frame">Frame only</button><button id="walls">With AAC</button><p class="warning">Assumed RCC/AAC sizes are uncalculated. Pink: designed joints needed. Amber: eastern house roots unconfirmed. Model clearance reserve at plastered columns is only 5 mm.</p><div id="detail">Click a member to inspect dimensions and design limits.<br>Drag: orbit · wheel: zoom · right drag: pan</div><p><a href="plans.html" target="_blank">Four floor plans + joint concept</a><br><a href="README.md" target="_blank">Design notes</a> · <a href="rcc-aac-model.json">Model data</a></p></aside><div class="foot">RCC/AAC alternative only. Original steel study and villa unchanged.<br>Connections, existing RCC capacity, foundations and supplier fit require design.<br>Known ground landing / car clash retained.</div><script>'''
js=html[html.index(';const scene'):]
oldroles="['lift','house','balconies','connections','ground','adjustment','slabs','enclosure','concrete','plates','bolts','welds','bracing']"
js=js.replace(oldroles,str(list(materials)).replace(' ',''))
js=js.replace("if(['lift','house'].includes(o.role))", "if(['rcc','cantilever','pending','house','aac'].includes(o.role))")
js=js.replace("o.role==='lift'?0x174a6c:0x713915", "0x304554")
js=js.replace("groups[r].visible=e.target.checked", "(groups[r].visible=e.target.checked,updateFloor())")
js=js.replace("groups[o.role].add(mesh);picks.push(mesh);", "groups[o.role].add(mesh);picks.push(mesh);")
js=js.replace("['S1',5.925,11.022],['S2',5.925,13.367],['S3',7.725,13.367]", "['C1',5.940,11.022],['C2',5.940,13.352],['C3',7.710,13.352]")
js=js.replace("n.startsWith('S')", "n.startsWith('C')")
js=js.replace("picks.filter(p=>p.parent.visible)","picks.filter(p=>p.parent.visible&&p.visible)")
js=js.replace("target.set(-1.15,7,.0);setCam();", "target.set(-1.15,7,.0);if(document.getElementById('floor').value!=='all'){target.y=levelsJS[+document.getElementById('floor').value]+1.4;radius=16;}setCam();")
js=js.replace("view(0,.001,20);target.y=6;setCam();", "view(0,.001,20);setCam();")
extra='''
const levelsJS=D.levels;
function updateFloor(){const f=document.getElementById('floor').value;for(const mesh of picks)mesh.visible=f==='all'||mesh.userData.floor===+f;}
document.getElementById('floor').onchange=()=>{updateFloor();view(theta,phi);};
document.getElementById('frame').onclick=()=>{for(const r of ['aac','finish','doors','clear']){document.getElementById(r).checked=false;groups[r].visible=false;}};
document.getElementById('walls').onclick=()=>{for(const r of ['aac','doors']){document.getElementById(r).checked=true;groups[r].visible=true;}};
window.liftView.setView=(t,p,r)=>view(t,p,r);
'''
# levelsJS is needed by the initial view call.
js=js.replace(';const scene',';const levelsJS=D.levels;const scene',1)
extra=extra.replace('const levelsJS=D.levels;','')
js=js.replace('</script>',extra+'</script>')
(O/'rcc-aac-viewer.html').write_text(head+lib+'\nconst D='+json.dumps(D,separators=(',',':'))+js)
for p in source_paths:assert hashlib.sha256(p.read_bytes()).hexdigest()==source_hashes[str(p.relative_to(R))]
print(json.dumps({'objects':len(objects),'output':str(O),'clearClashes':clashes,'sourceUnchanged':True}))
