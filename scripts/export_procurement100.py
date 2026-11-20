from pathlib import Path
import json,copy,base64,struct,zipfile,re
_existing_option_path=Path(__file__).resolve().parent.parent/'output/lift-procurement-model/lift-balcony-procurement-model.json'
_preserve_NE_drain_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('waterproofCoverNEDrainRevision'))
_preserve_independent_roof_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('cementBoardIndependentRoofRevision'))
_preserve_uniform_plinth_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('uniformPlinthRevision'))
_preserve_full_depth_anchor_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('fullDepthLandingS4AnchorRevision'))
_preserve_solid_landing_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('solidGroundLandingRevision'))
_preserve_s4_plinth_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('s4PlinthDeckJoinRevision'))
_preserve_east_corner_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('eastCornerSupportRevision'))
_preserve_lower_s1_option=_existing_option_path.exists() and bool(json.loads(_existing_option_path.read_text()).get('lowerS1RCCSupportRevision'))
R=Path(__file__).resolve().parent.parent;O=R/'output/lift-procurement-model';m=json.loads((R/'output/villa-002-model.json').read_text());indices=[i for i,o in enumerate(m['objects']) if o.get('liftAssembly100') or o.get('liftContext100')];d=copy.deepcopy(m);d['objects']=[m['objects'][i] for i in indices];d['rooms']=[];d['procurementOnlyViewer100']=True
(O/'lift-balcony-procurement-model.json').write_text(json.dumps(d,separators=(',',':')))
raw=(R/'output/villa-002-on-villa-001.glb').read_bytes();jl=struct.unpack('<I',raw[12:16])[0];g=json.loads(raw[20:20+jl]);binary=raw[28+jl:];g['nodes']=[g['nodes'][i] for i in indices];g['scenes']=[{'nodes':list(range(len(indices)))}];g['scene']=0
for node,o in zip(g['nodes'],d['objects']):node['extras'].update(procurementCategory=o.get('procurementCategory100'),procurementSpec=o.get('procurementSpec100'),orderApproved=False)
j=json.dumps(g,separators=(',',':')).encode();j+=b' '*((-len(j))%4);glb=struct.pack('<III',0x46546c67,2,28+len(j)+len(binary))+struct.pack('<II',len(j),0x4e4f534a)+j+struct.pack('<II',len(binary),0x004e4942)+binary;(O/'lift-balcony-procurement.glb').write_bytes(glb)
t=(R/'viewer-template.html').read_text().replace('/*THREE_LIBRARY*/',(R/'vendor/three.min.js').read_text()).replace('/*MODEL_DATA*/',json.dumps(d,separators=(',',':'))).replace('/*GLB_DATA*/',base64.b64encode(glb).decode());(O/'lift-balcony-procurement-viewer.html').write_text(t)
# The current isolated model includes material specs even when imported outside the viewer.
(O/'README.md').write_text((R/'LIFT-STEEL-SECTIONS-REVISION-101.md').read_text())
for fn in ['lift-balcony-procurement-viewer.html']:
 s=(O/fn).read_text();Path('/private/tmp/'+fn+'.js').write_text('\n'.join(re.findall(r'<script[^>]*>(.*?)</script>',s,re.S)))
print('Exported',len(indices),'assembly/context objects and isolated GLB / viewer.')
# Preserve the owner's RCC-style left item ledger when refreshing steel exports.
if (R/'output/lift-rcc-aac-p12-option/rcc-aac-viewer.html').exists():
 import runpy
 if _preserve_lower_s1_option:
  runpy.run_path(str(R/'scripts/steel_lower_s1_to_rcc.py'),run_name='__main__')
 runpy.run_path(str(R/'scripts/correct_lift_beam_slab_dimensions.py'),run_name='__main__')
 if _preserve_east_corner_option:
  runpy.run_path(str(R/'scripts/steel_east_corner_support.py'),run_name='__main__')
 if _preserve_s4_plinth_option:
  runpy.run_path(str(R/'scripts/steel_s4_plinth_deck_join.py'),run_name='__main__')
 if _preserve_solid_landing_option:
  runpy.run_path(str(R/'scripts/steel_solid_ground_landing.py'),run_name='__main__')
 if _preserve_full_depth_anchor_option:
  runpy.run_path(str(R/'scripts/steel_full_depth_landing_s4_anchor.py'),run_name='__main__')
 if _preserve_uniform_plinth_option:
  runpy.run_path(str(R/'scripts/steel_uniform_plinth.py'),run_name='__main__')
 if _preserve_independent_roof_option:
  runpy.run_path(str(R/'scripts/steel_cementboard_puf_roof.py'),run_name='__main__')
 if _preserve_NE_drain_option:
  runpy.run_path(str(R/'scripts/steel_waterproof_NE_drain.py'),run_name='__main__')
 runpy.run_path(str(R/'scripts/style_steel_like_rcc.py'),run_name='__main__')
