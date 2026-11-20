"""R49: approved architectural lift relocation and conceptual framing.
Executed within build_model.py after R48, before JSON/GLB export.
"""
# Keep the source dimensions and assumed CAD registration explicit.
xa49,xb49=6.325,7.825 # R58: 1500 mm depth east-west, P12 west edge retained
zs49,zn49=10.907,12.687 # R58: 1780 mm width north-south across east entrance
levels49=metadata['levels']
roof49=levels49[3]+2.850
materials.update(liftBeam49=[.36,.40,.43,1],liftColumn49=[.55,.57,.55,1],liftWall49=[.86,.88,.87,1],liftGlass49=[.42,.65,.69,.25],conflict49=[.84,.26,.12,.22])
removed49=[]
def remove49(pred):
 global objects
 keep=[]
 for o in objects:
  if pred(o):removed49.append(o['name'])
  else:keep.append(o)
 objects[:]=keep
# Delete only components of the superseded east lift, not nearby furniture/screens.
remove49(lambda o:o['kind']=='lift' or o['name'].startswith(('Lift base','Lift landing','Lift call panel','Lounge 1 lift','Lounge 2 lift','R28 Terrace lift landing','R28 Terrace lift threshold','R28 Terrace lift call')) or o['name']=='R47 Dining glass door chajja')
# Ground: remove masonry inside the complete P04–P08 clear bay, clipping its ends.
clear_s49,clear_n49=4.030,7.397
for o in list(objects):
 if o['floor']!=0 or 's' not in o or o.get('rot') or o['name'] not in ['Left side wall','Lift entrance wall'] and 'east face • Lift entrance wall' not in o['name'] and 'east face • Left side wall' not in o['name']:continue
 a=o['p'][2]-PZ-o['s'][2]/2;b=a+o['s'][2]
 if b<=clear_s49+1e-8 or a>=clear_n49-1e-8:continue
 objects.remove(o);removed49.append(o['name'])
 for aa,bb in [(a,min(b,clear_s49)),(max(a,clear_n49),b)]:
  if bb-aa>1e-8:
   q=copy.deepcopy(o);q['p'][2]=PZ+(aa+bb)/2;q['s'][2]=bb-aa;objects.append(q)
# Fill the old upper landing openings; matching external white face.
for f in [1,2]:
 y=levels49[f]
 local('R49 Former east lift opening masonry',.0484,y+1.05,5.0968,.2032,2.1,.9,'wall',f,'structure')
 local('R49 Former east lift white exterior finish',-.0538,y+1.05,5.0968,.001,2.1,.9,'texturedWhite48',f,'exterior-finish')
# Former terrace landing becomes the same approved 3 ft solid + 6 ft open screen.
screen28('East former lift opening closure',(-.0016,4.6468),(-.0016,5.5468),3*FT,6*FT)
# Retain ground dining hinged pair, replace fixed portions with pillar-to-pillar glazing.
remove49(lambda o:o['floor']==0 and o['name'] in ['Dining glass door jamb','Dining fixed glass transom','Dining glazing header'])
gf49=levels49[0];glass_head49=levels49[1]-.300
door_a49,door_b49=door_south,door_north
bay_south49,bay_north49=clear_s49,clear_n49
clear_s49,clear_n49=bay_south49+dining_end_pin,bay_north49-dining_end_pin
for a,b in [(bay_south49,clear_s49),(clear_n49,bay_north49)]:
 local('Left side wall',.0484,(gf49+glass_head49)/2,(a+b)/2,
       .2032,glass_head49-gf49,b-a,'wall',0,'structure')
 local('R48 Textured white east face • Left side wall',-.0538,(gf49+glass_head49)/2,
       (a+b)/2,.001,glass_head49-gf49,b-a,'texturedWhite48',0,'exterior-finish')
for aa,bb in [(clear_s49,door_a49),(door_b49,clear_n49)]:
 local('R49 Dining full-height fixed glass',.075,(gf49+glass_head49)/2,(aa+bb)/2,.025,glass_head49-gf49,bb-aa,'glass',0,'opening')
