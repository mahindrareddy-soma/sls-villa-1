"""Restore the bathroom north-wall extent and fit full-width 18-inch cupboards."""
KEY='bedroom1FullSouthCupboards18in'
def apply(model):
 if model.get(KEY):return
 ox,oz=model['buildingOrigin'];objects=model['objects'];start,end=4.775,7.675;depth=.4572;length=end-start;south=7.562;gap=.4572
 wall=next(o for o in objects if o['floor']==1 and o['name']=='Bedroom 1 south wall')
 oldstart=wall['p'][0]-ox-wall['s'][0]/2
 wall['p'][0]=ox+(start+end)/2;wall['s'][0]=length
 body=next(o for o in objects if o['floor']==1 and o['name']=='Bedroom 1 south cupboard')
 oldfront=body['p'][2]-oz+body['s'][2]/2
 body['p'][0]=ox+(start+end)/2;body['p'][2]=oz+south+depth/2;body['s'][0]=length;body['s'][2]=depth
 fronts=[o for o in objects if o['floor']==1 and o['name']=='Bedroom 1 cupboard sliding front']
 pulls=[o for o in objects if o['floor']==1 and o['name']=='Bedroom 1 cupboard recessed pull']
 fronts.sort(key=lambda o:o['p'][0]);pulls.sort(key=lambda o:o['p'][0])
 for i,o in enumerate(fronts):o['p'][0]=ox+start+(i+.5)*length/len(fronts);o['p'][2]=oz+south+depth-.008;o['s'][0]=length/len(fronts)-.008
 for i,o in enumerate(pulls):o['p'][0]=ox+start+(i+.5)*length/len(pulls)+.18;o['p'][2]=oz+south+depth-.003
 dz=south+depth-oldfront
 for o in objects:
  if o['floor']==1 and o['name'] in ['Bedroom 1 bed base','Bedroom 1 mattress','Bedroom 1 low west headboard','Bedroom 1 pillow']:o['p'][2]+=dz
 model['bedroom1Revision37']['bathroomNorthWall'].update(xInterval=[start,end],eastPassageClear=start-3.590,extensionRemoved=True)
 layout=model['bedroom1SouthStorageWestBed'];layout['cupboards'].update(xInterval=[start,end],zInterval=[south,south+depth],length=length,depth=depth);layout['bed']['centre'][1]+=dz
 layout['clearCupboardToBedGap']=gap
 layout['retained']='NE study/chairs, doors/windows, columns/RCC, stairs/lift and other rooms/floors unchanged; former 914.4 mm passage widened to 1185 mm by removing wall extension'
 model[KEY]=dict(status='implemented',cupboardSizeMM=[2900,457.2,2400],cupboardLocalX=[start,end],cupboardLocalZ=[south,south+depth],removedNorthWallExtensionMM=round((start-oldstart)*1000,1),retainedWallLocalX=[start,end],passageClearMM=1185,bedShiftSouthMM=152.4,clearCupboardBedGapMM=457.2,bedHead='west',headboardHeightMM=850,retained='Study, chairs, vestibule cupboards, doors/windows, RCC/columns, other rooms/floors unchanged',vastuReview='South storage retained and reduced in depth; existing approved head-west exception preserved. Passage widened within the same room. No new traditional directional exception identified; traditional guidance is not scientific certification.')
 model['notes'].insert(0,'Bedroom 1: main cupboards now 2900 W x 457.2 D x 2400 H mm across restored bathroom north wall. Removed 270.6 mm eastward wall extension; passage now 1185 mm clear. Bed moved 152.4 mm south to retain exact 457.2 mm cupboard gap; head-west/850 mm headboard and NE L study retained.')
