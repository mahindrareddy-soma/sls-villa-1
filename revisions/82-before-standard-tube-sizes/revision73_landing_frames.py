"""Two step-frame width rails; one open landing frame with six level cross rails."""
# Replace one rail with two, evenly dividing the inside into three clear strips.
objects[:]=[o for o in objects if not (o.get('role')=='tread-frame' and 'middle width rail' in o['name'])]
frames73=[]
for fr in frames72:
 x0,x1=fr['outerX'];z0,z1=fr['outerZ'];top=fr['topGF'];gap=(x1-x0-.160)/3
 centres=[x0+.040+gap+.020,x0+.040+2*gap+.060]
 for j,xc in enumerate(centres):
  for band,y,h,w,xoff in [('top flange',top-.0015,.003,.040,0),('bottom flange',top-.0185,.003,.040,0),('east web',top-.010,.014,.003,-.0185),('west web',top-.010,.014,.003,.0185)]:
   local('Q01 Tread frame rise '+str(fr['rise'])+' RHS20x40x3 middle width rail '+str(j+1)+' | '+band,xc+xoff,.6+y,(z0+z1)/2,w,h,z1-z0-.080,'frame71',0,'q01');objects[-1]['role']='tread-frame'
 nf=copy.deepcopy(fr);nf.update(middleMemberCount=2,middleMemberCentresX=centres,clearSpacesEitherSideOfMiddle=[gap,z1-z0-.080]);frames73.append(nf)
# Landing frame top level retained; upper branch top bears at its underside.
land_top73=landing63;land_h73=.0508;land_w73=.1016;land_t73=.003
land_under73=land_top73-land_h73
new_upper_y73=land_under73-.0635
shift73=new_upper_j_y72-new_upper_y73
remove73=('Q01 S2 upper sloping','Q01 L2 upper 90-degree','Q01 Upper landing raised-branch','Q01 Upper miter','Q01 Upper plate weld','Q01 CU upper-flight steel post')
objects[:]=[o for o in objects if not o['name'].startswith(remove73)]
uJ73=[landing_x66,new_upper_y73,c2_z66];uA73=[plate_front67,upper_a72[1]-shift73,c2_z66]
hollow67('S2 upper sloping stringer',uJ73,uA73,nA=nu72,nB=[1,0,0])
hollow67('L2 upper 90-degree landing branch',uJ73,[beam_x67,new_upper_y73,c2_z66],nA=nu72)
hollow67('Upper landing raised-branch vertical link',[beam_x67,landing_center67,c2_z66],[beam_x67,new_upper_y73,c2_z66])
cu_top73=cu_top72-shift73
hollow67('CU upper-flight steel post',[cu_x69,base67,cu_z69],[cu_x69,cu_top73,cu_z69],nB=[new_up_slope72,1,0],role='post')
for name,x,y,z in [('Upper miter',landing_x66,new_upper_y73,c2_z66),('Upper plate weld',plate_front67,uA73[1],c2_z66)]:
 local('Q01 '+name+' | weld seam reference, specification pending',x,.6+y,z,.009,.140,.140,'weld67',0,'q01');objects[-1]['role']='steel'
# Only upper support sloping bottom faces move down; horizontal tops stay put.
for o in objects:
 if o.get('role')=='tread-support' and o['name'].startswith('Q01 Upper tread'):
  for v in o['vertices'][:4]:v[1]-=shift73
for p in cut_pipes67:
 if p['rise']>=8:p['bottomAtCentreGF']-=shift73;p['heightAtCentre']+=shift73
