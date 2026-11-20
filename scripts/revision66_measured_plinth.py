"""Register owner blue decimal-foot dimensions to marked faces, retain RC pillars."""
ft66=.3048; beam_w66=.230;beam_d66=.300
# Door east/start jamb and guest north-wall stair-side face retained as datums.
door_start66=3.650;door_w66=3.18*ft66;door_end66=door_start66+door_w66
wall_face66=3.745
c1_face66=door_end66+2.78*ft66;c1_x66=c1_face66+beam_w66/2
b2_face66=wall_face66+5*ft66;c2_z66=b2_face66+beam_w66/2
far_face66=wall_face66+6.89*ft66
p6_mark66=c1_face66+7.34*ft66
p6_east66=7.710-.230/2
start66=door_end66+.1524;landing_x66=globals().get('landing_start_override75',6.4606);upper_going66=globals().get('upper_going_override75',.280);going66=(landing_x66-start66)/6
lower_z66=3.745;lower_cz66=lower_z66+.500
upper_z66=c2_z66-.500;north66=c2_z66+.500;landing_d66=north66-lower_z66
# Widen this doorway only, keeping its east/start jamb fixed.
def old_guest_door66(o):
 return o['floor']==0 and o['kind']=='opening' and o['name'].startswith('D1') and abs(o['p'][2]-(PZ+3.695))<.06 and 3.60<o['p'][0]-PX<4.70
objects[:]=[o for o in objects if not (o['floor']==0 and o['name']=='Guest bedroom front wall') and not old_guest_door66(o) and o['kind']!='q01']
wall('Guest bedroom front wall','x',3.695,3.550,7.675,.600,3.070,[(door_start66,door_w66,0,2.1,'D1')],0,.100)
q01_surfaces.clear()
for n in range(6):qsurface('Lower tread '+str(n+1),n+1,start66+n*going66,lower_z66,going66,1)
qsurface('Single landing 914.4 x 2139 mm',7,landing_x66,lower_z66,.9144,landing_d66)
for n in range(10):qsurface('Upper tread '+str(n+1),8+n,landing_x66-(n+1)*upper_going66,upper_z66,upper_going66,1)
qsurface('Arrival connection 235.6 mm | engineering required',18,3.425,upper_z66,.2356,1)
local('Q01 first-floor receiving surface | +3270 mm above GF / conceptual',2.925,3.860,c2_z66,1,.020,1,'oak',0,'q01')
qmember('N1 shallow floating nose allowance',(start66+going66/2,.08,lower_cz66),(c1_x66,low63,lower_cz66),.15,.07)
qmember('S1 RHS 250 x 150 x 8 pricing envelope',(c1_x66,low63,lower_cz66),(6.9178,spine63,lower_cz66))
qmember('S3 level single-landing spine',(6.9178,spine63,lower_cz66),(6.9178,spine63,c2_z66))
qmember('S2 RHS 250 x 150 x 8 pricing envelope',(3.6606,3.05,c2_z66),(6.9178,spine63,c2_z66))
for name,x,z,top in [('C1',c1_x66,lower_cz66,low63),('C2',6.9178,c2_z66,spine63),('C3',6.9178,3.695,landing63-.196)]:
 bottom=-.1524
 local('Q01 '+name+' MS post SHS 150 x 150 x 8 | conceptual measured-face registration',x,.6+(top+bottom)/2,z,.150,top-bottom,.150,'qsteel',0,'q01')
for name,x,z,level in [('A1 guest-side RC anchoring — not masonry',6.9178,3.745,landing63-.12),('A2 first-floor RC anchoring / arrival',3.425,c2_z66,3.15)]:
 local('Q01 '+name+' | conceptual zone, anchors not designed',x,.6+level,z,.3,.3,.3,'qanchor',0,'q01')
