"""20x40x3 tread frames + width-spanning middle rail; shorter upper cut supports."""
frame_w72=.040;frame_h72=.020;frame_t72=.003
upper_support72=.090
# Raise upper stringer to a uniform reference slope and 90 mm support-centre gap.
old_landing_upper72=landing_center67
new_up_slope72=q_riser/upper_going66
new_upper_j_y72=8*q_riser-frame_h72-upper_support72-.0635*math.sqrt(1+new_up_slope72**2)-new_up_slope72*(upper_going66/2)
upper_j72=[landing_x66,new_upper_j_y72,c2_z66]
upper_a72=[plate_front67,new_upper_j_y72+new_up_slope72*(landing_x66-plate_front67),c2_z66]
nu72=unit67(add67(unit67(sub67(upper_a72,upper_j72)),[-1,0,0]))
remove_names72=('Q01 S2 upper sloping','Q01 L2 upper 90-degree','Q01 Upper miter','Q01 Upper plate weld','Q01 CU upper-flight steel post')
objects[:]=[o for o in objects if o.get('role') not in ['tread-support','tread-frame'] and not o['name'].startswith(remove_names72)]
hollow67('S2 upper sloping stringer',upper_j72,upper_a72,nA=nu72,nB=[1,0,0])
hollow67('L2 upper 90-degree landing branch',upper_j72,[beam_x67,new_upper_j_y72,c2_z66],nA=nu72)
hollow67('Upper landing raised-branch vertical link',[beam_x67,landing_center67,c2_z66],[beam_x67,new_upper_j_y72,c2_z66])
cu_top72=new_upper_j_y72+new_up_slope72*(landing_x66-cu_x69)-.0635*math.sqrt(1+new_up_slope72**2)
hollow67('CU upper-flight steel post',[cu_x69,base67,cu_z69],[cu_x69,cu_top72,cu_z69],nB=[new_up_slope72,1,0],role='post')
for name,x,y,z in [('Upper miter',landing_x66,new_upper_j_y72,c2_z66),('Upper plate weld',plate_front67,upper_a72[1],c2_z66)]:
 local('Q01 '+name+' | weld seam reference, specification pending',x,.6+y,z,.009,.140,.140,'weld67',0,'q01');objects[-1]['role']='steel'
