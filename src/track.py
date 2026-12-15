# SPDX-License-Identifier: GPL-3.0-or-later
# Oxford High Open contributors
from crossing import *
from grade import point
# Position and gaze offsets in metres along the road. No flat projection surfaces.
def camera_track(s,co,first=337,last=14737):
 data=bpy.data.cameras.new('Promenade • 23 mm')
 data.lens=22.5;data.clip_start=.06;data.clip_end=1300
 ob=bpy.data.objects.new('15  |  Westbound   •   continuous',data);co.objects.link(ob)
 ob.rotation_mode='QUATERNION'
 s.timeline_markers.new('15   /   Westbound',frame=first).camera=ob
 s.frame_end=last
 # s, eye cross-track offset, gaze ahead, target offset, target height
 keys=[(-83,-.5,113,1.5,13),(-65,-1.4,101,4,13),(-43,-3.67,93,4.6,13.9),(-18,-3.9,66,4.75,14.38),(1,-3.75,52,4.3,12.66),(15,-3.53,38,5.18,11.42),(29,-3.46,30,4.51,10.14),(41,-3.21,25,4.67,7),(51,-2.98,32,5.65,5.11),(70,-3.5,26,5.2,4.68),(82,-3.2,21,4.42,4.15),(94,-3.43,26,3.5,3.67),(106,-3.02,49,.98,4.56),(123,-1.99,46,.34,5.1),(137,-1.54,52,-1.05,5.3),(154,-2.71,46,.56,4.7),(173,-2.52,36,3.11,4.46),(187,-2.88,32,4.9,4.45),(198,-2.82,34,3.55,4.63),(215,-2.46,32,1.12,4.18),(237,-2.68,45,.5,5.37)]
 keys.extend([(265,-2,42,1,6),(304,-2,41,2,5),(333,-2.3,34,6,6.4),(347,-3,23,9,8.12),(357,-3.6,15,11.6,8.94),(364,-3.6,13,12,8.92),(374,-2.6,22,5,7.3),(383,-.21,24,-2,6.5),(393,2.25,27,-9,8.3),(405,3.57,17,-12,9.2),(413,3.4,15,-11.7,9.1),(423,2.41,24,-6,6.8),(436,1,38,3,6),(464,-1,31,5,7),(493,-2,34,6,7),(516,-2,37,6,10),(543,-2,32,7,10),(568,-1,37,2,6),(600,-1,38,-2,6),(667,-2,40,2,6),(727,-2,42,0,6),(780,-2,57,0,9),(824,-1,42,0,10),(840,-1,25,-3,11.5)])
 # Look across the carriageway into the two school wings, then towards
 # the south porch of St Mary's, the bay windows and the market entrances.
 keys=[k for k in keys if k[0]<237]+[
  (237,.21,40,-3,6),(253,1.68,31,-6.73,6.86),(268,2.79,22,-10,7.2),
  (275,2.97,20,-10.9,7.05),(288,1.62,26,-7.8,6.7),(304,-1.16,39,.16,5.48)
 ]+[k for k in keys if 304<k[0]<493]+[
  (493,-2,37,6,8.5),(511,-2.6,37,7.3,12.1),(528,-3.13,31,8.6,11.1),
  (545,-3.29,21,9.1,7.01),(558,-3.2,19,9.4,6.76),(573,-2.56,28,7.73,8.34),
  (590,-3.1,23,9.76,7.98),(603,-3.4,18,10.22,7.27),(617,-2.81,27,7.1,6.05),
  (637,-2.12,35,4.22,7.63),(656,-2.86,31,8.66,11.11),(673,-3.37,24,10.08,9.42),
  (685,-3.31,26,9.44,7.97),(702,-2.45,33,5.72,5.65),(722,-2.7,27,7.54,5.93),
  (738,-3.21,19,8.16,5.66),(754,-3.27,17.32,9.23,5.19),(767,-3.19,20,10,5.48),
  (782,-2.66,29,6.86,6.38),(801,-1.67,41,.42,9.82),(824,-1,42,0,10),(840,-1,25,-3,11.5)]
 samples=smooth(keys,10)
 def look(t):
  p=street(t[0],t[1],1.724+.011*sin(.35*t[0]))
  q=street(t[0]+t[2],t[3],t[4])
  return V(point(p)),V(point(q))
 pq=[look(t) for t in samples];prev=None
 for i,t in enumerate(samples):
  f=first+round((t[0]+83)/923*(last-first));p,q=pq[i]
  arr=pq[max(0,i-3):i+4]
  tar=sum((b for a,b in arr),V((0,0,0)))/len(arr) if 2<i<len(samples)-3 else q
  ob.location=p
  rot=(tar-p).to_track_quat('-Z','Y')
  if prev is not None and rot.dot(prev)<0:rot.negate()
  prev=rot;ob.rotation_quaternion=rot
  ob.keyframe_insert(data_path='location',frame=f)
  ob.keyframe_insert(data_path='rotation_quaternion',frame=f)
 s.frame_set(1);return ob
