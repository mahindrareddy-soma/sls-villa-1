"""Narrow landing to three feet; distribute released run over both flights."""
srf74['mark']='Single landing 914.4 x 2072 mm'
metadata['stairLandingFitRevision74'].update(landingSize=[.9144,2.072],supersededBy=75)
metadata['stairLandingFrameRevision73']['supersededBy']=75
metadata['groundStair'].update(landingSize=[.9144,2.072],lowerGoingMetres=going66,upperGoingMetres=upper_going66)
metadata['stairLandingResizeRevision75']={'status':'implemented','landingSize':[.9144,2.072],'releasedRunPerFlight':.220,'lowerTreadCount':6,'upperTreadCount':10,'lowerGoing':going66,'upperGoing':upper_going66,'lowerIncreasePerStep':.220/6,'upperIncreasePerStep':.220/10,'stepWidth':1.0,'riser':q_riser,'landingEastEdge':landing_x66,'fixedDatums':['first step start','upper arrival','P06 northeast corner','P07 south face'],'limits':'Frame fit, altered cut angles, steel connections, bearing and guarding require detailing.'}
metadata['revision']='75-three-foot-landing-redistributed-step-goings'
metadata['notes'].insert(0,'Revision 75: landing 914.4 x 2072 mm (3 ft wide), P06 northeast corner and P07 south-face fit retained. East edge moves 220 mm west. Six lower goings 318.156 mm and ten upper goings 302 mm. All step frames 1000 mm wide with two middle rails; 18 x181.6667 mm rises unchanged. Stringers, cut supports and post heads regenerated to follow new slopes; same sections, anchor locations and diagram toggles. No new traditional Vastu direction/location exception identified.')
