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



db = SupaDatabaseHandler()
queryHandler = InputInterpreter(debug = True)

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
    route_data = navigation_service.handleRoute(request.query, request.start_location)
    route_formatted = []
    for row in route_data:
        geometry = row["st_asgeojson"]
        floor = row["floor_id"]
        if geometry["type"] == "LineString":
            route_formatted.append({
                "floor": floor,
                "points": geometry["coordinates"]
            })

    return RouteResponse(route=route_formatted)

@app.get("/api/maps", response_model=MapResponse)
def get_maps(
    floor: int | None = None,
    x: float | None = None,
    y: float | None = None,
):
    if floor is not None and x is not None and y is not None:
        print("GPS input:", floor, x, y)

    # Query used to get data
    # This query does two main things
    # 1.
    # It selects a tuple consisting of a floor, a space type, a geometry containing polygon data and a
    # floor restriction array. The idea is that each of these tuples represent an indoor space
    # 2.
    # It gets transition areas and treats the name transition as a space type for easier conversion on the frontend
    # It treats the floor as a zero value, since in this case floor restriction area array will be used
    # to be able to handle polygons that are on multiple floors, but not all.
    # This allows us to check a shape if it's got the restriction array either by checking for that or if floor is null.
    # Also to colour the different transition areas like stair and elevators we check accessibility
    # If it's true, its elevator, false its stair, none its not transition area.
    # 3.
    # Similar to the transition areas. An area which has no floor and no restrictions will be the building outline
    # and will be considered as such in the frontend
    rows = db.query("""
        SELECT
            floor_number AS floor,
            space_type::text AS space_type,
            ST_AsGeoJSON(geom)::json AS geometry,
            NULL::integer[] AS transition_area_floor_restriction
        FROM indoor_space
            JOIN floor ON indoor_space.floor_id = floor.floor_id
        WHERE geom IS NOT NULL

        UNION ALL


        SELECT
            NULL AS floor,
            CASE
                WHEN transition_area.accessibility IS TRUE THEN 'elevator'
                WHEN transition_area.accessibility IS FALSE THEN 'stairs'
                ELSE 'transition'
            END AS space_type,
            ST_AsGeoJSON(geom)::json AS geometry,
            ARRAY(
                SELECT floor.floor_number
                FROM floor_restriction
                JOIN floor ON floor_restriction.floor_id = floor.floor_id
                WHERE floor_restriction.transition_area_id = transition_area.transition_area_id
                ORDER BY floor.floor_number
            ) AS transition_area_floor_restriction
        FROM transition_area
        WHERE geom IS NOT NULL

        UNION ALL

        SELECT
            NULL AS floor,
            'building' AS space_type,
            ST_AsGeoJSON(geom)::json AS geometry,
            NULL::integer[] AS transition_area_floor_restriction
        FROM building
        WHERE geom IS NOT NULL
    """)
    shapes = []

    for row in rows:
        geometry = row["geometry"]
        coordinates = geometry["coordinates"]

        # Convert normal polygons to MultiPolygons
        if geometry["type"] == "Polygon":
            coordinates = [coordinates]

        shapes.append({
            "floor": row["floor"],
            "space_type": row["space_type"],
            "polygon": coordinates,
            "transition_area_floor_restriction": row["transition_area_floor_restriction"],
        })

    return {"shapes": shapes}