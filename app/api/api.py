from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel
from database.supa_db_handler import SupaDatabaseHandler
from database.routing_algorithm import get_parameterised_routing_sql
from interpreter.input_interpreter import InputInterpreter
from NavigationService import NavigationService

app = FastAPI()


# This is basically like a typescript interface
# It is used for structuring data so we know what it should look like
# This shape is basically to enforce that each "Shape" has a floor number
# and a polygon that consists of 4 coordinates or "tuples" consisting of longitude lattitude
# We allow None value for the shape floor, since a transition area may not have a specific floor so for those unique cases we allow them to pass through for polygon creation
class Shape(BaseModel):
    floor: int | None
    space_type: str | None
    polygon: list[list[list[tuple[float, float]]]]
    transition_area_floor_restriction: list[int] | None

# We expect to get a list of these shapes
class MapResponse(BaseModel):
    shapes: list[Shape]

class PointOnRoute(BaseModel):
    floor: int
    point: tuple[float, float]

class RouteSegment(BaseModel):
    floor: int
    points: list[list[float]]

class RouteResponse(BaseModel):
    route: list[RouteSegment]

class RouteRequestBody(BaseModel):
    query: str
    start_location: PointOnRoute


# This sets up all the main functions for controlling navigation
navigation_service = NavigationService()

# I needed this health endpoint to ensure that the frontend only runs when
# backend is finished, so it tests if backend is done running all it's stuff before
# it starts up the frontend
@app.get("/health")
def health():
    return {"status": "ok"}


# Every time this request is called, the navigation is generated using handleroute using
# the user query and start_location from the device. The route is then formatted
# and returned to the device for visualization of the route.
@app.post("/api/route", response_model=RouteResponse)
def post_route(request: RouteRequestBody) -> RouteResponse:
    route = navigation_service.handleRoute(request.query, request.start_location)
    return RouteResponse(route=route)

# Route that gets maps and returns shapes for the frontend that fits to MapResponse type
@app.get("/api/maps", response_model=MapResponse)
def get_maps(
    floor: int | None = None,
    x: float | None = None,
    y: float | None = None,
):
    if floor is not None and x is not None and y is not None:
        print("GPS input:", floor, x, y)
    shapes = navigation_service.handleMaps()
    return MapResponse(shapes=shapes)