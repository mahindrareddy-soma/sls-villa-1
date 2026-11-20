from pathlib import Path
import base64,zipfile
root=Path(__file__).resolve().parent
s=(root/'viewer-template.html').read_text().replace('/*THREE_LIBRARY*/',(root/'vendor/three.min.js').read_text()).replace('/*MODEL_DATA*/',(root/'output/villa-002-model.json').read_text()).replace('/*GLB_DATA*/',base64.b64encode((root/'output/villa-002-on-villa-001.glb').read_bytes()).decode())
(root/'output/villa-002-viewer.html').write_text(s)
with zipfile.ZipFile(root/'output/villa-002-complete.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in ['output/villa-002-viewer.html','output/villa-002-on-villa-001.glb','output/villa-002-model.json','output/MODEL-NOTES.md','build_model.py','refresh_viewer.py','viewer-template.html','vendor/three.min.js','output/exterior-revision-26-plan.png','scripts/check_revision26.py','scripts/render_revision26_plan.py','output/north-parking-revision-32-plan.png','scripts/check_revision27.py','scripts/render_revision27_plan.py','output/terrace-revision-28-preview.png','scripts/check_revision28.py','scripts/render_revision28.py','BOUNDARIES-TERRACE-REVISION-28-PROPOSAL.md','AGENTS.md','scripts/check_revision30.py','output/terrace-revision-30-preview.png','output/terrace-revision-31-preview.png']:z.write(root/f,f)
