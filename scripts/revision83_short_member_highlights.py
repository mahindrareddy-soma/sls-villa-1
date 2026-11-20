"""Four short SHS member groups, color overlay only; geometry unchanged."""
highlights83=[('Alternative landing upper-branch standoff','highlight83Purple',[.576,.2,.918,1],'30 mm upper standoffs',2),('Upper landing raised-branch vertical link','highlight83Blue',[.008,.518,.78,1],'169.47 mm vertical link',1),('Alternative landing lower-branch support','highlight83Orange',[.961,.62,.043,1],'199.47 mm lower support stubs',2),('C1 steel post','highlight83Green',[.086,.639,.29,1],'C1 post, 466.29 mm longest edge',1)]
for prefix,mat,col,label,count in highlights83:
 materials[mat]=col
 hit=[o for o in objects if o['name'].startswith('Q01 '+prefix)]
 assert len(hit)==4*count
 for o in hit:o.update(baseMat=o['mat'],mat=mat,highlightGroup=label)
metadata['stairShortMemberHighlightsRevision83']={'groups':[{'name':label,'material':mat,'count':count} for _,mat,_,label,count in highlights83],'scope':'color visualization only, four groups/six physical pieces','defaultLandingVariant':'metric','geometryUnchanged':True}
metadata['revision']='83-four-short-SHS-member-groups-highlighted'
