"""Owner-selected Bedroom 1 furniture layout. No wall, window or RCC changes."""
import copy
KEY='bedroom1SouthStorageWestBed'
def apply(model):
 if model.get(KEY):return
 ox,oz=model['buildingOrigin'];ffl=model['levels'][1];obs=model['objects'];old=copy.deepcopy(model['bedroom1Revision37'])
 oldbed=old['bed']['centre']; oldcup=[(7.675+old['cupboards']['frontX'])/2,sum(old['cupboards']['zInterval'])/2]
 depth=old['cupboards']['depth'];length=old['cupboards']['zInterval'][1]-old['cupboards']['zInterval'][0];gap=old['cupboards']['clearAisle']
 south=7.562;front=south+depth;bedz=front+gap+.9;bedx=7.675-.09-1.;cupx=7.675-length/2;cupz=south+depth/2
 changed=[];removed=[]
 for o in list(obs):
  if o['floor']!=1:continue
  n=o['name']
  if n.startswith(('Bedroom 1 north study ','Bedroom 1 west study ')):
   removed.append(o);obs.remove(o);continue
  if n in ['Bedroom 1 bed base','Bedroom 1 mattress','Bedroom 1 south headboard','Bedroom 1 pillow']:
   x,z=o['p'][0]-ox,o['p'][2]-oz;o['p'][0]=ox+bedx-(z-oldbed[1]);o['p'][2]=oz+bedz+(x-oldbed[0]);o['s'][0],o['s'][2]=o['s'][2],o['s'][0]
   if n=='Bedroom 1 south headboard':o['name']='Bedroom 1 low west headboard';o['p'][1]=ffl+.425;o['s'][1]=.85
   changed.append(o['name'])
  elif n in ['Bedroom 1 west cupboard','Bedroom 1 cupboard sliding front','Bedroom 1 cupboard recessed pull']:
   x,z=o['p'][0]-ox,o['p'][2]-oz;o['p'][0]=ox+cupx+(z-oldcup[1]);o['p'][2]=oz+cupz-(x-oldcup[0]);o['s'][0],o['s'][2]=o['s'][2],o['s'][0]
   if n=='Bedroom 1 west cupboard':o['name']='Bedroom 1 south cupboard'
   changed.append(o['name'])
 def add(name,x,z,w,h,d,y,mat='oak'):
  obs.append(dict(name='Bedroom 1 NE L study '+name,p=[ox+x,ffl+y,oz+z],s=[w,h,d],mat=mat,floor=1,kind='furniture',rot=0))
 # Joined top rectangles, notched 20 mm around retained P11 at the NE corner.
 for name,xa,xb,za,zb in [('east return top',3.525,4.025,8.987,10.887),('north top',4.025,5.0692,10.487,10.987),('column-notch top',3.830,4.025,10.887,10.987)]:
  add(name,(xa+xb)/2,(za+zb)/2,xb-xa,.04,zb-za,.73)
 for x,z in [(3.565,9.027),(3.985,9.027),(3.565,10.817),(3.985,10.937),(5.0292,10.527),(5.0292,10.947)]:add('support leg',x,z,.035,.71,.035,.355,'trim')
 # Retain the north chair and move the previous NW chair east, facing the return.
 for oldprefix,newprefix,newx,newz,turn in [('north','north-facing',4.4596,10.137,False),('west','east-facing',4.375,9.35,True)]:
  seat=next(o for o in removed if o['name']==f'Bedroom 1 {oldprefix} study chair seat');sx,sz=seat['p'][0]-ox,seat['p'][2]-oz
  for orig in removed:
   if not orig['name'].startswith(f'Bedroom 1 {oldprefix} study chair '):continue
   o=copy.deepcopy(orig);dx=orig['p'][0]-ox-sx;dz=orig['p'][2]-oz-sz
   if turn:dx,dz=-dz,dx;o['s'][0],o['s'][2]=o['s'][2],o['s'][0]
   o['p'][0]=ox+newx+dx;o['p'][2]=oz+newz+dz;o['name']=o['name'].replace(f'{oldprefix} study chair',f'NE L study {newprefix} chair');obs.append(o)
 add('north notebook',4.5796,10.737,.22,.014,.28,.757,'white');add('east notebook',3.775,9.47,.28,.014,.22,.757,'white')
 model[KEY]=dict(status='implemented',bed=dict(head='west',centre=[bedx,bedz],planSize=[2.,1.8],mattressSize=[1.96,1.76],headboardHeight=.85,headboardReason='Below retained 900 mm west-window sill and 877.5 mm lowest frame edge'),cupboards=dict(wall='south',xInterval=[7.675-length,7.675],zInterval=[south,front],length=length,depth=depth,height=2.4,doors='sliding with recessed pulls'),clearCupboardToBedGap=gap,study=dict(location='northeast',shape='L',height=.75,depth=.5,northArmX=[3.525,5.0692],eastReturnZ=[8.987,10.987],columnNotchClearance=.020,chairFacing=['north','east'],movedNorthwestChairTo=[4.375,9.35]),retained='All other objects; room walls, openings, columns, RCC, stairs, lift; 914.4 mm Bedroom 1 passage and vestibule door/bathroom access; entrance cupboards unchanged',vastuReview='Prior explicit Bedroom 1 head-west approval retained. South storage and north/east study orientations follow the previously reviewed traditional preferences; no new directional exception identified. Traditional guidance is not scientific certification.',changedObjects=changed,removedStudyObjects=len(removed))
 model['bedroom1Revision37']['status']='Furniture superseded by bedroom1SouthStorageWestBed; walls and openings retained'
 model['bedroom1Revision38']['northwestStudy']['status']='Superseded by northeast L study; chair moved east'
 model['notes'].insert(0,'Bedroom 1: south-wall cupboards, bed head-west under retained prior approval, exact 457.2 mm aisle. 850 mm low headboard below retained west window. NE L study notched around P11, north/east-facing chairs. Furniture only; openings/columns and other rooms unchanged.')
