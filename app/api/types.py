"""
This file sets up request and response types for the API calls.
This is to ensure that each query correctly passes data to the frontend
"""

from pydantic import BaseModel


# This creates the multipolygon type in 4 layers
# It's main idea is to illustrate exactly the structure
# so we know that it gets transported correctly to the frontend
Point = tuple[float, float]
LinearRing = list[Point]
Polygon = list[LinearRing]
MultiPolygon = list[Polygon]

# Shape is used for simplifying our interpretation of the spatial data for visualization on the frontend
# floor visibility contains the set of floors a space should be visible on. Space type the space's type and
# multipolygon its polygon data.
class Shape(BaseModel):
    floor_visibility: list[int]
    space_type: str | None
    multipolygon: MultiPolygon


class MapResponse(BaseModel):
    shapes: list[Shape]


class PointOnRoute(BaseModel):
    floor: int
    point: Position

# Change for points to hold just tuples.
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