for z in [clear_s49,door_a49,door_b49,clear_n49]:local('R49 Dining glazing vertical frame',.075,(gf49+glass_head49)/2,z,.09,glass_head49-gf49,.040,'trim',0,'opening')
for y in [gf49+.025,glass_head49-.025]:local('R49 Dining glazing continuous rail',.075,y,(clear_s49+clear_n49)/2,.09,.050,clear_n49-clear_s49,'trim',0,'opening')
transom_bottom49=gf49+2.100
local('R49 Dining full-bay door transom',.075,(transom_bottom49+glass_head49)/2,(door_a49+door_b49)/2,.025,glass_head49-transom_bottom49,door_b49-door_a49,'glass',0,'opening')
local('R49 Dining door transom rail',.075,transom_bottom49,(door_a49+door_b49)/2,.09,.05,door_b49-door_a49,'trim',0,'opening')
for f,top in [(0,gf49),(1,levels49[1])]:local('R49 P04-P08 glazing boundary beam | conceptual',.115,top-.150,(3.805+7.622)/2,.230,.300,7.622-3.805,'liftBeam49',f,'lift-beam')
# Shade resized to suit full bay. Preserve approved east projection, abutment ends.
under49=glass_head49+.100
vs49=[[PX-.0532,under49,PZ+clear_s49],[PX-.0532,under49,PZ+clear_n49],[PX-.6532,under49-.012,PZ+clear_n49],[PX-.6532,under49-.012,PZ+clear_s49]]
vs49 += [[v[0],v[1]+.075,v[2]] for v in vs49]
objects.append(dict(name='R49 Dining full-bay chajja',vertices=vs49,faces=[[0,3,2,1],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],mat='white',floor=0,kind='chajja'))
# New columns are 230 mm visual envelopes; existing P12 is NOT modified.
support49={'L01':(xa49+.115,zs49+.115,.230,.230),'L02':(xa49+.115,zn49-.115,.230,.230),'L03':(xb49-.115,zn49-.115,.230,.230),'P12':(7.600,11.022,.450,.230)}
for f,y in enumerate(levels49):
 upper=levels49[f+1] if f<3 else roof49
 for ident,(x,z,w,dp) in support49.items():
  if ident=='P12' and f<3:continue
  local('R49 '+ident+' lift column | conceptual',x,(y+upper)/2,z,w,upper-y,dp,'liftColumn49',f,'lift-column')
# At GF, 1F, 2F and terrace: rear band spans P12's entire width; other three beams join posts.
beam_schedule49=[]
for f,top in list(enumerate(levels49))+[(3,roof49)]:
 suffix='roof' if top==roof49 else ['ground','first','second','terrace'][f]
 y=top-.150
 local('R49 '+suffix+' rear beam covering P12 | conceptual',(xa49+xb49)/2,y,11.022,xb49-xa49,.300,.230,'liftBeam49',f,'lift-beam')
 for edge,a,b in [('east L01-L02',support49['L01'],support49['L02']),('north L02-L03',support49['L02'],support49['L03']),('west L03-P12',support49['L03'],support49['P12'])]:
  # End-to-end to column centres; rear/north bands provide continuous corner junctions.
  aa=(PX+a[0],PZ+a[1]);bb=(PX+b[0],PZ+b[1])
  seg('R49 '+suffix+' '+edge+' connecting beam | conceptual',aa,bb,top-.300,.300,.230,'liftBeam49',f,'lift-beam')
 beam_schedule49.append({'floor':f,'levelName':suffix,'top':top,'depth':.300,'width':.230,'members':['P12 rear band','L01-L02','L02-L03','L03-P12']})