# One large hollow perimeter frame, 2in vertical and 4in horizontal rail width.
land_surf73=next(p for p in q01_surfaces if p['mark'].startswith('Single landing'))
lx0,lx1=land_surf73['x'];lz0,lz1=land_surf73['z']
start_land_obj73=len(objects)
out=loop71(lx0,lx1,lz0,lz1,0);inn=loop71(lx0,lx1,lz0,lz1,land_w73)
outin=loop71(lx0,lx1,lz0,lz1,land_t73);innout=loop71(lx0,lx1,lz0,lz1,land_w73-land_t73)
prefix='Landing large frame RHS50.8H x101.6W x3 mm'
wallquad71(prefix+' top flange',out,inn,land_top73-.003,land_top73)
wallquad71(prefix+' bottom flange',out,inn,land_under73,land_under73+.003)
wallquad71(prefix+' outer web',out,outin,land_under73+.003,land_top73-.003)
wallquad71(prefix+' inner web',innout,inn,land_under73+.003,land_top73-.003)
for o in objects[start_land_obj73:]:o['role']='landing-frame'
num73=6;gap_land73=(lz1-lz0-2*land_w73-num73*land_w73)/(num73+1);centres_z73=[]
for j in range(num73):
 zz=lz0+land_w73+(j+1)*gap_land73+(j+.5)*land_w73;centres_z73.append(zz)
 for band,y,h,d,zoff in [('top flange',land_top73-.0015,.003,.1016,0),('bottom flange',land_under73+.0015,.003,.1016,0),('south web',land_top73-.0254,.0448,.003,-.0493),('north web',land_top73-.0254,.0448,.003,.0493)]:
  local('Q01 Landing internal level rail '+str(j+1)+' RHS50.8x101.6x3 | '+band,(lx0+lx1)/2,.6+y,zz+zoff,lx1-lx0-2*land_w73,h,d,'frame71',0,'q01');objects[-1]['role']='landing-frame'
# Landing perimeter bears directly on upper branch; two short hollow supports
# transfer its southern portion to the lower branch without entering last tread.
for j,xx in enumerate([lx0+.0635,lx1-.0635]):
 hollow67('Landing lower-branch short support '+str(j+1),[xx,landing_center67+.0635,lower_cz66],[xx,land_under73,lower_cz66],role='landing-frame')
metadata['stairTreadFrameRevision71'].update(frames=frames73,supersededBy=73)
metadata['stairFrameRevision72'].update(frames=frames73,upperSupportCentreHeight=upper_support72+shift73,upperLandingRise=new_upper_y73-landing_center67,upperStringerEndpointGF=uA73[1],supersededBy=73)
metadata['stairSteelRevision67'].update(upperLandingBranchGF=new_upper_y73,upperStringerEndGF=uA73[1],treadSupports=cut_pipes67)
metadata['stairUpperSupportRevision69'].update(topAtCentreGF=cu_top73,heightAtCentre=cu_top73-base67)
metadata['stairLandingFrameRevision73']={'status':'implemented','stepMiddleRails':2,'stepSection':[.020,.040,.003],'landingSection':[.0508,.1016,.003],'landingOrientation':'2 inch vertical; 4 inch horizontal across rail','outerX':[lx0,lx1],'outerZ':[lz0,lz1],'size':[lx1-lx0,lz1-lz0],'topGF':land_top73,'undersideGF':land_under73,'internalRailCount':num73,'internalRailCentresZ':centres_z73,'internalRailClearLength':lx1-lx0-2*land_w73,'clearGapBetweenRails':gap_land73,'shortLowerBranchSupports':2,'upperBranchLowered':shift73,'upperSupportCentreHeight':upper_support72+shift73,'diagramToggle':'landingFrames','limits':'Landing frame connections, short supports, branch load path, capacity, walking infill and guarding need structural detailing. Six internal rails are coplanar, not additional risers.'}
metadata['revision']='73-double-step-rails-open-landing-frame'
metadata['notes'].insert(0,'Revision73:2middlewidthrails per20x40x3stepframe,evenlyspaced. Addsinglelandinglargeframe914.4x2139mm,50.8H x101.6W x3RHS,6internallevelrails. Landingtop+1271.6667mm retained; upperbranchlowered19.467mm so its top meets landingunderside; 2short127x127x6supports transferlowerportionto lowerbranch. Uppercutpipes109.467mmcentre; CUheadfollows. Anchors,pillars,rises/stepfootprints retained. Frame/CUtogglesandindependentlandingtoggle. No newtraditional Vastu exception; allconnections/capacitiesprovisional.')
