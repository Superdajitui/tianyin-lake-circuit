"""Local east/north control lines shared by the bell, paving, cameras and lights."""
CX=-15.5
BELL=263.10                   # northward shift of 8.30 m from the old crossing
START=229.30
END=268.94
SOUTH_RAIL=231.58
NORTH_RAIL=268.43
LANDING=BELL+5.10
TOE=LANDING+35*.396
# Through-line of the inside teaching walks, long bridges and their doors.
LOW=25.75
SOUTH_LEVEL=7.31  # Second-floor door sill on both faces of South Hall
PORTICO=4.111     # First-floor landing overlooking the lake
HIGH=82.1
COURTS=((282.35,305.75),(319.45,344.15))


def footways():
    import world as w
    from shapely import LineString,Point
    side=w.roads[2.55]
    across=next(p for p in side if p.distance(Point(-15.79,268.2))<.005)
    # Keep the returns clear of both wings. Connect to the paths either side
    # of the stair and turn across the plaza in front of its first tread.
    side.remove(across)
    side.extend([LineString([(-45.46,268.13),(-44.2,266.27),(-26.97,266.27)]),
                 LineString([(14.59,268.31),(13.16,266.27),(-4.8,266.27)]),
                 LineString([(-27.01,TOE+2.58),(-4.8,TOE+2.58)])])
    centre=w.roads[2.8]
    i=next(i for i,p in enumerate(centre) if p.distance(Point(-15.79,268.2))<.005)
    centre[i]=LineString([(-15.56,296.51),(CX,TOE)])

