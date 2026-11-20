"""Open oak divider from P10 west face, ending short of main doorway."""
objects[:]=[o for o in objects if not(o['floor']==0 and o['name'].startswith('Drawing dining '))]
start56=.520+.450/2
end56=metadata['mainEntranceRevision45']['door']['xInterval'][0]-.100
# Just inside north wall; east end attached to P10 west face.
z56=11.022-.075
length56=end56-start56
for x in [start56+.025,end56-.025]:local('Drawing dining screen end post | R56 P10',x,1.8,z56,.05,2.4,.08,'oak',0,'partition')
for y in [.625,2.975]:local('Drawing dining screen rail | R56 P10',(start56+end56)/2,y,z56,length56,.05,.08,'oak',0,'partition')
count56=11
for i in range(count56):
 x=start56+.075+(length56-.150)*i/(count56-1)
 local('Drawing dining oak slat | R56 P10',x,1.8,z56,.035,2.3,.06,'oak',0,'partition')
metadata['drawingRevision']['partition']={'xInterval':[start56,end56],'centreZ':z56,'height':2.4,'thickness':.08,'material':'light oak open slats','attachment':'P10 west face, just inside north wall','direction':'west toward entrance','doorJambClearance':.100,'overallLength':length56,'previousP08ScreenRemoved':True}
metadata['diningRevision']['circulation']['status']='former cross-route divider removed; furniture route clear using kitchen bend'
metadata['diningRevision55'].update(status='implemented; divider completed by revision 56',divider='relocated to P10, westward and 100 mm short of main door east jamb')
metadata['dividerRevision56']={'status':'implemented','ownerDirection':'west toward entrance, stopping before doorway','vastuReview':'Light open oak treatment retained; existing entry and kitchen directions unchanged, screen stops clear of main doorway. No new directional exception identified. Traditional guidance is not scientific certification.','limits':'Decorative pillar attachment, window cleaning access and frame fixings require detailing.'}
metadata['revision']='56-P10-oak-divider-and-bent-passage'
metadata['notes'].insert(0,'Revision 56: old P08 drawing/dining divider removed. Oak screen now runs west from P10 west face to 100 mm before main door east jamb, retaining open slats and 2.4 m overall frame height; shortened to fit available width. Prior dining east shift, kitchen unchanged and bent circulation retained.')
