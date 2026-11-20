"""Owner-approved east deck roof and north parking extension to P10."""
exec((ROOT/'scripts/revision53_east_canopy_proposal.py').read_text(),globals())
r53.update(status='implemented; owner explicitly approved east/northeast covering',vastuApprovalRequired=False,vastuExceptionApproved=True,northDeckBeyondP10='east portion remains open; west portion covered by requested parking extension')
metadata['eastDeckRevision53']['canopyStatus']='implemented in revision 54 with explicit owner approval'
metadata['notes'].pop(0) # Replace review-only message with applied revision.
# Extend the existing north-falling parking roof to P10 east face.
# Preserve its existing roof, gate supports and the 100 mm lift notch.
roof_a54=PX+.520-.225
extension54=roof_a-roof_a54
beam27('R54 Parking extension front beam',(roof_a54,roof_y(roof_n(roof_a54))-.12,roof_n(roof_a54)-.08),(roof_a,roof_y(roof_n(roof_a))-.12,roof_n(roof_a)-.08),.14,.24)
beam27('R54 Parking extension P10 rear beam',(roof_a54,roof_y(roof_s)-.12,roof_s),(roof_a,roof_y(roof_s)-.12,roof_s),.14,.24)
count54=math.ceil(extension54/.650)
for i in range(count54+1):
 xx=roof_a54+extension54*i/count54;nn=roof_n(xx)
 beam27('R54 Parking extension rafter',(xx,roof_y(roof_s)-.08,roof_s),(xx,roof_y(nn)-.08,nn),.065,.140)
count54=math.ceil(extension54/.250)
for i in range(count54):
 ta=roof_a54+extension54*i/count54;tb=roof_a54+extension54*(i+1)/count54;xx=(ta+tb)/2;nn=min(roof_n(ta),roof_n(tb))
 beam27('R54 Parking extension waterproof substrate',(xx,roof_y(roof_s),roof_s),(xx,roof_y(nn),nn),tb-ta-.004,.035,'roof27')
 rows=math.ceil((nn-roof_s)/.320)
 for j in range(rows):
  sa=roof_s+(nn-roof_s)*j/rows;sb=roof_s+(nn-roof_s)*(j+1)/rows
  beam27('R54 Parking extension terracotta finish',(xx,roof_y(sa)+.040,sa),(xx,roof_y(sb)+.040,sb),tb-ta-.004,.040,'parkingClayLight48' if (i+3*j)%7==0 else 'parkingClay48')
# Support north eave on new perimeter post, clear of pedestrian gate/entry.
xx=roof_a54+.050;zz=front_at(xx)-.150;top=roof_y(zz)-.160
box('R54 Parking extension east perimeter post',xx,top/2,zz,.100,top,.100,'trim',0,'parking-canopy')
beam27('R54 Parking extension front gutter',(roof_a54,roof_y(roof_n(roof_a54))-.030,roof_n(roof_a54)-.040),(roof_a,roof_y(roof_n(roof_a))-.030,roof_n(roof_a)-.040),.120,.080,'roof27')
parking27['canopy'].update(xInterval=[roof_a54,roof_b49],status='extended east to P10 east face; original lift notch and north fall retained')
parking27['canopy']['patches'].insert(0,('P10 east extension',roof_a54,roof_a,roof_s))
metadata['canopiesRevision54']={'status':'implemented','eastCanopyApproval':'Owner explicitly approved the disclosed east/northeast covering exception before implementation.','parkingEastEdgeSiteX':roof_a54,'parkingExtensionEast':extension54,'parkingExtentReference':'P10 east face; south attachment line retained at north facade','parkingRoofFall':'north, unchanged 7 percent','eastRoofFall':'east, 7 percent','junction':'Separate roof edges at P10 corner: east deck roof remains below chajja; parking roof starts north of chajja span. No continuous beam added beneath balcony.','retained':['two cars','lift notch','vehicle and pedestrian gates','east planting strip','existing chajja','all balcony and lift framing'],'vastuReview':'Explicit east/northeast canopy approval and existing north parking canopy approval retained; traditional guidance is not scientifically established effects or universal certification.','limits':'Conceptual framing, P10 attachment, column foundations, terracotta load, drainage and flashing require engineering.'}
metadata['revision']='54-approved-east-and-parking-canopies'
metadata['notes'].insert(0,'Revision 54: owner-approved parking-style east deck canopy applied between P04 and P10 below chajja, nominal minimum clearance 60.5 mm. North parking canopy extended east to P10 east face by %.1f mm, retaining existing north fall, terracotta finish and lift notch. Two cars and gates unchanged. Roofs have separate edges at P10 corner; conceptual supports and junction detailing require engineering.'%(extension54*1000))
