"""Remove the owner-selected CU assembly and ground living/stair partition."""
removed86 = [o for o in objects if o['name'].startswith('Q01 CU ') or o['name'] == 'Living south stair partition']
assert len(removed86) == 21, len(removed86)
objects[:] = [o for o in objects if o not in removed86]
metadata['groundStair'].update(posts=2, postIds=['C1', 'CP'])
steel86 = metadata['stairSteelRevision67']
steel86.pop('CUPostXZ', None)
steel86['postsRemoved'] = ['C2', 'C3', 'CU']
steel86['anchorGroups'] = [p for p in steel86['anchorGroups'] if not p['name'].startswith('CU ')]
steel86['anchorCount'] = sum(p['anchors'] for p in steel86['anchorGroups'])
metadata['stairUpperSupportRevision69']['status'] = 'removed by owner in revision 86; historical dimensions only'
metadata['removalRevision86'] = {
 'removedObjects': [o['name'] for o in removed86],
 'CU': 'Post, base plate quadrants and four sets of anchors/nuts/washers removed',
 'partition': 'Ground-floor Living south stair partition removed',
 'vastuReview': 'Existing west stair location, ascent/turn and room uses retained; no new traditional directional exception identified. Traditional guidance is not scientific validation.',
 'engineering': 'CU removal changes upper-stringer support; revised span, load path, connections and guarding require structural design.'
}
metadata['revision'] = '86-CU-post-and-living-south-stair-partition-removed'
metadata['notes'].insert(0, 'Revision 86: removed CU upper-flight steel post with its base plate and four anchor sets, and the Living south stair partition. C1/CP, all remaining stair members and other geometry retained. No new traditional Vastu directional exception identified. Revised upper-stringer support requires engineering.')
