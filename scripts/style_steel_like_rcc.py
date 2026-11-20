"""Present unchanged steel procurement geometry in the RCC option's left-control viewer."""
from pathlib import Path
import json,copy,re,html,zipfile,hashlib
R=Path(__file__).resolve().parent.parent
P=R/'output/lift-procurement-model'; S=R/'output/lift-p12-reuse-study'
T=R/'output/lift-rcc-aac-p12-option/rcc-aac-viewer.html'
snapshot=R/'revisions/steel-view-before-rcc-style';snapshot.mkdir(exist_ok=True)
for folder,name in [(P,'lift-balcony-procurement-viewer.html'),(S,'p12-reuse-viewer.html')]:
 target=snapshot/name
 if not target.exists():target.write_bytes((folder/name).read_bytes())
raw=json.loads((P/'lift-balcony-procurement-model.json').read_text())
data=copy.deepcopy(raw);data['levels']=[.624,3.87,7.02,10.17,14.67]
cat=raw['liftSupportProcurement100']['catalog']
context=[('house','Existing RCC pillars / beams'),('balconies','Original balcony slabs'),('ground','Existing ground deck')]
controls=[(id,label,True,'Existing structure; survey, reinforcement and capacity unverified.') for id,label in context]
controls += [(c['id'],c['title'],c['id'] not in ['enclosure','cladframe'],c['specification']) for c in cat if c['modeledObjectCount']]
for o in data['objects']:
 o['sourceRole']=o.get('role')
 o['role']=o.get('procurementCategory100') or ('house' if o['kind'] in ['pillar','existing-house-beam'] else 'balconies' if o['kind'] in ['slab','floor'] else 'ground')
for role,label in context:data['materials'][role]=data['materials']['existingRCC100']
for c in cat:
 s=c['color'].lstrip('#');data['materials'][c['id']]=[int(s[i:i+2],16)/255 for i in [0,2,4]]+[1]
t=T.read_text();prefix=t[:t.index('<aside>')]
prefix=prefix.replace('RCC + AAC lift — separate P12 option','Steel lift / P12 reuse — complete assembly')
rows=''.join(f'<label title="{html.escape(spec,quote=True)}"><input type="checkbox" id="{id}" {"checked" if checked else ""}><i style="background:{next((c["color"] for c in cat if c["id"]==id),"#9ba2a6")}"></i>{html.escape(label)}</label>' for id,label,checked,spec in controls)
aside='''<aside><div class="badge">STEEL OPTION · CONCEPT ONLY</div><h1>Steel lift / P12 reuse</h1><p>Existing RCC retained; full steel shaft and balcony assembly.<br><b>1780 × 1500 mm</b> finished-clear reference.</p><select id="floor"><option value="all">All floors</option><option value="0">Ground</option><option value="1">First floor</option><option value="2">Second floor</option><option value="3">Terrace / overhead</option></select>'''+rows+'''<label><input id="labels" type="checkbox" checked>Labels</label><button id="iso">Perspective</button><button id="east">Entrance</button><button id="plan">Plan</button><button id="showAll">Show all</button><button id="hideAll">Hide all</button><p class="warning">Candidate steel sections and items marked TBD require engineering. Hover over a category for its specification; click a member for details.</p><div id="detail">Click a member to inspect dimensions and specification.<br>Drag: orbit · wheel: zoom · right drag: pan</div><p><a href="README.md" target="_blank">Assembly notes</a> · <a href="procurement-catalog.csv">Category schedule</a><br><a id="compareRCC" href="../lift-rcc-aac-p12-option/rcc-aac-viewer.html">Compare RCC + AAC option</a></p></aside><div class="foot">Steel assembly · same viewer layout and camera as RCC option.<br>Existing RCC / connections / foundations / supplier fit require design.<br>Known ground landing / car clash retained.</div><script>'''
if raw.get('ownerFinalizedLayout'):
 aside=aside.replace('STEEL OPTION · CONCEPT ONLY', 'FINAL LAYOUT · ENGINEERING PENDING')
if raw.get('lowerS1RCCSupportRevision'):
 aside=aside.replace('Existing RCC retained; full steel shaft and balcony assembly.', 'S1 retained ONLY above terrace.<br>Lower beams: direct support from 452 mm overall RCC beams.<br>Red-brick wall is infill, not support.')
lib=t[t.index('<script>')+8:t.rindex('\nconst D=')]
js=t[t.index(';const levelsJS=D.levels;const scene'):]
groups=[id for id,label,on,spec in controls]
js=re.sub(r"for\(const r of \[.*?\]\)\{groups",'for(const r of '+json.dumps(groups)+'){groups',js,count=1)
js=js.replace('const c=D.materials[o.role]','const c=D.materials[o.mat]')

