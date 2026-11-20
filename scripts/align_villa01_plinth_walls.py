"""Apply confirmed Villa 01 reference to unambiguous wall planes only.
Do not transform RCC, lift, or upper-floor internal support without framing plans.
"""
from pathlib import Path
import json,copy
ROOT=Path(__file__).resolve().parents[1]
KEY='villa01PlinthWallAlignment'
def apply(metadata):
 if metadata.get(KEY):return
 px,pz=metadata['buildingOrigin'];changes=[]
 exterior={'Rear wall':(2,.0484,.100),'Left side wall':(0,.0484,.100),
 'West exterior south of stair bay':(0,7.7766,7.650),'West exterior north of stair bay':(0,7.7766,7.650),
 'West stair-back wall P06–P07':(0,7.7258,7.650),'Right side wall':(0,7.7766,7.650),
 'R43 West stair bay masonry':(0,7.7766,7.650),
 'Entrance wall':(2,11.0886,10.937),'Front glazed facade':(2,11.0886,10.937),
 'R49 Former east lift opening masonry':(0,.0484,.100)}
 def move(o,axis,delta):o['p'][axis]+=delta
 def resize_end(o,axis,old,new):
  origin=px if axis==0 else pz;p=o['p'][axis]-origin;s=o['s'][axis];a,b=p-s/2,p+s/2
  if abs(a-old)<1e-6:a=new
  if abs(b-old)<1e-6:b=new
  o['p'][axis]=origin+(a+b)/2;o['s'][axis]=b-a
 for i,o in enumerate(metadata['objects']):
  if 'p' not in o or o.get('liftAssembly100') or o.get('liftContext100'):continue
  before=copy.deepcopy(o);name=o['name'];f=o.get('floor');axis=None
  if name in exterior:
   axis,old,new=exterior[name];move(o,axis,new-old)
   if axis==2:
    resize_end(o,0,-.0532,-.0016);resize_end(o,0,7.8782,7.7516)
   else:
    resize_end(o,2,.150,.200);resize_end(o,2,11.1902,11.0386)
  elif f==0 and name=='Kitchen / guest bedroom separation':
   move(o,0,-.125);resize_end(o,2,.150,.200);resize_end(o,2,3.645,3.594)
  elif f==0 and name=='Guest bedroom front wall':
   move(o,2,-.051);move(o,0,-.125)
  elif o.get('kind')=='opening':
   x=o['p'][0]-px;z=o['p'][2]-pz
   if f==0 and name.startswith('D1') and abs(z-3.695)<.035 and 3.55<x<4.8:
    move(o,2,-.051);move(o,0,-.125)
   elif f in [0,1,2,3]:
    if abs(z-11.0886)<.08:move(o,2,10.937-11.0886)
    elif abs(z-.0484)<.08:move(o,2,.100-.0484)
    elif abs(x-.0484)<.09 and .1<z<11.2:move(o,0,.100-.0484)
    elif abs(x-7.7766)<.09 and .1<z<11.2:move(o,0,7.650-7.7766)
  # Keep directly attached cabinets/TVs flush without changing their sizes.
  elif f==0:
   if name.startswith(('Kitchen west','Fridge','Refrigerator')):move(o,0,-.125)
   elif name.startswith(('Guest TV','Guest north cupboard')):move(o,2,-.051)
   elif name.startswith(('Living north TV','Living TV')):move(o,2,-.1516)
  if before!=o:
   o['plinthAlignmentReference']='Villa 01 SD-4 R0; plan coordination only'
   changes.append({'index':i,'name':name,'floor':f,'beforeP':before['p'],'afterP':o['p'][:],'beforeS':before['s'],'afterS':o['s'][:]})
 metadata[KEY]={'status':'Confirmed governing source; primary wall planes coordinated; full structural support verification incomplete',
 'source':'source-structure/plinth-beams/Villa no.01 LS North PB.pdf','drawing':'SD-4 R0, 30-11-2025',
 'ownerConfirmedGoverningReference':True,'registration':'Source E assumed south / A north from column pattern, source southeast outer beam corner at existing local (0,0); no absolute site survey supplied',
 'basis':'200 mm PB1 beam width; left depth chain used. 25 mm alternate chain discrepancy remains unresolved.',
 'changes':changes,'remaining':['Upper internal walls need upper-floor framing/slab support verification.','External wet rooms, utility, plot walls/decks and lift need separate foundation/framing references.','25 mm depth and short-spine dimension closure; 1 mm eastern bay label difference.','RCC columns, floor beams/slabs, stairs and lift kept at existing coordinates; their junctions with revised wall planes require coordination.','Exterior 203.2 mm wall envelopes exceed 200 mm source beam width by 3.2 mm; bearing/detailing must be checked.'],
 'vastu':'Room directions/uses and existing approved exceptions retained; no new directional exception identified.'}
 metadata['notes'].insert(0,'Villa 01 SD-4 now governs plinth reference per owner confirmation. Primary exterior wall planes and GF kitchen/guest divider/front wall coordinated to source beam axes, attached openings moved. Upper internal and external wall supports remain unverified; dimension closure and RCC/stair/lift junctions unresolved. See output/plinth-wall-alignment/ALIGNMENT-REVIEW.md.')
if __name__=='__main__':
 import sys
 sys.path.insert(0,str(ROOT))
 from scripts.finalize_lift_villa import export_current_villa
 path=ROOT/'output/villa-002-model.json';metadata=json.loads(path.read_text());apply(metadata);export_current_villa(metadata)
 (ROOT/'output/plinth-wall-alignment/applied-wall-changes.json').write_text(json.dumps(metadata[KEY],indent=2))
 print(len(metadata[KEY]['changes']),'objects coordinated')