# Shaft cladding: west/north, existing house wall forms rear. P12 occupies SW re-entrant corner.
# No slabs cross the lift aperture at upper stops.
door_c49=(zs49+zn49)/2
door_s49,door_n49=door_c49-.400,door_c49+.400 # R59: centered 800 x 2100 mm opening
for f,y in enumerate(levels49):
 upper=levels49[f+1] if f<3 else roof49
 h=upper-y
 local('R49 Lift north enclosure', (xa49+xb49)/2,y+h/2,zn49-.025,xb49-xa49,h,.050,'liftGlass49',f,'lift')
 # Outer west face does not cross existing P12: upper stops retain exact column footprint.
 local('R49 Lift west enclosure',xb49-.025,y+h/2,(D+zn49)/2,.050,h,zn49-D,'liftGlass49',f,'lift')
 # East facade panels around a centered 800 mm landing opening.
 for aa,bb in [(D,door_s49),(door_n49,zn49)]:local('R49 Lift east jamb enclosure',xa49+.025,y+h/2,(aa+bb)/2,.050,h,bb-aa,'liftGlass49',f,'lift')
 local('R49 Lift east over-door enclosure',xa49+.025,(y+2.1+upper)/2,(door_s49+door_n49)/2,.05,upper-y-2.1,.800,'liftGlass49',f,'lift')
 for z in [door_s49,door_n49]:local('R49 Lift landing jamb',xa49+.030,y+1.05,z,.080,2.10,.035,'trim',f,'opening')
 for z in [door_s49+.200,door_s49+.600]:local('R49 Lift landing sliding door',xa49+.025,y+1.05,z,.040,2.10,.396,'trim',f,'opening')
 local('R49 Lift landing header',xa49+.025,y+2.125,(door_s49+door_n49)/2,.080,.050,.850,'trim',f,'opening')
 local('R49 Lift call panel',xa49-.020,y+1.1,door_n49+.115,.040,.180,.080,'trim',f,'opening')
 local('R49 Lift threshold',xa49,y-.025,(door_s49+door_n49)/2,.150,.050,.800,'slab',f,'slab')
local('R49 Lift indicative cabin floor',(xa49+xb49)/2,gf49+.015,(D+zn49)/2,xb49-xa49-.280,.030,zn49-D-.280,'floor',0,'lift')
local('R49 Lift overhead cap | indicative',(xa49+xb49)/2,roof49+.050,(zs49+zn49)/2,xb49-xa49,.100,zn49-zs49,'trim',3,'lift')
# Upper balconies: retain source outline as a separate base, widen to 1200 nominal depth.
remove49(lambda o:o['name'].startswith('Front balcony slab') or o['name'] in ['Balcony glass guard • 900 mm','Balcony handrail','Balcony side guard','R48 White balcony fascia','R48 Charcoal balcony soffit'])
# Remove old north terrace parapet/grill only where new route replaces them.
# All of this north edge becomes the arrival strip / shaft rear; other guards stay intact.
remove49(lambda o:o['floor']==3 and o['kind'] in ['terrace-wall','terrace-grill'] and 's' in o and abs(o['p'][2]-(PZ+D+.0016))<.04 and (o['name'].startswith('R28 North ') or o['name'].startswith('R31 North ')))
# R31 guard names vary; explicit footprint filter catches the front line only.
remove49(lambda o:o['floor']==3 and o['kind']=='terrace-grill' and 's' in o and abs(o['p'][2]-(PZ+D+.0016))<.10)
def poly_local49(name,poly,top,f):prism(name,[[PX+x,PZ+z] for x,z in poly],top-.200,.200,'slab',f,'slab')
def guard49(name,a,b,ffl,f):
 seg('R49 '+name+' open glass guard',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),ffl,1.10,.025,'glass',f,'railing')
 seg('R49 '+name+' rail',(PX+a[0],PZ+a[1]),(PX+b[0],PZ+b[1]),ffl+1.10,.040,.040,'trim',f,'railing')
 for x,z in [a,b]:local('R49 '+name+' guard post',x,ffl+.55,z,.035,1.1,.035,'trim',f,'railing')
