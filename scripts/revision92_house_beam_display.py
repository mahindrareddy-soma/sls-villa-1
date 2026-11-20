"""The house-face beam is a single member, not an extra green connection."""
reclassified92=[]
materials['steel92_housebeam']=[.90,.42,.12,1]
for o in objects:
 if o.get('liftSteelRevision90') and 'P11–P12 trial steel house-face beam' in o['name']:
  o.update(role='house',displayRole90='house',mat='steel92_housebeam',note='Single proposed P11–P12 steel house-face beam; not an additional overlapping lift connection. Structural design TBD.');reclassified92.append(o['name'])
assert len(reclassified92)==4
metadata['houseBeamDisplayRevision92']={'status':'corrected','members':reclassified92,'explanation':'Green beam was the P11–P12 proposed steel house-face member itself; one per floor, not two. Now orange with attached house context. Source slab display remains separate.','structuralStatus':'Proposed steel member, not evidence of an existing RCC beam; site/as-built beam survey needed.','S4':'Main model retains independent S4. Separate conditional P12-reuse concept prepared; capacity not verified.'}
metadata['revision']='92-single-P11-P12-house-beam-display-corrected'
metadata['notes'].insert(0,'Revision92: corrected display classification of single proposed P11–P12 beam at each stop from green connection to orange attached-house context. No second beam on this line found; no member deleted or geometry changed. Proposed steel house beam must not be mistaken for an as-built RCC beam. Independent S4 retained in main model; separate P12-reuse concept is conditional on existing RCC/foundation capacity and engineered joints/overhead extension. No directional or footprint change; prior Vastu approvals preserved.')
