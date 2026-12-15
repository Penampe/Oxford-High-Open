# SPDX-License-Identifier: GPL-3.0-or-later
"""Site controls recalculated from the supplied OSM snapshot.

The numbers identifying ways and derived geographic coordinates in this module
are ODbL 1.0 data © OpenStreetMap contributors. See data/README.md.
"""
from math import atan2, cos, degrees, dist, radians, sin
from survey import ways, bbox

def at(way, index):
    return ways[way][0][index]

def direction(a,b):
    return atan2(b[1]-a[1], b[0]-a[0])

def centre(way):
    return tuple((hi+lo)*.5 for lo,hi in bbox(ways[way][0]))

def bearing(way, first, last, quantum=1):
    raw = degrees(direction(at(way,first),at(way,last)))
    return radians(quantum*round(raw/quantum))

# West abutment to the Plain. Fit the parapets to the end-to-end axis.
BRIDGE = at(39380970,0)
EAST = at(39380970,-1)
BRIDGE_YAW = direction(BRIDGE,EAST)
LENGTH = dist(BRIDGE,EAST)
# Clip the tower's small polygonal buttresses by using an envelope midpoint.
# Snap the datum of the entire adjoining range to the nearest five degrees.
TOWER = (*centre(77881357), .14)
RANGE_YAW = bearing(77881357,18,17,5)
# A through-path node sets the centre of the gate, the long face its yaw.
DANBY = (*at(992042274,1), .10)
GARDEN_YAW = bearing(112185735,1,4)

def garden_local(p):
    x,y = p[0]-DANBY[0],p[1]-DANBY[1]
    return (cos(GARDEN_YAW)*x+sin(GARDEN_YAW)*y,
            -sin(GARDEN_YAW)*x+cos(GARDEN_YAW)*y)

def enclosure():
    west = [garden_local(p) for p in ways[1214845456][0]]
    east = [garden_local(p) for p in ways[84202171][0]]
    # Gate centres on the actual way. Opening widths are design choices.
    return (west[-1],tuple((a+b)*.5 for a,b in zip(west[1],west[2])),
            west[0],east[4],east[2],east[1],east[0])

ROAD_WAYS = (394438023,651722051,2987960,8125931,27895984,977420095,
             8117964,2987999,1160879673,1160879772,2988061,753492487)

def road_nodes():
    points = [BRIDGE]
    for way in ROAD_WAYS:
        vertices = ways[way][0]
        if dist(points[-1],vertices[-1]) < dist(points[-1],vertices[0]):
            vertices = vertices[::-1]
        if dist(vertices[0],points[-1]) > .01:
            raise ValueError(f'Road is discontinuous before {way}')
        points.extend(vertices[1:])
    return points

def controls():
    return dict(bridge=dict(way=39380970,from_xy=BRIDGE,to_xy=EAST,
                            distance=LENGTH,heading_deg=degrees(BRIDGE_YAW)),
                road_ways=ROAD_WAYS,road_nodes=road_nodes(),
                magdalen=dict(way=77881357,centre=TOWER[:2],heading_deg=degrees(RANGE_YAW)),
                danby=dict(ways=[992042274,112185735],centre=DANBY[:2],heading_deg=degrees(GARDEN_YAW)),
                garden=dict(ways=[1214845456,1214845457,84202171],local_axes=enclosure()),
                banks=[176982921,849784498,176768213,46671729,95658269],
                market_doors=[dict(way=i,xy=at(i,0)) for i in (126102203,126102208,126102211,115215160)])
