from types import SimpleNamespace
from database.routing_algorithm import get_parameterised_routing_sql
from database.routing_algorithm import get_feature_or_room_description_sql
from database.routing_algorithm import get_destinations
from unittest.mock import Mock
import pytest
from database.supa_db_handler import SupaDatabaseHandler


# Mocking function return from the db queries
@pytest.fixture
def mock_db_query(monkeypatch):
    query_mock = Mock()
    monkeypatch.setattr(SupaDatabaseHandler, "query", query_mock)
    return query_mock


# Test Group 1 - Routing SQL Generation


# Test 1. Check if the routing parameters are set correctly
# when passed to the routing algorithm
def test_routing_params():
    start_position = SimpleNamespace(point=(722820, 6172880), floor=2)
    destination = SimpleNamespace(
        room_number="201",
        building_name=None,
        address=None,
        floor_number=None,
        feature_type=[],
        room_description=[],
        accessibility=False,
    )

    sql, params = get_parameterised_routing_sql(start_position, destination)

    assert params["start_x"] == 722820
    assert params["start_y"] == 6172880
    assert params["start_floor"] == 2
    assert params["room_number"] == "201"
    assert params["accessibility_bool"] is False

    # Check if the accessibility filters are included in the SQL query
    assert "s.accessibility = %(accessibility_bool)s" in sql
    assert "ta.accessibility = %(accessibility_bool)s" in sql


# Test 2. Check if multiple feature types and room descriptions
# are correctly combined using OR in the SQL query
def test_feature_and_room_description_filtering():
    feature_types = ["kettle", "coffee machine"]
    room_descriptions = ["kitchenette"]

    sql, params = get_feature_or_room_description_sql(
        feature_types, room_descriptions
    )

    assert sql == (
        " AND (FALSE"
        " OR ft.name = %(feature_type_0)s"
        " OR ft.name = %(feature_type_1)s"
        " OR r.room_description = %(room_description_0)s)"
    )

    assert params == {
        "feature_type_0": "kettle",
        "feature_type_1": "coffee machine",
        "room_description_0": "kitchenette"
    }


# Test 3. Check if the correct SQL filters are added
# based on the destination
def test_destination_filtering():
    destination = SimpleNamespace(
        room_number="2.2.037",
        building_name=None,
        address=None,
        floor_number=2,
        feature_type=[],
        room_description=[],
        accessibility=None,
    )

    sql, params = get_destinations(destination)

    # Check that the requested filters are included
    assert "r.room_number = %(room_number)s" in sql
    assert "f.floor_number = %(floor_number)s" in sql

    # Check that unnecessary filters are not included
    assert "b.building_name = %(building_name)s" not in sql
    assert "b.address = %(address)s" not in sql

    # Check that the parameters contain the correct values
    assert params["room_number"] == "2.2.037"
    assert params["floor_number"] == 2


# Test 4. Check that no accessibility filters are added
# when accessibility is not specified in the user input
def test_no_accessibility_specified():
    start_position = SimpleNamespace(
        point=(722820, 6172880),
        floor=2
    )

    destination = SimpleNamespace(
        room_number="2.2.037",
        building_name=None,
        address=None,
        floor_number=None,
        feature_type=[],
        room_description=[],
        accessibility=None,
    )

    sql, params = get_parameterised_routing_sql(
        start_position, destination
    )

    assert "accessibility_bool" not in params
    assert "s.accessibility = %(accessibility_bool)s" not in sql
    assert "ta.accessibility = %(accessibility_bool)s" not in sql



# Test Group 2 - Geometry Formatting



# Test 1. Check if the cutout in a MultiPolygon is preserved
# when formatting the geometry
# This does not check if the geometry returned by the database is valid
def test_map_multipolygon_cutout_preserval(mock_db_query):
    outer_ring = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
    cutout = [[3, 3], [3, 7], [7, 7], [7, 3], [3, 3]]
    coordinates = [[outer_ring, cutout]]

    mock_db_query.return_value = [{
        "floor": None,
        "space_type": "stairs",
        "geometry": {"type": "MultiPolygon", "coordinates": coordinates},
        "transition_area_floor_restriction": [1, 2],
    }]

    db = SupaDatabaseHandler()

    assert db.map_query("map SQL") == [{
        "floor": None,
        "space_type": "stairs",
        "multipolygon": [[outer_ring, cutout]],
        "transition_area_floor_restriction": [1, 2],
    }]


# Test 2. Check if multiple map geometries are formatted correctly
# while preserving their coordinates, floor and space type
def test_multiple_map_geometries(mock_db_query):
    room_coordinates = [[[
        [0, 0], [4, 0], [4, 4], [0, 4], [0, 0]
    ]]]

    corridor_coordinates = [[[
        [4, 0], [8, 0], [8, 4], [4, 4], [4, 0]
    ]]]

    mock_db_query.return_value = [
        {
            "floor": 2,
            "space_type": "room",
            "geometry": {
                "type": "MultiPolygon",
                "coordinates": room_coordinates
            },
            "transition_area_floor_restriction": None,
        },
        {
            "floor": 2,
            "space_type": "corridor",
            "geometry": {
                "type": "MultiPolygon",
                "coordinates": corridor_coordinates
            },
            "transition_area_floor_restriction": None,
        }
    ]

    db = SupaDatabaseHandler()
    result = db.map_query("map SQL")

    assert len(result) == 2

    assert result[0]["multipolygon"] == room_coordinates
    assert result[0]["floor"] == 2
    assert result[0]["space_type"] == "room"

    assert result[1]["multipolygon"] == corridor_coordinates
    assert result[1]["floor"] == 2
    assert result[1]["space_type"] == "corridor"


# Test 3. Check if the function only returns geometries representing
# the route (LineStrings) and filters out MultiPolygons
def test_filtering_of_route_geometries(mock_db_query):
    route_coordinates = [[0, 0], [4, 0], [4, 4]]

    room_coordinates = [[[
        [0, 0], [4, 0], [4, 4], [0, 4], [0, 0]
    ]]]

    mock_db_query.return_value = [
        {
            "floor_id": 2,
            "st_asgeojson": {
                "type": "LineString",
                "coordinates": route_coordinates
            }
        },
        {
            "floor_id": 2,
            "st_asgeojson": {
                "type": "MultiPolygon",
                "coordinates": room_coordinates
            }
        }
    ]

    db = SupaDatabaseHandler()
    result = db.route_query("route SQL", {})

    assert len(result) == 1
    assert result[0]["floor"] == 2
    assert result[0]["points"] == route_coordinates


# Test 4. Check how route_query handles the situation
# when no route geometries are returned from the database
def test_empty_route_response(mock_db_query):
    mock_db_query.return_value = []

    db = SupaDatabaseHandler()
    result = db.route_query("route SQL", {})

    assert result == []