source49=[(1,5.580,1.061,.610),(2,5.545,.915,.915),(3,5.919,1.067,1.067)]
for f,L,de,dw in source49:
 y=levels49[f]
 poly_local49('R49 '+str(f)+' balcony source-outline slab',[(0,D),(L,D),(L,D+dw),(0,D+de)],y,f)
 poly_local49('R49 '+str(f)+' balcony north widening',[(0,D+de),(L,D+dw),(L,D+1.2),(0,D+1.2)],y,f)
 poly_local49('R49 '+str(f)+' balcony lift connection',[(L,D),(xa49,D),(xa49,D+1.2),(L,D+1.2)],y,f)
 local('R49 '+str(f)+' balcony finish',(xa49)/2,y+.001,D+.600,xa49,.002,1.200,'kota34a' if f==3 else 'floor',f,'floor')
 guard49(str(f)+' balcony north',(0,D+1.2),(xa49,D+1.2),y,f)
 guard49(str(f)+' balcony east return',(0,D),(0,D+1.2),y,f)
 # Rim band supporting slab north edge, cross members tie it to facade and lift rear band.
 local('R49 '+str(f)+' balcony north rim beam | conceptual',xa49/2,y-.150,D+1.100,xa49,.300,.200,'liftBeam49',f,'lift-beam')
 for x in [.520,3.585,xa49-.115]:
  local('R49 '+str(f)+' balcony transverse beam | conceptual',x,y-.150,D+.550,.230,.300,1.100,'liftBeam49',f,'lift-beam')
 # Beam under connection, aligned to shaft rear band and existing facade.
 local('R49 '+str(f)+' balcony rear connection beam | conceptual',(L+xa49)/2,y-.150,11.022,xa49-L,.300,.230,'liftBeam49',f,'lift-beam')
# Ground exterior lift landing and east-descending steps. Existing entrance/gate retained.
landing_w49=.900
local('R49 Ground lift external landing',xa49-landing_w49/2,gf49/2,D+.600,landing_w49,gf49,1.200,'paving',0,'slab')
# Steps occupy rear forecourt south of cars, clear of existing shoe provision by a 20 mm shift north.
step_s49=11.560;step_n49=12.337
for i in range(4):
 h=.15*(4-i)
 local('R49 Ground lift east access step',xa49-.900-.300*(i+.5),h/2,(step_s49+step_n49)/2,.300,h,step_n49-step_s49,'paving',0,'stairs')
# Parked-car conflict is retained as a visibly marked coordination zone pending owner's choice.
prism('R49 Parking/lift overlap review zone',[[PX+xa49,PZ+12.035821],[PX+xb49,PZ+12.035821],[PX+xb49,PZ+zn49],[PX+xa49,PZ+zn49]],.065,.010,'conflict49',0,'coordination')
rev49={'status':'implemented architectural concept','overallReservation':[xb49-xa49,zn49-zs49],'localBounds':[xa49,zs49,xb49,zn49],
 'entry':'east facing, into extended north balcony','doorWidthIndicative':.800,'doorLocalZ':[door_s49,door_n49],'supportPillars':support49,
 'P12':'retained at original coordinates inside southwest corner; 450 x 230 mm projection reduces usable shaft envelope',
 'newPillarCount':3,'visualColumnSize':.230,'beamVisualSize':[.230,.300],'beamSchedule':beam_schedule49,
 'beamStatus':'Conceptual envelopes only: engineering of spans, P12 capacity, connections, foundations, pit and headroom required',
 'sourceBalconies':[{'floor':f,'length':L,'eastDepth':de,'westDepth':dw,'source':'owner image; approximate registration'} for f,L,de,dw in source49],
 'proposedBalconyDepth':1.200,'balconyDepthStatus':'nominal slab depth, not verified clear access width','groundAccessStepWidth':step_n49-step_s49,
 'glazing':{'floor':0,'pillars':['P04','P08'],'zInterval':[clear_s49,clear_n49],'width':clear_n49-clear_s49,'bottom':gf49,'head':glass_head49,'hingedPairRetained':True},
 'oldLiftRemoved':True,'upperFormerEntrancesClosed':[1,2],'terraceFormerEntrance':'matching existing approved terracotta screen',
 'vastuExceptionApproved':True,'vastuApprovalBasis':'Owner accepted west-shifted P12-inclusive northern lift proposal after its traditional Vastu uncertainty was expressly disclosed, then requested framing.',
 'vastuReview':'Approved northern shaft treatment retained. Beams follow this approved footprint; prior east glazing/shading approvals retained. Traditional guidance is not scientifically established effects or universal certification.',
 'parkingStatus':'existing two cars and gate retained pending owner choice; shaft overlaps second-car position and canopy','productFit':'unverified; P12, walls and framing reduce clear equipment space; manufacturer fit and all stops to be verified',
 'registrationStatus':'approximate source crop / model alignment; CAD survey required before construction','removedComponents':removed49}
