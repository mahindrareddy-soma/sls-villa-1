"""Owner steel-only stair intent; connections illustrative, not fabrication release."""
objects[:]=[o for o in objects if o['kind']!='q01']
materials.update(steel67=[.16,.23,.29,1],pipe67=[.35,.47,.56,1],plate67=[.62,.38,.20,1],bolt67=[.76,.79,.81,1],weld67=[.84,.52,.20,1],concrete67=[.67,.70,.71,.55])
faces67=[[0,3,2,1],[4,5,6,7],[0,4,7,3],[1,2,6,5],[0,1,5,4],[3,7,6,2]]
def mesh67(name,v,mat,role):
 objects.append(dict(name='Q01 '+name,vertices=[[PX+x,.6+y,PZ+z] for x,y,z in v],faces=faces67,mat=mat,floor=0,kind='q01',role=role))
def add67(a,b):return [a[i]+b[i] for i in range(3)]
def sub67(a,b):return [a[i]-b[i] for i in range(3)]
def mul67(a,t):return [x*t for x in a]
def dot67(a,b):return sum(x*y for x,y in zip(a,b))
def unit67(a):return mul67(a,1/math.sqrt(dot67(a,a)))
def cross67(a,b):return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def hollow67(name,a,b,size=.127,t=.006,nA=None,nB=None,role='steel'):
 u=unit67(sub67(b,a));v=unit67(cross67([0,0,1],u)) if abs(u[2])<.99 else [1,0,0];w=unit67(cross67(u,v));nA=nA or u;nB=nB or u
 bands=[(-size/2,size/2,-size/2,-size/2+t),(-size/2,size/2,size/2-t,size/2),(-size/2,-size/2+t,-size/2+t,size/2-t),(size/2-t,size/2,-size/2+t,size/2-t)]
 for i,(v0,v1,w0,w1) in enumerate(bands):
  verts=[]
  for end,n in [(a,nA),(b,nB)]:
   for vv,ww in [(v0,w0),(v1,w0),(v1,w1),(v0,w1)]:
    off=add67(mul67(v,vv),mul67(w,ww));off=add67(off,mul67(u,-dot67(off,n)/dot67(u,n)));verts.append(add67(end,off))
  mesh67(name+' | wall '+str(i+1)+' | '+str(size*1000)+' x '+str(size*1000)+' x '+str(t*1000)+' mm',verts,'steel67',role)
# Landing support beam on straight line contained within both pillar footprints.
beam_x67=7.710;beam_s67=3.810;beam_n67=5.882;post_z67=(beam_s67+beam_n67)/2
landing_center67=landing63-.210-(.127/2)*math.sqrt(1+(q_riser/going66)**2)
down_slope67=q_riser/going66
lower_A67=[start66,landing_center67-down_slope67*(landing_x66-start66),lower_cz66]
lower_J67=[landing_x66,landing_center67,lower_cz66]
lower_B67=[beam_x67,landing_center67,lower_cz66]
upper_J67=[landing_x66,landing_center67,c2_z66]
anchor_face67=3.425+.115;plate_front67=anchor_face67+.012
upper_A67=[plate_front67,3.030,c2_z66]
up_slope67=(upper_A67[1]-landing_center67)/(landing_x66-plate_front67)
nd67=unit67(add67(unit67(sub67(lower_J67,lower_A67)),[1,0,0]));nu67=unit67(add67(unit67(sub67(upper_A67,upper_J67)),[-1,0,0]))
hollow67('S1 lower sloping stringer',lower_A67,lower_J67,nB=nd67)
hollow67('L1 lower 90-degree landing branch',lower_J67,lower_B67,nA=nd67)
hollow67('S2 upper sloping stringer',upper_J67,upper_A67,nA=nu67,nB=[1,0,0])
hollow67('L2 upper 90-degree landing branch',upper_J67,[beam_x67,landing_center67,c2_z66],nA=nu67)
hollow67('LB P06-P07 landing iron beam',[beam_x67,landing_center67,beam_s67],[beam_x67,landing_center67,beam_n67])
# Posts bear below respective steel members; C2/C3 replaced by CP.
c1_top67=lower_A67[1]+down_slope67*(c1_x66-start66)-(.127/2)*math.sqrt(1+down_slope67**2)
base67=-.1524+.012
hollow67('C1 steel post',[c1_x66,base67,lower_cz66],[c1_x66,c1_top67,lower_cz66],nB=[-down_slope67,1,0],role='post')
hollow67('CP central steel post',[beam_x67,base67,post_z67],[beam_x67,landing_center67-.0635,post_z67],role='post')
# Cut vertical rectangular hollow tread supports: 6 in along run, 4 in across.
cut_pipes67=[]
for surf in q01_surfaces:
 if not surf['mark'].startswith(('Lower tread','Upper tread')):continue
 x=sum(surf['x'])/2;z=sum(surf['z'])/2;top=surf['rise']*q_riser
 lower=surf['mark'].startswith('Lower');slope=down_slope67 if lower else -up_slope67
 center=lower_A67[1]+down_slope67*(x-start66) if lower else landing_center67+up_slope67*(landing_x66-x)
 base=center+.0635*math.sqrt(1+slope*slope)
 a=.1524/2;b=.1016/2;t=.004
 bands=[(-a,a,-b,-b+t),(-a,a,b-t,b),(-a,-a+t,-b+t,b-t),(a-t,a,-b+t,b-t)]
 for i,(x0,x1,z0,z1) in enumerate(bands):
  v=[[x+xx,base+slope*xx,z+zz] for xx,zz in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]+[[x+xx,top,z+zz] for xx,zz in [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]]
  assert all(p[1]<top for p in v[:4]),surf['mark']
  mesh67(surf['mark']+' RHS support | 101.6 x 152.4 x 4 mm | wall '+str(i+1),v,'pipe67','tread-support')
 cut_pipes67.append({'rise':surf['rise'],'centreLocalXZ':[x,z],'topGF':top,'bottomAtCentreGF':base,'cutAngleDegrees':math.degrees(math.atan(abs(slope))),'outerAcrossAlong':[.1016,.1524],'wallThickness':t})
