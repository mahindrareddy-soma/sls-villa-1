"""Second upright on C1's B3 beam, directly under upper-flight stringer."""
cu_x69=c1_x66;cu_z69=c2_z66
cu_top69=landing_center67+up_slope67*(landing_x66-cu_x69)-.0635*math.sqrt(1+up_slope67**2)
hollow67('CU upper-flight steel post',[cu_x69,base67,cu_z69],[cu_x69,cu_top69,cu_z69],nB=[up_slope67,1,0],role='post')
plate67('CU upper-flight base anchor',[cu_x69,-.1464,cu_z69],'y',.250,.250,.180,.180)
metadata['groundStair'].update(posts=3,postIds=['C1','CU','CP'])
metadata['stairSteelRevision67'].update(CUPostXZ=[cu_x69,cu_z69],anchorCount=anchor_count67,anchorGroups=plate_records67)
metadata['stairUpperSupportRevision69']={'status':'implemented','id':'CU','section':[.127,.127,.006],'centreLocalXZ':[cu_x69,cu_z69],'alignedWith':'C1, same local X; both vertical','spacingFromC1':cu_z69-lower_cz66,'bearing':'same B3 longitudinal plinth reference as C1','baseGF':base67,'topAtCentreGF':cu_top69,'heightAtCentre':cu_top69-base67,'topCut':'matches upper stringer underside slope','anchors':'4 illustrative M16 anchors through provisional 12 mm base plate, same scheme as C1','limits':'Post member owner intent; capacity, beam bearing, weld and anchors need engineered design.'}
metadata['revision']='69-upper-stringer-support-post-on-C1-beam'
metadata['notes'].insert(0,'Revision 69 adds CU vertical SHS127x127x6 post on same B3 beam as C1 at local x5.581608,z5.384, directly under upper stringer; C1 is z4.245, spacing1139mm. Sloping head cut follows upper-stringer underside. Four illustrative base anchors match C1 scheme; now3 steel posts and6 anchor groups/24bolts. Prior C2/C3 removal and anchored-beams-only extracted view retained. All prior geometry/riser/tread support pipes unchanged. Same stair zone/directions; no new traditional Vastu exception identified.')
