"""Retain original landing; add independently selectable metric RHS alternative."""
alt_start76=len(objects)
x0,x1=metadata['stairLandingFrameRevision73']['outerX'];z0,z1=metadata['stairLandingFrameRevision73']['outerZ']
top76=land_top73;under76=top76-.020;w76=.040;t76=.003
out=loop71(x0,x1,z0,z1,0);inn=loop71(x0,x1,z0,z1,w76)
outin=loop71(x0,x1,z0,z1,t76);innout=loop71(x0,x1,z0,z1,w76-t76)
prefix='Alternative landing frame RHS20H x40W x3 mm'
wallquad71(prefix+' top flange',out,inn,top76-t76,top76)
wallquad71(prefix+' bottom flange',out,inn,under76,under76+t76)
wallquad71(prefix+' outer web',out,outin,under76+t76,top76-t76)
wallquad71(prefix+' inner web',innout,inn,under76+t76,top76-t76)
gap76=(z1-z0-8*w76)/7;centres76=[]
for j in range(6):
 zz=z0+w76+(j+1)*gap76+(j+.5)*w76;centres76.append(zz)
 for band,y,h,d,zoff in [('top flange',top76-.0015,.003,.040,0),('bottom flange',under76+.0015,.003,.040,0),('south web',top76-.010,.014,.003,-.0185),('north web',top76-.010,.014,.003,.0185)]:
  local('Q01 Alternative landing internal level rail '+str(j+1)+' RHS20x40x3 | '+band,(x0+x1)/2,.6+y,zz+zoff,x1-x0-2*w76,h,d,'frame71',0,'q01')
# Standoffs retain the same landing-top level over unchanged steel branches.
for j,xx in enumerate([x0+.0635,x1-.0635]):
 hollow67('Alternative landing lower-branch support '+str(j+1),[xx,landing_center67+.0635,lower_cz66],[xx,under76,lower_cz66])
 hollow67('Alternative landing upper-branch standoff '+str(j+1),[xx,land_under73,c2_z66],[xx,under76,c2_z66])
for o in objects[alt_start76:]:o.update(role='landing-frame-alt',landingVariant='metric',defaultVisible=False)
metadata['stairLandingAlternativeRevision76']={'status':'implemented diagram alternative','section':[.020,.040,.003],'outerX':[x0,x1],'outerZ':[z0,z1],'size':[x1-x0,z1-z0],'topGF':top76,'undersideGF':under76,'internalRailCount':6,'internalRailCentresZ':centres76,'internalRailClearLength':x1-x0-.080,'clearGapBetweenRails':gap76,'upperStandoffHeight':.0308,'defaultVariant':'original','roles':{'original':'landing-frame','metric':'landing-frame-alt'},'limits':'Alternative includes indicative bearing standoffs to preserve frame top. Frame spans, loading, fastenings and standoff design require engineering; switch is a diagram comparison only.'}
metadata['revision']='76-switchable-original-and-metric-landing-frames'
metadata['notes'].insert(0,'Revision76 retains original2x4inchx3landing frame unchanged and adds20H x40W x3mmRHS alternative, same914.4x2072footprint/top, sixinternalrails. Alternative has30.8mmupperbearingstandoffs and tallerlowerstubs; originalsteel/steps/posts/anchors retained. Selector displaysonevariant atatime, originaldefault. No newtraditional Vastu direction/location exception identified; alternativecapacity/connectionsprovisional.')
