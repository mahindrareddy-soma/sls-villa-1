"""Landing SW corner meets P06 NE corner; north edge stops at P07 south face."""
objects[:]=[o for o in objects if o.get('role')!='landing-frame']
lx0=landing_x66;lx1=7.595;lz0=3.810;lz1=5.882
srf74=next(p for p in q01_surfaces if p['mark'].startswith('Single landing'))
srf74.update(mark=f'Single landing {(lx1-lx0)*1000:.1f} x 2072 mm',x=[lx0,lx1],z=[lz0,lz1])
land_start74=len(objects)
out=loop71(lx0,lx1,lz0,lz1,0);inn=loop71(lx0,lx1,lz0,lz1,land_w73)
outin=loop71(lx0,lx1,lz0,lz1,land_t73);innout=loop71(lx0,lx1,lz0,lz1,land_w73-land_t73)
prefix='Landing large frame RHS50.8H x101.6W x3 mm'
wallquad71(prefix+' top flange',out,inn,land_top73-.003,land_top73)
wallquad71(prefix+' bottom flange',out,inn,land_under73,land_under73+.003)
wallquad71(prefix+' outer web',out,outin,land_under73+.003,land_top73-.003)
wallquad71(prefix+' inner web',innout,inn,land_under73+.003,land_top73-.003)
for o in objects[land_start74:]:o['role']='landing-frame'
gap74=(lz1-lz0-2*land_w73-6*land_w73)/7;centres74=[]
for j in range(6):
 zz=lz0+land_w73+(j+1)*gap74+(j+.5)*land_w73;centres74.append(zz)
 for band,y,h,d,zoff in [('top flange',land_top73-.0015,.003,.1016,0),('bottom flange',land_under73+.0015,.003,.1016,0),('south web',land_top73-.0254,.0448,.003,-.0493),('north web',land_top73-.0254,.0448,.003,.0493)]:
  local('Q01 Landing internal level rail '+str(j+1)+' RHS50.8x101.6x3 | '+band,(lx0+lx1)/2,.6+y,zz+zoff,lx1-lx0-2*land_w73,h,d,'frame71',0,'q01');objects[-1]['role']='landing-frame'
for j,xx in enumerate([lx0+.0635,lx1-.0635]):
 hollow67('Landing lower-branch short support '+str(j+1),[xx,landing_center67+.0635,lower_cz66],[xx,land_under73,lower_cz66],role='landing-frame')
metadata['groundStair'].update(landingSize=[lx1-lx0,lz1-lz0],surfaces=q01_surfaces)
metadata['stairLandingFrameRevision73'].update(outerX=[lx0,lx1],outerZ=[lz0,lz1],size=[lx1-lx0,lz1-lz0],internalRailCentresZ=centres74,internalRailClearLength=lx1-lx0-2*land_w73,clearGapBetweenRails=gap74,supersededBy=74)
metadata['stairLandingFitRevision74']={'status':'implemented','P07OwnerClarification':'stop at stair-facing south face, no extension beside/inside column','P06NortheastCorner':[7.595,3.810],'landingSouthwestCorner':[lx1,lz0],'landingNorthEdge':lz1,'P07SouthFace':5.882,'columnClearance':'nominal face contact only; no concrete cut or overlap','landingSize':[lx1-lx0,lz1-lz0],'lowerStepLandingNoseOverlap':.935,'limits':'Model corner contact has zero nominal construction allowance. Guard edges, frame connection and lower step transition require detailing.'}
metadata['revision']='74-landing-meets-P06-corner-P07-south-face'
metadata['notes'].insert(0,'Revision74: owner clarified stop landing at P07southface. LandingSWcorner(7.595,3.810) meetsP06NEcorner; northz5.882=P07southface. Landing1134.4x2072mm, wider220mm, southedge65mmnorth, northtrim2mm. Same2x4inchx3mmframe,6internalrails,top+1271.6667mm; westshortsupportmoveswithedge. Lowersteps unchanged,935mmalignednosewidth atlandingentry. Pillars andstairanchors unchanged; no concretecut. No newtraditional Vastu directionexception; fit/guard/junctiondetailsprovisional.')
