"""
This file sets up request and response types for the API calls.
This is to ensure that each query correctly passes data to the frontend
"""

from pydantic import BaseModel



"""
One of the most important parts of our project is we use multipolygons.
Example multipolygon:
        Multipolygon = [
    [  # First polygon
        [  # Outer ring (Boundary)
            (722820, 6172880),
            (722830, 6172880),
            (722830, 6172890),
            (722820, 6172890),
            (722820, 6172880),
        ],
        [  # Inner ring (a hole)
            (722823, 6172883),
            (722823, 6172887),
            (722827, 6172887),
            (722827, 6172883),
            (722823, 6172883),
        ],
    ],
    [  # Second polygon
        [  # Outer ring (Boundary)
            (722834, 6172880),
            (722840, 6172880),
            (722837, 6172886),
            (722834, 6172880),
        ],
    ],
]


LeafletMap walks the polygons, rings, and positions in that order.
It converts each position to [latitude, longitude] for rendering
while preserving the polygon and ring structure. This means when we pass the nested object, we need to unfold it in the same way on the frontend

"""

# In this case imagine the nesting from bottom up
# We enter the first nesting of the multipolygon to get a list of polygons
# We then access the list of polygons, to get a list of rings that represent the polygon boundaries
#u We then access individual coordinates on the rings, which represent the actual boundary positional data.
# All this forms the multipolygon that we send to the frontend
Position = tuple[float, float]
LinearRing = list[Position]
Polygons = list[LinearRing]
MultiPolygon = list[Polygons]




# This is basically like a typescript interface
# It is used for structuring data so we know what it should look like
# This shape is basically to enforce that each "Shape" has a floor number
# and a polygon that consists of 4 coordinates or "tuples" consisting of longitude lattitude
# We allow None value for the shape floor, since a transition area may not have a specific floor so for those unique cases we allow them to pass through for polygon creation
class Shape(BaseModel):
    floor: int | None
    space_type: str | None
    multipolygon: MultiPolygon
    transition_area_floor_restriction: list[int] | None


class MapResponse(BaseModel):
    shapes: list[Shape]


class PointOnRoute(BaseModel):
    floor: int
    point: Position

"""
Route geometry
The route returned is returned as line segments they may not necessarily be in order, 
therefore we draw them as is, since we can't know which segment might come later
For example, the segment farther along the route might come back first:

    {
        "route": [
            {
                "floor": 2,
                "points": [[722830, 6172880], [722840, 6172880]],
            },
            {
                "floor": 2,
                "points": [[722820, 6172880], [722830, 6172880]],
            },
        ]
    }

The routing SQL also returns the start and destination room outlines
as MultiPolygons. The database handler keeps only the LineString rows
when building the route response, but for the future it should use the polygons.
"""

class RouteSegment(BaseModel):
    floor: int
    points: list[list[float]]

class RouteDestination(BaseModel):
    room_id: int
    multi_polygon: MultiPolygon

class RouteResponse(BaseModel):
    route: list[RouteSegment]
    destination: RouteDestination | None = None


class RouteRequestBody(BaseModel):
    query: str
    start_location: PointOnRoute