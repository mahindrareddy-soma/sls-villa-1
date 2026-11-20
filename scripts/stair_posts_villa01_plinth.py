"""Move C1/CP to confirmed reference axes while preserving every tread and rise."""
from pathlib import Path
import json,math,copy
ROOT=Path(__file__).resolve().parents[1];KEY='stairPostsVilla01Plinth'
def apply(m):
 if m.get(KEY):return
 px,pz=m['buildingOrigin'];s=m['stairSteelRevision67'];old_c1=s['C1PostXZ'][0];old_cp=s['centralPostXZ'][0]
 new_c1=5.087;new_cp=7.650;dc1=new_c1-old_c1;dcp=new_cp-old_cp;slope=math.tan(math.radians(s['lowerCutAngleDegrees']))
 assert abs(old_c1-5.581608)<1e-7 and abs(old_cp-7.710)<1e-7
 frozen=copy.deepcopy(m['groundStair']);changes=[]
 def shift(o,dx):
  if 'vertices' in o:
   for v in o['vertices']:v[0]+=dx
  if 'p' in o:o['p'][0]+=dx
 for i,o in enumerate(m['objects']):
  n=o['name'];before=copy.deepcopy(o)
  if n.startswith('Q01 C1 steel post'):
   shift(o,dc1)
   for v in o['vertices'][4:]:v[1]+=slope*dc1
   o['highlightGroup']='C1 post, 183.87 mm longest edge'
  elif n.startswith('Q01 C1 base anchor'):shift(o,dc1)
  elif n.startswith(('Q01 CP central steel post','Q01 CP base anchor','Q01 LB P06-P07 landing iron beam','Q01 P06 iron-beam end anchor','Q01 P07 iron-beam end anchor','Q01 Upper landing raised-branch vertical link')):shift(o,dcp)
  elif n.startswith(('Q01 L1 lower 90-degree landing branch','Q01 L2 upper 90-degree landing branch')):
   for v in o['vertices'][4:]:
    assert abs(v[0]-px-old_cp)<1e-7
    v[0]+=dcp
  elif o.get('kind')=='stair-plinth':
   if n.startswith('B3 C1 longitudinal'):
    o['p'][0]=px+new_c1;o['s'][0]=.200;o['p'][2]=pz+(3.744+5.116)/2;o['s'][2]=5.116-3.744
   elif n.startswith('B5 P06-P07 west'):
    o['p'][0]=px+new_cp;o['s'][0]=.200
   elif n.startswith(('B1 Guest','B2 5 ft','B4 6.89')):
    z=3.644 if n.startswith('B1') else 5.216 if n.startswith('B2') else 6.510
    o['p'][0]=px+(3.475+7.650)/2;o['s'][0]=7.650-3.475;o['p'][2]=pz+z;o['s'][2]=.200
   o['plinthReference']='Villa 01 SD-4 R0; 200x300 source envelope; vertical datum retained provisional; 25 mm closure unresolved'
  if o!=before:
   changes.append({'index':i,'name':n})
   o['stairPostAlignment']='Villa 01 plinth axes; walking geometry unchanged'
 s.update(C1PostXZ=[new_c1,s['C1PostXZ'][1]],centralPostXZ=[new_cp,s['centralPostXZ'][1]],beamLineLocalX=new_cp)
 for group in s['anchorGroups']:
  if group['name'].startswith('C1 base'):group['centreGF'][0]+=dc1
  elif group['name'].startswith(('CP base','P06 iron','P07 iron')):group['centreGF'][0]+=dcp
 m['stairMeasuredPlinthRevision66']['supersededSupportAxesBy']='stairPostsVilla01Plinth; original measured-face record retained as history'
 c1=[v for o in m['objects'] if o['name'].startswith('Q01 C1 steel post') for v in o['vertices']]
 m[KEY]={'status':'Owner-authorized post relocation; member/anchor engineering pending',
  'source':'source-structure/plinth-beams/Villa no.01 LS North PB.pdf','C1':{'oldLocalXZ':[old_c1,4.245],'newLocalXZ':[new_c1,4.245],'shiftEastMm':round(-dc1*1000,3),'headLoweredMm':round(-slope*dc1*1000,3),'longestHeightMm':round((max(v[1] for v in c1)-min(v[1] for v in c1))*1000,3)},
  'CP':{'oldLocalXZ':[old_cp,4.846],'newLocalXZ':[new_cp,4.846],'shiftEastMm':round(-dcp*1000,3),'heightUnchanged':True},
  'supportCoordination':'Landing iron beam, raised vertical link and P06/P07 plate graphics translated 60 mm east with CP. Only horizontal branch support ends shortened 60 mm; stringers and all walking surfaces unchanged. C1 head follows existing lower stringer underside at new X; base elevation retained.',
  'preserved':{'risers':frozen['risers'],'riserMetres':frozen['riserMetres'],'totalRiseMetres':frozen['totalRiseMetres'],'lowerGoingMetres':frozen['lowerGoingMetres'],'upperGoingMetres':frozen['upperGoingMetres'],'landingSize':frozen['landingSize'],'allGroundStairMetadataUnchanged':True},
  'changes':changes,'limits':['Source corner/orientation registration remains provisional; 25 mm drawing closure issue retained.','200 mm source beam envelopes do not define footing, bearing capacity, reinforcement or anchor edge distances.','C1 existing 250 mm plate overhangs 200 mm beam by25 mm each side; connection layout needs design.','Translated P06/P07 plates need concrete-edge/anchor design; existing columns unchanged.'],
  'vastu':'Same stair zone, westward ascent and clockwise turn retained; no new directional exception identified.'}
 assert m['groundStair']==frozen
 m['notes'].insert(0,'Villa 01 stair-post correction: C1 494.608 mm east, CP 60 mm east; base anchors and support junction graphics coordinated. C1 shortened to unchanged stringer slope; CP height retained. Every riser, tread footprint/going, stair length and landing footprint unchanged. Source registration, beam/plate bearing and anchors require structural confirmation.')
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(ROOT))
 from scripts.finalize_lift_villa import export_current_villa
 m=json.loads((ROOT/'output/villa-002-model.json').read_text());apply(m);export_current_villa(m)
 (ROOT/'output/plinth-wall-alignment/stair-post-changes.json').write_text(json.dumps(m[KEY],indent=2));print(json.dumps(m[KEY]['C1']));print(json.dumps(m[KEY]['CP']))
