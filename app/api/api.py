from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel
from database.supa_db_handler import SupaDatabaseHandler
from database.routing_algorithm import get_parameterised_routing_sql
from interpreter.input_interpreter import InputInterpreter
from NavigationService import NavigationService
from api.types import MapResponse, RouteRequestBody, RouteResponse

app = FastAPI()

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
    route, destination = navigation_service.handleRoute(request.query, request.start_location)
    return RouteResponse(route=route, destination=destination)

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