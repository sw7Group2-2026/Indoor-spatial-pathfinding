from types import SimpleNamespace
# from unittest.mock import Mock
from database.routing_algorithm import get_parameterised_routing_sql
from unittest.mock import Mock
import pytest
from database.supa_db_handler import SupaDatabaseHandler

# Mocking function return from the db queries
@pytest.fixture
def mock_db_query(monkeypatch):
    query_mock = Mock()
    monkeypatch.setattr(SupaDatabaseHandler, "query", query_mock)
    return query_mock

# Ensures that the routing params get set properly when passing to the routing algorithm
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
    
    # These test if the accessibility gets passed to the final routing algorithm
    assert "s.accessibility = %(accessibility_bool)s" in sql
    assert "ta.accessibility = %(accessibility_bool)s" in sql

# Note this only checks if python is correctly forming the multipolygon
# It doesn't check if what is returned from the SQL database is actually valid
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