for x in [6.4981,7.3375]:local('Q01 single landing frame RHS 150 x 75 x 6 | conceptual',x,.6+landing63-.121,(lower_z66+north66)/2,.075,.15,landing_d66,'qsteel',0,'q01')
for zz in [lower_z66+.0375,c2_z66,north66-.0375]:local('Q01 single landing tie | conceptual',6.9178,.6+landing63-.121,zz,.7644,.15,.075,'qsteel',0,'q01')
qmember('A2 arrival transfer support',(3.425,3.05,c2_z66),(3.6606,3.05,c2_z66))
# Reference envelopes follow exact blue face positions. Section/bearing provisional.
materials['plinth66']=[.64,.67,.70,.65]
beam_specs66=[('B1 Guest north-wall plinth beam',[(3.425+7.825)/2,-.3024,3.695],[4.400,.300,.230]),('B2 5 ft transverse plinth beam',[(3.425+7.825)/2,-.3024,c2_z66],[4.400,.300,.230]),('B3 C1 longitudinal plinth beam',[c1_x66,-.3024,(3.695+far_face66)/2],[.230,.300,far_face66-3.695]),('B4 6.89 ft far transverse beam',[(3.425+7.825)/2,-.3024,far_face66+.115],[4.400,.300,.230])]
for name,p,s in beam_specs66:local(name+' | owner face dimensions / provisional section & datum',p[0],.6+p[1],p[2],*s,'plinth66',0,'stair-plinth')
st66=metadata['groundStair'];st66.update(firstTreadStartX=start66,guestDoorX=[door_start66,door_end66],guestDoorLateralGap=.1524,lowerGoingMetres=going66,upperGoingMetres=upper_going66,landingSize=[.9144,landing_d66],surfaces=q01_surfaces,northSouthOverruns=[0,0],receivingSurface={'xInterval':[2.425,3.425],'zInterval':[upper_z66,north66]})
st66['guestWallPost'].update(centreLocalXZ=[6.9178,3.695],bearing='B1 guest north-wall reference beam; vertical datum/section provisional')
if 'wallFaceRevision' in metadata:metadata['wallFaceRevision']['door'].update(xInterval=[door_start66,door_end66],widthMetres=door_w66)
metadata['stairMeasuredPlinthRevision66']={'status':'implemented with registration discrepancy recorded; no RC pillar relocation','source':'owner blue dimensions, corrected 2.78 ft; decimal feet to marked faces','horizontalFeet':[3.18,2.78,7.34],'perpendicularFeet':[5.00,6.89],'horizontalDatumDoorStartX':door_start66,'perpendicularDatumWallFaceZ':wall_face66,'doorWidth':door_w66,'c1BeamNearFaceX':c1_face66,'c1AxisX':c1_x66,'firstTransverseNearFaceZ':b2_face66,'firstTransverseAxisZ':c2_z66,'farTransverseNearFaceZ':far_face66,'P06MarkedEndpointX':p6_mark66,'P06ExistingEastFaceX':p6_east66,'P06FaceRegistrationDifference':p6_mark66-p6_east66,'farBeamToExistingP07SouthFaceDifference':far_face66-5.882,'beamSectionIllustration':[beam_w66,beam_d66],'beamTopSiteY':.4476,'posts':{'C1':[c1_x66,lower_cz66],'C2':[6.9178,c2_z66],'C3':[6.9178,3.695]},'limits':'Exact blue input values retained; image ticks approximate and registration to traced pillar faces differs. Beam section, centre lines derived from illustrative width, elevations, extent, bearing and capacity require site verification. Existing P05/P06/P07 retained.'}
metadata['revision']='66-owner-measured-stair-plinth-faces'
metadata['notes'].insert(0,'Revision 66: blue image dimensions use decimal feet and marked faces, owner corrected 2.78 ft. Door 3.18 ft=969.264 mm; C1 beam near face 2.78 ft beyond west jamb, 7.34 ft to image P06 reference. Transverse beam near faces at 5.00/6.89 ft north of guest wall stair-side face. Indicative beam width 230 mm derives C1/C2 centre lines; sections and elevations remain provisional. Door fixed east jamb, 152.4 mm stair start gap retained. Six lower goings now 281.4893 mm; 1000 mm flights, 280 mm upper goings and 18 x181.6667 mm rises retained. C2/upper flight shift 141 mm south, landing 914.4 x2139 mm; C3 remains aligned. P06 measured endpoint differs 108.84 mm from current east face; pillars retained. No new traditional Vastu location/direction exception identified.')