# Context: retained concrete P06/P07 are shown by extractor, not duplicated here.
local('Q01 A2 upper RC anchor beam | indicative 230 x 300 mm, verify actual beam',3.425,3.720,c2_z66,.230,.300,1.250,'concrete67',0,'q01');objects[-1]['role']='concrete'
local('B5 P06-P07 west plinth support | location owner intent; section/datum provisional',beam_x67,.2976,post_z67,.230,.300,beam_n67-beam_s67,'plinth66',0,'stair-plinth')
# Actual plate holes are cut as rings in each quadrant; bolt sizes provisional.
anchor_count67=0
plate_records67=[]
def frame67(axis):
 if axis=='y':return [1,0,0],[0,0,1],[0,1,0]
 if axis=='z':return [1,0,0],[0,1,0],[0,0,1]
 return [0,0,1],[0,1,0],[1,0,0]
def transform67(c,e,f,n,u,v,w):return add67(c,add67(mul67(e,u),add67(mul67(f,v),mul67(n,w))))
def prism_round67(name,c,axis,r,L,mat,role='anchor',sides=12):
 e,f,n=frame67(axis);v=[]
 for h in [-L/2,L/2]:
  for i in range(sides):v.append(transform67(c,e,f,n,r*math.cos(2*math.pi*i/sides),r*math.sin(2*math.pi*i/sides),h))
 fs=[list(range(sides-1,-1,-1)),list(range(sides,2*sides))]+[[i,(i+1)%sides,(i+1)%sides+sides,i+sides] for i in range(sides)]
 objects.append(dict(name='Q01 '+name,vertices=[[PX+x,.6+y,PZ+z] for x,y,z in v],faces=fs,mat=mat,floor=0,kind='q01',role=role))
def plate67(name,c,axis,width,height,pitch_u,pitch_v,outward=1):
 global anchor_count67
 e,f,n=frame67(axis);t=.012;r=.009
 # Partition rectangle at u/v zero; each cell has a circular through-hole.
 for u0,u1 in [(-width/2,0),(0,width/2)]:
  for v0,v1 in [(-height/2,0),(0,height/2)]:
   hu=math.copysign(pitch_u/2,(u0+u1)/2);hv=math.copysign(pitch_v/2,(v0+v1)/2)
   verts=[]
   for h in [-t/2,t/2]:
    for inner in [False,True]:
     for i in range(16):
      a=2*math.pi*i/16;du,dv=math.cos(a),math.sin(a)
      rr=r if inner else min((u1-hu)/du if du>1e-8 else (u0-hu)/du if du<-1e-8 else 1e6,(v1-hv)/dv if dv>1e-8 else (v0-hv)/dv if dv<-1e-8 else 1e6)
      verts.append(transform67(c,e,f,n,hu+rr*du,hv+rr*dv,h))
   fs=[]
   for i in range(16):
    j=(i+1)%16;fs += [[i,j,j+16,i+16],[i+32,i+48,j+48,j+32],[i,i+32,j+32,j],[i+16,j+16,j+48,i+48]]
   objects.append(dict(name='Q01 '+name+' perforated plate quadrant | 12 mm provisional',vertices=[[PX+x,.6+y,PZ+z] for x,y,z in verts],faces=fs,mat='plate67',floor=0,kind='q01',role='anchor'))
   hole=transform67(c,e,f,n,hu,hv,0)
   shank=add67(hole,mul67(n,-outward*.058));prism_round67(name+' anchor M16 shank | provisional embedment',shank,axis,.008,.160,'bolt67')
   nut=add67(hole,mul67(n,outward*.022));prism_round67(name+' anchor M16 nut | provisional',nut,axis,.014,.013,'bolt67',sides=6)
   washer=add67(hole,mul67(n,outward*.011));prism_round67(name+' anchor washer | provisional',washer,axis,.018,.004,'bolt67')
   anchor_count67+=1
 plate_records67.append({'name':name,'centreGF':c,'axis':axis,'size':[width,height,t],'anchors':4,'boltIllustration':'M16/160 mm shank; design not specified by owner'})
