"""Use the latest R84 stair assembly as the villa's default presentation/export."""
metadata['stairLandingAlternativeRevision76']['defaultVariant']='metric'
for o in objects:
 if o.get('role') in ['landing-frame','landing-frame-alt']:
  o['defaultVisible']=o['role']=='landing-frame-alt'
metadata['stairIntegrationRevision85']={
 'sourceRevision':84,
 'defaultLandingVariant':'metric',
 'export':'GLB default scene uses the metric landing; original option retained as uninstantiated nodes and in the interactive viewer',
 'geometryUnchanged':True,
 'vastuReview':'Existing location, westward ascent and clockwise turn retained; no new traditional directional exception identified.'
}
metadata['revision']='85-latest-R84-stairs-integrated-default-metric-landing'
metadata['notes'].insert(0,'Revision 85: latest R84 steel stairs selected for villa presentation and default GLB scene: 18 risers, 914.4 x 2072 mm metric RHS20x40x3 landing, RHS100x150x4 lower stubs. Original landing remains available in viewer. R84 geometry and all other villa objects retained. No new traditional Vastu exception; engineering limitations remain.')
