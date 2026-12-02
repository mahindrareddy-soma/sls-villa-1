"""R52: ground east continuous P04-P10 shade at existing pooja vent shade height."""
old_names52=['R46 East chajja 02','R46 East chajja 03','R49 Dining full-bay chajja']
vent_shade52=next(o for o in objects if o['name']=='R46 East chajja 03')
previous_under52=vent_shade52['vertices'][0][1]
# Owner revision: chajja bears on the first-floor (ground roof) slab top +3.870 m over a 3 in (76.2 mm) DPC.
slab_top52=3.870;dpc52=.0762;under52=slab_top52+dpc52
objects[:]=[o for o in objects if o['name'] not in old_names52]
pillar52={p[0]:p[1:] for p in pillar_layout}
start52,end52=pillar52['P04'][1],pillar52['P10'][1]
wall_x52=-.0532;root_x52=wall_x52+.030;edge_x52=wall_x52-.600
base52=[[PX+root_x52,under52,PZ+start52],[PX+root_x52,under52,PZ+end52],[PX+edge_x52,under52-.012,PZ+end52],[PX+edge_x52,under52-.012,PZ+start52]]
# Owner-approved taper (2 Dec 2026): 100 mm at the wall block face to 75 mm at the tip; soffit unchanged.
taper_len52=.6516  # block face to tip
root_thk52=.075+.025*(root_x52-edge_x52)/taper_len52  # thickness at the modelled root, 30 mm into the finish zone
vs52=base52+[[x,y+(root_thk52 if i<2 else .075),z] for i,(x,y,z) in enumerate(base52)]
anchors52=[]
for pn52 in ['P04','P08','P10']:
 zc52=PZ+pillar52[pn52][1]
 objects.append(dict(name='R52 %s chajja anchor plate and packing | 23.2 mm indicative'%pn52,p=[PX+root_x52/2,under52+.075,zc52],s=[abs(root_x52),.150,.200],rot=0,mat='qsteel',floor=0,kind='chajja-anchor'))
 for k52,yy52 in enumerate([under52+.0375,under52+.1125]):
  objects.append(dict(name='R52 %s chajja anchor stud %d | 16 mm indicative'%(pn52,k52+1),p=[PX+.075,yy52,zc52],s=[.150,.016,.016],rot=0,mat='qsteel',floor=0,kind='chajja-anchor'))
 anchors52.append(pn52)
objects.append(dict(name='R52 Ground east continuous P04-P10 chajja',vertices=vs52,faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mat='white',floor=0,kind='chajja'))
metadata['chajjaRevision52']={'status':'implemented','floor':0,'side':'east','pillars':['P04','P10'],'anchoredAtColumns':anchors52,'anchorage':'Indicative 200x150 plate with packing bridging the 23.2 mm root-to-column gap and two 16 mm studs per column; not designed','levelBasis':'first-floor slab top +3.870 m plus 76.2 mm (3 in) DPC; DPC itself not modelled','previousUndersideAtWall':previous_under52,'spanBasis':'pillar centrelines in north-south direction','localZInterval':[start52,end52],'length':end52-start52,'projectionBeyondWall':.600,'wallLocalX':wall_x52,'rootEmbed':.030,'thickness':'tapered','rootThickness':root_thk52,'tipThickness':.075,'thicknessApproval':'owner approved taper 2 Dec 2026 (100 mm at block face to 75 mm at tip)','outwardFall':.012,'slope':'1:50','undersideAtWall':under52,'topAtWall':under52+root_thk52,'heightBasis':'owner revision: sits on ground-floor roof slab top +3.870 m over 76.2 mm DPC, anchored to P04/P08/P10','removedSeparateShades':old_names52,'kitchenShadeRetained':True,'eastExceptionApproved':True,'vastuReview':'Continuous shading remains within the previously approved east/northeast shading treatment; no new traditional Vastu exception identified. Traditional guidance is not scientifically established effects or certification.','limits':'Long shade and its joints/supports, anchorage, waterproofing and drip require structural/detail design; named pillars describe span, not verified anchorage points.'}
metadata['diningChajjaRevision47']['status']='superseded by R49, then continuous R52 P04-P10 shade'
metadata['liftRevision49']['glazing']['shade']='continuous R52 P04-P10 at former pooja vent shade height; glazing retained'
metadata['revision']='52-ground-east-continuous-chajja'
metadata['notes'].insert(0,'Revision 52: ground east Drawing-window chajja removed; separate dining and pooja-vent shades merged into one 7.217 m continuous P04-P10 centreline-span chajja. Underside +3.9462 m (slab top +3.870 m plus 76.2 mm DPC; previously +3.5225 m), anchored to P04/P08/P10, 600 mm projection beyond wall, 75 mm thickness and outward 1:50 fall. Kitchen shade and all other geometry retained. Prior east/northeast shading Vastu approval retained; no new exception. Long-span support, anchorage, joints, waterproofing/drip need engineering.')