plate67('C1 base anchor',[c1_x66,-.1464,lower_cz66],'y',.250,.250,.180,.180)
plate67('CP base anchor',[beam_x67,-.1464,post_z67],'y',.220,.260,.160,.180)
plate67('P06 iron-beam end anchor',[beam_x67,landing_center67,beam_s67+.006],'z',.200,.240,.145,.160,1)
plate67('P07 iron-beam end anchor',[beam_x67,landing_center67,beam_n67-.006],'z',.200,.240,.145,.160,-1)
plate67('A2 upper stringer RC anchor',[anchor_face67+.006,3.070,c2_z66],'x',.210,.260,.150,.160,1)
# Small visible weld seam references at the two mitres and upper end plate.
for name,x,y,z,axis in [('Lower miter',landing_x66,landing_center67,lower_cz66,'z'),('Upper miter',landing_x66,landing_center67,c2_z66,'z'),('Upper plate weld',plate_front67,3.030,c2_z66,'x')]:
 local('Q01 '+name+' | weld seam reference, weld specification pending',x,.6+y,z,.009 if axis=='x' else .009,.140,.140 if axis=='x' else .140,'weld67',0,'q01');objects[-1]['role']='steel'
metadata['groundStair'].update(posts=2,postIds=['C1','CP'],status='Steel-only owner arrangement; no finished tread or landing deck; connections illustrative')
metadata['groundStair']['guestWallPost']['status']='removed by R67 owner confirmation; central post replaces C2/C3'
metadata['stairSteelRevision67']={'status':'implemented steel-only representation','mainSHS':[.127,.127,.006],'treadRHS':[.1016,.1524,.004],'beamLineLocalX':beam_x67,'beamBetweenInnerFacesZ':[beam_s67,beam_n67],'beamCentreGF':landing_center67,'centralPostXZ':[beam_x67,post_z67],'C1PostXZ':[c1_x66,lower_cz66],'postsRemoved':['C2','C3'],'landingBranches':'both perpendicular to P06-P07 beam; miter planes shared with sloping stringers','lowerCutAngleDegrees':math.degrees(math.atan(down_slope67)),'upperCutAngleDegrees':math.degrees(math.atan(up_slope67)),'treadSupports':cut_pipes67,'anchorGroups':plate_records67,'anchorCount':anchor_count67,'steelOnly':True,'contextPillars':['P06','P07'],'upperBeam':'230 x300 x1250 mm illustrative RC anchor-beam envelope at FF level; verify existing beam','provisionalConnectionItems':['12 mm plates','M16 anchors/160 mm shanks','hole pattern','weld-seam envelopes','plinth beam sections/elevations'],'limits':'Member sizes are owner intent, not verified capacities. Engineer must specify loads, stability, mitre welds, local reinforcement, anchor system/embedment/edge distances and concrete/plinth capacity. No finished walking surfaces are modeled.'}
metadata['revision']='67-steel-only-stair-with-anchor-details'
metadata['notes'].insert(0,'Revision 67 replaces prior timber tread surfaces and illustrative heavy stringers with owner SHS127x127x6 beam/post/stringers and RHS101.6x152.4x4 cut tread-support pipes. Beam straight x7.710 between P06/P07 inner faces; CP at clear-span centre z4.846 replaces C2/C3; C1 retained on measured plinth axis. Landing branches perpendicular, shared miter cuts into lower/upper slopes. 16 hollow cut tread supports, horizontal tops/sloping bottoms; no wood/deck. P06/P07 end plates, C1/CP bases and upper RC-beam anchored plate have 4 illustrative bolts each. Existing rise/going/footprint design references retained. Plate/anchor/weld/concrete envelope details provisional. Traditional stair zone/directions unchanged, no new Vastu exception identified.')