metadata['liftRevision49']=rev49
metadata['revision']='49-northwest-lift-and-framing'
metadata['diningRevision']['lift'].update(status='removed; superseded by R49 northwest lift')
metadata['diningRevision']['glazing'].update(zInterval=[clear_s49,clear_n49],overallWidth=clear_n49-clear_s49,height=glass_head49-gf49,doorZInterval=[door_a49,door_b49],columnReturn=dining_end_pin)
metadata['loungeFirstFloorRevision']['liftDoor'].update(status='old east opening closed; R49 balcony entry')
metadata['terraceRevision28']['lift'].update(status='removed; superseded by R49')
metadata['diningChajjaRevision47'].update(status='superseded by R49 full-bay shade')
metadata['notes'].insert(0,'Revision 49: old east lift removed; former first/second-floor landing doors filled with masonry; ground P04-P08 dining bay glazed pillar-to-pillar and between conceptual boundary beams. New R58 1780 mm entrance-facing width x 1500 mm depth northwest reservation includes retained P12 at southwest corner with 3 new support pillars. Rear P12 beam and 3 connecting beams at GF/first/second/terrace plus overhead; balcony rim/transverse/connection beams added. East entries meet 1200 mm nominal-depth balcony additions. Owner accepted disclosed northern Vastu uncertainty. Compact lift product fit, P12 capacity, all framing and ground access are unverified. Two-car parking/canopy overlap remains marked pending owner decision. Floor levels, existing room layouts, terrace canopy/solar and stair geometry retained.')

# Owner selected moving bay 2 west while retaining both compact cars.
old_bay49=copy.deepcopy(parking27['bays'][1]);a0,b0,c0,d0=old_bay49['bounds']
new_a49=PX+W+.500;new_b49=new_a49+(c0-a0)
new_n49=front_at(new_b49)-.150;new_s49=new_n49-4.500
old_cx49=(a0+c0)/2;old_cz49=(b0+d0)/2
new_cx49=(new_a49+new_b49)/2;new_cz49=(new_s49+new_n49)/2
dx49,dz49=new_cx49-old_cx49,new_cz49-old_cz49
for o in objects:
 if o['kind']=='parking-vehicle' and 'p' in o and o['p'][0]>9.30:
  o['p'][0]+=dx49;o['p'][2]+=dz49
 elif o['name']=='R27 Parking wheel stop' and o['p'][0]>9.30:o['p'][0]+=dx49;o['p'][2]+=dz49