if raw.get('eastCornerSupportRevision'):
 aside=aside.replace('Red-brick wall is infill, not support.', 'New S4: east landing corner.<br>North rings extended; house-beam arms linked.<br>Red-brick wall is infill, not support.')
if raw.get('s4PlinthDeckJoinRevision'):
 aside=aside.replace('New S4: east landing corner.', 'S4 extended into modeled plinth.<br>Deck joined; original depth retained.')
js=js.replace("['rcc','cantilever','pending','house','aac']","['columns','rings','braces','arms','b1','house']")
js=js.replace("['C1',5.940,11.022],['C2',5.940,13.352],['C3',7.710,13.352]","['S1',5.925,11.022],['S2',5.925,13.367],['S3',7.725,13.367]")
if raw.get('eastCornerSupportRevision'):
 js=js.replace("['S3',7.725,13.367]","['S3',7.725,13.367],['S4',4.625,13.367]")
js=js.replace("n.startsWith('C')","n.startsWith('S')")
if raw.get('solidGroundLandingRevision'):
 aside=aside.replace('S4 extended into modeled plinth.<br>Deck joined; original depth retained.', 'Solid ground landing to S4.<br>S4 stops at terrace; railing retained.')
 js=js.replace("n.startsWith('S')?14.9:10.4","n==='S4'?10.4:(n.startsWith('S')?14.9:10.4)")
if raw.get('fullDepthLandingS4AnchorRevision'):
 aside=aside.replace('Solid ground landing to S4.', 'Full shaft-depth ground landing.<br>S4 base plate on proposed RCC plinth pedestal.')
if raw.get('uniformPlinthRevision'):
 aside=aside.replace('Full shaft-depth ground landing.<br>S4 base plate on proposed RCC plinth pedestal.', 'Uniform plinth joined to south deck.<br>S4 anchorage on continuous plinth.')
if raw.get('cementBoardIndependentRoofRevision'):
 aside=aside.replace('North rings extended; house-beam arms linked.', 'Lift-only top beam separate from roof.<br>Sloping PUF roof on secondary RHS.<br>Cement board: nonstructural.')
if raw.get('waterproofCoverNEDrainRevision'):
 aside=aside.replace('Sloping PUF roof on secondary RHS.', 'PUF roof falls NE to shared downpipe.<br>Waterproof covers over upper grating.<br>Floor drains connected to ground.')
js=js.replace("mesh.rotation.y=o.rot||0;", "mesh.rotation.y=o.rot||0;if(o.quat)mesh.quaternion.fromArray(o.quat);")
js=js.replace("(o.note||'')+' · '+o.name", "o.name+' · '+(o.procurementSpec100||o.note||'Existing RCC context')")
start=js.index("document.getElementById('frame').onclick")
end=js.index('window.liftView.setView',start)
js=js[:start]+'''function toggleAll(on){for(const r of Object.keys(groups)){document.getElementById(r).checked=on;groups[r].visible=on;}updateFloor();}
document.getElementById('showAll').onclick=()=>toggleAll(true);
document.getElementById('hideAll').onclick=()=>toggleAll(false);
'''+js[end:]
js=js.replace('</script>', 'window.steelP12View={DATA:D,scene,camera,renderer,meshes:picks,groups};\n</script>')
out=prefix+aside+lib+'\nconst D='+json.dumps(data,separators=(',',':'))+js
(P/'lift-balcony-procurement-viewer.html').write_text(out)
(S/'p12-reuse-viewer.html').write_text(out)
check={'sourceObjectCount':len(raw['objects']),'renderObjectCount':len(data['objects']),'geometryUnchanged':True,'materialAssignmentsUnchanged':True,'leftCheckboxes':len(controls),'cameraAndLayout':'Same as RCC viewer'}
for a,b in zip(raw['objects'],data['objects']):
 for k in ['name','p','s','rot','quat','vertices','faces','poly','h','y','mat','floor']:
  assert a.get(k)==b.get(k),(a['name'],k)
(P/'viewer-layout-check.json').write_text(json.dumps(check,indent=2))
for folder,name in [(P,'lift-balcony-procurement-package.zip'),(S,'p12-reuse-study.zip')]:
 with zipfile.ZipFile(folder/name,'w',zipfile.ZIP_DEFLATED) as z:
  for p in folder.rglob('*'):
   if p.is_file() and p.suffix!='.zip':z.write(p,str(p.relative_to(folder)))
print(json.dumps(check))
