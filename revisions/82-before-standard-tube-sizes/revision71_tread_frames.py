"""Open rectangular RHS tread frames, independently hideable in isolated diagram."""
frame_w71=.1016;frame_h71=.0508;frame_t71=.003
materials['frame71']=[.42,.50,.57,1]
# Lower only support-pipe upper cut, so frame top keeps intended step elevation.
for o in objects:
 if o['kind']=='q01' and o.get('role')=='tread-support':
  for v in o['vertices'][4:]:v[1]-=frame_h71
  assert max(v[1] for v in o['vertices'][:4])<min(v[1] for v in o['vertices'][4:])
for p in cut_pipes67:
 p['frameTopGF']=p['topGF'];p['topGF']-=frame_h71
frames71=[]
def loop71(x0,x1,z0,z1,offset):return [(x0+offset,z0+offset),(x1-offset,z0+offset),(x1-offset,z1-offset),(x0+offset,z1-offset)]
def wallquad71(name,a,b,y0,y1):
 for i in range(4):
  j=(i+1)%4
  poly=[a[i],a[j],b[j],b[i]]
  v=[[x,y0,z] for x,z in poly]+[[x,y1,z] for x,z in poly]
  mesh67(name+' | rail '+str(i+1),v,'frame71','tread-frame')
for surface in q01_surfaces:
 if not surface['mark'].startswith(('Lower tread','Upper tread')):continue
 x0,x1=surface['x'];z0,z1=surface['z'];top=surface['rise']*q_riser
 out=loop71(x0,x1,z0,z1,0);inn=loop71(x0,x1,z0,z1,frame_w71)
 out_wall_in=loop71(x0,x1,z0,z1,frame_t71);inn_wall_out=loop71(x0,x1,z0,z1,frame_w71-frame_t71)
 prefix='Tread frame rise '+str(surface['rise'])+' RHS 50.8H x 101.6W x 3 mm'
 wallquad71(prefix+' top flange',out,inn,top-frame_t71,top)
 wallquad71(prefix+' bottom flange',out,inn,top-frame_h71,top-frame_h71+frame_t71)
 wallquad71(prefix+' outer web',out,out_wall_in,top-frame_h71+frame_t71,top-frame_t71)
 wallquad71(prefix+' inner web',inn_wall_out,inn,top-frame_h71+frame_t71,top-frame_t71)
 frames71.append({'rise':surface['rise'],'outerX':[x0,x1],'outerZ':[z0,z1],'topGF':top,'undersideGF':top-frame_h71,'RHSheightWidthThickness':[frame_h71,frame_w71,frame_t71],'innerOpening':[x1-x0-2*frame_w71,z1-z0-2*frame_w71]})
metadata['stairTreadFrameRevision71']={'status':'implemented','section':[.0508,.1016,.003],'orientation':'2 inch vertical; 4 inch horizontal across each rail','frames':frames71,'count':len(frames71),'supportAdjustment':'RHS support-pipe tops trimmed 50.8 mm, keeping frame tops at existing step reference elevations','diagramToggle':'treadFrames; visibility only, not a demountable connection design','limits':'Frame joints, frame-to-support fastening/welds, load capacity and final walking finish need detailing. No boards/deck added.'}
metadata['revision']='71-open-RHS-tread-frames'
metadata['notes'].insert(0,'Revision71:16 open steel tread frames, RHS2x4inchx3mmwalls.2inch50.8mmvertical,4inch101.6mmhorizontalrailwidth. Mitered perimeter ring with explicit hollow top/bottom flanges and webs. Tread support upper cuts shortened50.8mm so frame tops retain18reference riser levels. Independent diagramtoggle hides/shows allframes; no wood/deck or mechanically removable fastening inferred. C1/CU/CP, anchors and othergeometry retained. Same traditional stairzone/directions; no new Vastu exception identified.')
