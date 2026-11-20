"""P06 connection-envelope correction; anchor capacity is not designed here."""
from pathlib import Path
import json,math,copy
ROOT=Path(__file__).resolve().parents[1];KEY='stairP06AnchorFaceCorrection'
def apply(m):
 if m.get(KEY):return
 px,pz=m['buildingOrigin'];steel=m['stairSteelRevision67'];cy=steel['beamCentreGF'];frozen=copy.deepcopy(m['groundStair'])
 # Reuse the existing hollow-member and perforated-plate mesh generators.
 source=(ROOT/'scripts/revision67_steel_stair.py').read_text()
 env={'PX':px,'PZ':pz,'math':math,'objects':[]}
 helper=source[source.index('faces67='):source.index('# Landing support beam')].replace('else [1,0,0];w=', 'else unit67(cross67([0,1,0],u));w=')
 exec(helper,env)
 exec(source[source.index('anchor_count67=0'):source.index("plate67('C1 base anchor'")],env)
 env['plate67']('P06 iron-beam end anchor',[7.710,cy,3.816],'z',.230,.240,.145,.160,1)
 plate=env['objects'][:];env['objects'].clear()
 # Local return at P06 only. End section fits column and plate; centre beam and CP stay put.
 end_x=7.6575
 for _ in range(20):end_x=7.595+.0625*math.sqrt(1+((end_x-7.650)/.190)**2)
 a=[end_x,cy,3.822];b=[7.650,cy,4.012];c=[7.650,cy,5.870]
 ua=env['unit67'](env['sub67'](b,a));ub=env['unit67'](env['sub67'](c,b));n=env['unit67'](env['add67'](ua,ub))
 env['hollow67']('LB P06-P07 landing iron beam P06 return',a,b,nA=[0,0,1],nB=n)
 env['hollow67']('LB P06-P07 landing iron beam',b,c,nA=n,nB=[0,0,1])
 beam=env['objects'][:]
 for o in plate+beam:o['P06AnchorCorrection']='Retained P06 face; asymmetric beam/plate connection envelope, engineer to design'
 result=[];plate_done=beam_done=False
 for o in m['objects']:
  if o['name'].startswith('Q01 P06 iron-beam end anchor'):
   if not plate_done:result.extend(plate);plate_done=True
  elif o['name'].startswith('Q01 LB P06-P07 landing iron beam'):
   if not beam_done:result.extend(beam);beam_done=True
  else:result.append(o)
 assert plate_done and beam_done
 m['objects'][:]=result
 for g in steel['anchorGroups']:
  if g['name'].startswith('P06 iron'):
   g.update(centreGF=[7.710,cy,3.816],size=[.230,.240,.012],pitchUV=[.145,.160],interface='P06 return beam end; eccentricityapproximately52.45 mm relative to plate centre; coordination envelope only')
 steel['landingBeamEndConnection']=dict(P06PlateCentreLocalX=7.710,P06BeamEndLocalX=end_x,P06ReturnEndLocalXZ=[7.650,4.012],beamEndsLocalZ=[3.822,5.870],scope='Member ends clear plates; walking footprint/CP/main beam axis unchanged')
 m[KEY]={'status':'Model connection geometry corrected; structural connection design pending','P06ColumnLocalXBounds':[7.595,7.825],
  'P06PlateLocalXBounds':[7.595,7.825],'P06PlateSizeMm':[230,240,12],'P06AnchorRowLocalX':[7.6375,7.7825],
  'P06AnchorCentreSideMarginMm':42.5,'P06BeamEndLocalXBounds':[7.595,round(2*end_x-7.595,9)],'P06BeamEndLocalZ':3.822,
  'localReturn':'7.55 mm west offset over190 mm plan length, ending at pillar-side plate; 125x125x6 visual SHS envelope retained; joint sizing unverified',
  'P07':'Existing plate/anchors already inside retained450 mm pillar face; beam end trimmed12 mm to exposed plate faceZ5.870',
  'preserved':'All rises, goings, tread/landing frames and supports, sloping stringers, C1/CP positions, cast columns and lift unchanged.',
  'limits':'42.5 mm side margin is geometry only, not an accepted anchor edge distance. Anchor type, embedment, group forces, rebar clash, eccentric plate bending, local return/weld capacity and actual concrete survey require engineer design. Plate size/thickness and SHS are visual envelopes, not fabrication release.',
  'vastu':'Same footprint, stair zone, ascent and turn; existing approvals retained, no new directional exception.'}
 assert frozen==m['groundStair']
 m['notes'].insert(0,'P06 anchor-face correction: recentered230 mm plate on retainedP06; all four anchor centres inside concrete. Added local7.55 mm beam-end return so complete beam end fits plate/column face; P07 end meets its plate face. Rises, stair walking length, landing, stringers and post positions unchanged. Connection envelopes require structural design.')
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(ROOT))
 from scripts.finalize_lift_villa import export_current_villa
 m=json.loads((ROOT/'output/villa-002-model.json').read_text());apply(m);export_current_villa(m)
 (ROOT/'output/plinth-wall-alignment/P06-anchor-face-correction.json').write_text(json.dumps(m[KEY],indent=2));print('P06 anchor geometry updated:',len(m['objects']),'villa objects')