remove49(lambda o:o['name'].startswith('R27 Parking bay 2 line') or o['name']=='R49 Parking/lift overlap review zone')
for aa,bb in [((new_a49+.025,new_s49),(new_a49+.025,new_n49)),((new_b49-.025,new_s49),(new_b49-.025,new_n49)),((new_a49+.025,new_s49),(new_b49-.025,new_s49))]:seg('R49 Relocated parking bay 2 line',aa,bb,.041,.005,.035,'white',0,'parking')
prism('R49 Relocated bay 2 paving',[[new_a49,new_s49],[new_b49,new_s49],[new_b49,new_n49],[new_a49,new_n49]],.002,.038,'parking27',0,'parking')
parking27['bays'][1].update(bounds=[new_a49,new_s49,new_b49,new_n49],rearGapToHouseNorth=new_s49-(PZ+D),relocation='west of P12 / lift, owner authorized',gateApproach='use existing 5.4 m gate and turn west; swept path to be designed')
# Rebuild north parking canopy with a 100 mm nominal notch around the lift.
remove49(lambda o:o['kind']=='parking-canopy')
roof_b49=new_b49+.120
hole_a49=PX+xa49-.100;hole_b49=PX+xb49+.100;hole_n49=PZ+zn49+.100
canopy_patches49=[('east',roof_a,hole_a49,roof_s),('north of lift',hole_a49,hole_b49,hole_n49),('west',hole_b49,roof_b49,roof_s)]
beam27('R49 Extended front clear-span beam',(roof_a,roof_y(roof_n(roof_a))-.12,roof_n(roof_a)-.08),(roof_b49,roof_y(roof_n(roof_b49))-.12,roof_n(roof_b49)-.08),.14,.24)
for name,aa,bb,ss in canopy_patches49:
 beam27('R49 '+name+' rear/header beam',(aa,roof_y(ss)-.12,ss),(bb,roof_y(ss)-.12,ss),.14,.24)
 nx=max(2,math.ceil((bb-aa)/.65)+1)
 for i in range(nx):
  xx=aa+(bb-aa)*i/(nx-1);nn=roof_n(xx)
  beam27('R49 '+name+' rafter',(xx,roof_y(ss)-.08,ss),(xx,roof_y(nn)-.08,nn),.065,.14)
 # Narrow panels and terracotta finish entirely avoid shaft notch.
 count=math.ceil((bb-aa)/.250)
 for i in range(count):
  ta=aa+(bb-aa)*i/count;tb=aa+(bb-aa)*(i+1)/count;xx=(ta+tb)/2;nn=min(roof_n(ta),roof_n(tb))
  beam27('R49 Parking waterproof substrate',(xx,roof_y(ss),ss),(xx,roof_y(nn),nn),tb-ta-.004,.035,'roof27')
  rows=math.ceil((nn-ss)/.320)
  for j in range(rows):
   sa=ss+(nn-ss)*j/rows;sb=ss+(nn-ss)*(j+1)/rows
   beam27('R49 Parking terracotta finish',(xx,roof_y(sa)+.04,sa),(xx,roof_y(sb)+.04,sb),tb-ta-.004,.040,'parkingClayLight48' if (i+3*j)%7==0 else 'parkingClay48')
for xx,zz in [(veh_a-.10*front_cos,front_at(veh_a-.10*front_cos)-.15),(veh_b+.10*front_cos,front_at(veh_b+.10*front_cos)-.15),(roof_b49,roof_s+.08),(roof_b49,front_at(roof_b49)-.15)]:
 top=roof_y(zz)-.16;box('R49 Parking canopy perimeter post',xx,top/2,zz,.100,top,.100,'trim',0,'parking-canopy')
beam27('R49 Parking canopy gutter',(roof_a,roof_y(roof_n(roof_a))-.03,roof_n(roof_a)-.04),(roof_b49,roof_y(roof_n(roof_b49))-.03,roof_n(roof_b49)-.04),.120,.080,'roof27')
xx=roof_b49;zz=front_at(xx)-.15;box('R49 Parking canopy downpipe',xx-.07,1.4,zz,.055,2.75,.055,'roof27',0,'parking-canopy')
parking27['revision']=49
parking27['canopy'].update(xInterval=[roof_a,roof_b49],shaftNotch={'siteBounds':[hole_a49,roof_s,hole_b49,hole_n49],'nominalGap':.100},patches=canopy_patches49,westExtension='covers relocated car 2; independent posts',status='rebuilt around lift with same north fall and terracotta finish')
parking27['utility'].update(evCycleProvisionStatus='existing apron retained south of shifted bay; north approach and turning use available west forecourt')
parking27['limitations']=['Two 1750 x 4200 mm compact cars retained; body-to-shaft and plot clearance checked.','Bay 2 is west of the existing vehicle gate. Turning swept path, folding gate stacking and driver access require design.','Extended roof and notch headers are conceptual; column bases, spans, shaft clearance, flashing and roof drainage need engineering.','Ground lift east access steps are 777 mm wide; wider/accessible ground approach remains to be designed.']
rev49['parkingStatus']='second bay moved west with owner authorization; two cars retained, gate/pedestrian alignment unchanged; parking canopy extended and notched around shaft'
rev49['parkingMove']={'oldBounds':old_bay49['bounds'],'newBounds':parking27['bays'][1]['bounds'],'carTranslation':[dx49,dz49]}
metadata['notes'][0]=metadata['notes'][0].replace('Two-car parking/canopy overlap remains marked pending owner decision.','Owner authorized moving bay 2 west: both cars retained; parking canopy extended west and notched around lift. Existing gate and pedestrian alignment retained; vehicle swept path and ground access still require design.')
