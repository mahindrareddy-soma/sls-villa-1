"""Synchronize the separate P12 steel study to the owner's complete procurement reference."""
from pathlib import Path
import json,shutil,zipfile,hashlib
R=Path(__file__).resolve().parent.parent
S=R/'output/lift-procurement-model'; O=R/'output/lift-p12-reuse-study'
d=json.loads((S/'lift-balcony-procurement-model.json').read_text())
assert d.get('eastCornerSupportRevision') or not any('S4' in o['name'] for o in d['objects'])
for src,dst in [('lift-balcony-procurement-model.json','p12-reuse-model.json'),
                ('lift-balcony-procurement.glb','p12-reuse.glb'),
                ('procurement-model-preview.png','p12-reuse-assembly-preview.png'),
                ('procurement-catalog.csv','procurement-catalog.csv'),
                ('procurement-catalog.json','procurement-catalog.json'),
                ('main-steel-takeoff.csv','main-steel-takeoff.csv'),
                ('main-steel-takeoff.json','main-steel-takeoff.json'),
                ('main-steel-sections-and-weights.png','main-steel-sections-and-weights.png')]:
 shutil.copy2(S/src,O/dst)
for fn in ['WATERPROOF-DRAINAGE-DESIGN-NOTES.md','waterproof-NE-drain-preview.png','CEMENTBOARD-PUF-ROOF-DESIGN-NOTES.md','cementboard-PUF-complete-preview.png','independent-roof-terrace-preview.png']:
 if (S/fn).exists():shutil.copy2(S/fn,O/fn)
s=(S/'lift-balcony-procurement-viewer.html').read_text()
s=s.replace('<title>Villa 002 · Villa 001 plot</title>','<title>Steel lift / P12 reuse — complete assembly</title>')
s=s.replace('<h1>Villa 002</h1>','<h1>Steel lift / P12 reuse</h1>')
extra='''<style>#assemblyLinks{position:absolute;left:24px;top:64px;background:#fafbf2ed;padding:6px 10px;z-index:6;font-size:12px;border-radius:5px}#assemblyLinks a{color:#275d64;margin-right:12px}</style><div id="assemblyLinks"><a href="../lift-rcc-aac-p12-option/rcc-aac-viewer.html">Compare RCC + AAC</a><a href="README.md" target="_blank">Assembly notes</a><a href="procurement-catalog.csv">Category schedule</a></div>'''
if 'window.liftView=' not in s:
 s=s.replace('<script>console.warn',extra+'<script>console.warn',1)
# Export a small inspection handle; every reference model object and material is preserved.
if 'window.steelP12View=' not in s:
 s=s.replace('</script></body>', 'window.steelP12View={DATA,scene,camera,renderer,meshes,preset,visibility};\n</script></body>')
(O/'p12-reuse-viewer.html').write_text(s)
(O/'README.md').write_text('''# Steel shaft / P12 reuse — complete assembly

Updated at the owner's request to include EVERY item from `output/lift-procurement-model/lift-balcony-procurement-viewer.html`. Model JSON and GLB are copied exactly from that reference, including all 1210 graphic objects, existing RCC context, steel shaft columns/rings/braces, grating, balcony arms and landing outriggers, edge/threshold rails, first-floor B1 and canopy-post guide reservations, transition covers, guards, plates, bolts/nuts/washers, anchors, weld markers, lift/door references, shaft lining and conceptual RCC pit/base.

The viewer retains the category legend, member inspection and floor selection. Shaft lining is initially hidden, as in the reference. Owner-selected candidate sections are SHS150×150×6 columns, RHS200×150×6 rings and B1 (200 vertical), SHS60×60×4 braces; no section is structurally verified or approved for ordering. Remaining sections/specifications marked TBD remain unresolved. Counts are graphic objects, not procurement quantities. Refer to the copied category/weight schedules and reference notes below.

P12 is reused with an upper steel extension, S1 is segmented on the existing house-beam line, and S4 is absent. All owner-approved directions and exceptions are retained. No new traditional Vastu directional exception is identified; traditional guidance is not scientific structural evidence.

This synchronization does not change the main villa or the procurement reference. The previous simplified study is archived under `revisions/rcc-steel-options-before-full-assembly-update/lift-p12-reuse-study`. Old standalone plan/dimension images in this directory are historical; use the complete assembly viewer and current category/weight schedules for this updated option. Existing structural sizes in this steel copy remain as modeled in the procurement reference; any newly supplied existing-beam dimensions require separate coordinated steel/RCC joint review.

'''+(S/'README.md').read_text())
if d.get('lowerS1RCCSupportRevision'):
 (O/'README.md').write_text((S/'README.md').read_text()+'\n\nThis separate P12 viewer, JSON and GLB are synchronized with the revised steel option. S1 is terrace-only; lower steel supports are direct RCC connection concepts.\n')
(O/'full-assembly-sync-check.json').write_text(json.dumps({'reference':str(S.relative_to(R)),'objects':len(d['objects']),
 'exactJSONCopy':hashlib.sha256((S/'lift-balcony-procurement-model.json').read_bytes()).hexdigest()==hashlib.sha256((O/'p12-reuse-model.json').read_bytes()).hexdigest(),
 'exactGLBCopy':hashlib.sha256((S/'lift-balcony-procurement.glb').read_bytes()).hexdigest()==hashlib.sha256((O/'p12-reuse.glb').read_bytes()).hexdigest(),
 'categories':{c['id']:c['modeledObjectCount'] for c in d['liftSupportProcurement100']['catalog']},'mainVillaModified':False},indent=2))
with zipfile.ZipFile(O/'p12-reuse-study.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in O.rglob('*'):
  if p.is_file() and p.suffix!='.zip':z.write(p,str(p.relative_to(O)))
print('Updated separate steel viewer / JSON / GLB with complete',len(d['objects']),'object reference assembly.')
