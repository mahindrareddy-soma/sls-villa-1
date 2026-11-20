"""R51: straight west beam over aligned L03/P12 outer faces; supports retained."""
west_x51=metadata['liftRevision49']['supportPillars']['L03'][0]
p12_z51=metadata['liftRevision49']['supportPillars']['P12'][1]
l03_z51=metadata['liftRevision49']['supportPillars']['L03'][1]
changed51=[]
for o in objects:
 if o['kind']!='lift-beam' or 'west L03-P12 connecting beam' not in o['name']:continue
 o['p'][0]=PX+west_x51;o['p'][2]=PZ+(p12_z51+l03_z51)/2
 o['s']=[.230,.300,l03_z51-p12_z51];o['rot']=0;o.pop('quat',None)
 changed51.append({'name':o['name'],'floor':o['floor'],'beamTop':o['p'][1]+o['s'][1]/2})
assert len(changed51)==5
metadata['liftRevision51']={'status':'implemented','member':'L03-P12 west connecting beam','localCentreX':west_x51,'westFaceX':west_x51+.115,'localZInterval':[p12_z51,l03_z51],
 'beamVisualSize':[.230,.300],'changedBands':changed51,'pillarsRetained':['L01','L02','L03','P12'],'alignment':'straight north-south beam on common west edge; bears within P12 footprint rather than joining offset pillar centrelines',
 'vastuReview':'Aligned within the approved lift footprint; no new traditional Vastu exception identified. Prior northern lift approval retained.',
 'engineering':'Member sizes remain conceptual; reinforcement, bearing, connections and P12 capacity require structural design.'}
metadata['revision']='51-straight-l03-p12-beam'
metadata['notes'].insert(0,'Revision 51: removed slanted centre-to-centre alignment of L03-P12 members at ground/first/second/terrace and overhead. Replaced with straight north-south beams at local x=7.710 m, west face x=7.825 m, bearing within the retained P12 footprint. All pillars and other framing retained; full north balcony rim beam remains absent. Conceptual 230 x 300 mm representation; structural bearing/connections require design. Approved lift Vastu treatment retained; no new exception identified.')