cut_pipes67.clear()
for surf in q01_surfaces:
 if not surf['mark'].startswith(('Lower tread','Upper tread')):continue
 x=sum(surf['x'])/2;z=sum(surf['z'])/2;frame_top=surf['rise']*q_riser;pipe_top=frame_top-frame_h72
 lower=surf['mark'].startswith('Lower');slope=down_slope67 if lower else -new_up_slope72
 center=lower_A67[1]+down_slope67*(x-start66) if lower else new_upper_j_y72+new_up_slope72*(landing_x66-x)
 bottom=center+.0635*math.sqrt(1+slope*slope)
 a=.0762;b=.0508;t=.004
 bands=[(-a,a,-b,-b+t),(-a,a,b-t,b),(-a,-a+t,-b+t,b-t),(a-t,a,-b+t,b-t)]
 for i,(x0,x1,z0,z1) in enumerate(bands):
  v=[[x+xx,bottom+slope*xx,z+zz] for xx,zz in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]+[[x+xx,pipe_top,z+zz] for xx,zz in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
  assert max(p[1] for p in v[:4])<pipe_top
  mesh67(surf['mark']+' RHS support | 101.6 x 152.4 x 4 mm | wall '+str(i+1),v,'pipe67','tread-support')
 cut_pipes67.append({'rise':surf['rise'],'centreLocalXZ':[x,z],'frameTopGF':frame_top,'topGF':pipe_top,'bottomAtCentreGF':bottom,'heightAtCentre':pipe_top-bottom,'cutAngleDegrees':math.degrees(math.atan(abs(slope))),'outerAcrossAlong':[.1016,.1524],'wallThickness':.004})
frames72=[]
for surf in q01_surfaces:
 if not surf['mark'].startswith(('Lower tread','Upper tread')):continue
 x0,x1=surf['x'];z0,z1=surf['z'];top=surf['rise']*q_riser
 out=loop71(x0,x1,z0,z1,0);inn=loop71(x0,x1,z0,z1,frame_w72)
 outin=loop71(x0,x1,z0,z1,frame_t72);innout=loop71(x0,x1,z0,z1,frame_w72-frame_t72)
 prefix='Tread frame rise '+str(surf['rise'])+' RHS 20H x 40W x 3 mm'
 wallquad71(prefix+' top flange',out,inn,top-frame_t72,top)
 wallquad71(prefix+' bottom flange',out,inn,top-frame_h72,top-frame_h72+frame_t72)
 wallquad71(prefix+' outer web',out,outin,top-frame_h72+frame_t72,top-frame_t72)
 wallquad71(prefix+' inner web',innout,inn,top-frame_h72+frame_t72,top-frame_t72)
 # Centre member spans across 1000 mm tread width, 920 mm between side rails.
 xc=(x0+x1)/2;zc=(z0+z1)/2;length=z1-z0-2*frame_w72
 for band,y,h,w,xoff in [('top flange',top-.0015,.003,.040,0),('bottom flange',top-.0185,.003,.040,0),('east web',top-.010,.014,.003,-.0185),('west web',top-.010,.014,.003,.0185)]:
  local('Q01 '+prefix+' middle width rail | '+band,xc+xoff,.6+y,zc,w,h,length,'frame71',0,'q01');objects[-1]['role']='tread-frame'
 frames72.append({'rise':surf['rise'],'outerX':[x0,x1],'outerZ':[z0,z1],'topGF':top,'undersideGF':top-frame_h72,'RHSheightWidthThickness':[.020,.040,.003],'innerOpening':[x1-x0-.080,z1-z0-.080],'middleMember':'across step width; same RHS','middleMemberClearLength':length,'clearSpacesEitherSideOfMiddle':[(x1-x0-.120)/2,z1-z0-.080]})
metadata['stairSteelRevision67'].update(upperCutAngleDegrees=math.degrees(math.atan(new_up_slope72)),upperLandingBranchGF=new_upper_j_y72,upperStringerEndGF=upper_a72[1],treadSupports=cut_pipes67)
metadata['stairUpperSupportRevision69'].update(topAtCentreGF=cu_top72,heightAtCentre=cu_top72-base67)
metadata['stairTreadFrameRevision71'].update(section=[.020,.040,.003],orientation='20 mm vertical; 40 mm horizontal rail width',frames=frames72,supportAdjustment='20 mm frame height; upper stringer raised to shorten cut support pipes',supersededBy=72)
metadata['stairFrameRevision72']={'status':'implemented','section':[.020,.040,.003],'middleRailDirection':'across 1000 mm step width','upperSupportCentreHeight':upper_support72,'upperLandingRise':new_upper_j_y72-old_landing_upper72,'upperSlopeDegrees':math.degrees(math.atan(new_up_slope72)),'upperStringerEndpointGF':upper_a72[1],'verticalLink':'same 127 x127 x6 SHS at landing iron beam, connecting raised upper branch','frames':frames72,'limits':'All new joints, raised-branch load path, CU head and frame fastenings require structural detailing; visibility toggles retained.'}
metadata['revision']='72-metric-tread-frames-shorter-upper-supports'
metadata['notes'].insert(0,'Revision72: frame RHS20x40x3mm,20mmvertical; addedone matching middle member across1000mmstepwidth,920mmbetweenperimeterrails. Step footprints/rises retained. Correct upperstringer formerlytoo low atlanding: raisedupperbranch/stringer withshort127x127x6verticalbeamlink; upperpipe heights now90mmatcentre, slope follows181.6667/280. Upperanchorplateretained,stringerendpointadjustedwithinplate; CUheadheight followsnewunderside. Lowersteelframe/anchors/pillarsunchanged. Frame/CUtogglesremain. Same traditional stairzone/directions,no new Vastu exception.')
