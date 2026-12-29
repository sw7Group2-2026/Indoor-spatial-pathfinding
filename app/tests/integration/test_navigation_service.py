from types import SimpleNamespace
from app.navigation_service import NavigationService
import math


# Fixed starting position from the Device(Same as we use in the application)
start_location = SimpleNamespace(
    floor=2,
    point=(722826.18, 6172887.49)
)
navigation_service = NavigationService()



# Calculate the total route length
def calculate_route_distance(route):
    total_distance = 0

    for segment in route:
        points = segment["points"]

        for i in range(len(points) - 1):
            total_distance += math.dist(points[i], points[i + 1])

    return round(total_distance, 2)


def get_destination_room(user_input):
    route, destination = navigation_service.handleRoute(user_input, start_location)

    # Check if route exists
    assert len(route) > 0
    # Check if destination exists
    assert destination is not None

    # Gets the room description, room number and floor id for testing
    room_id = destination["room_id"]
    rows = navigation_service.db.query(
        """
        SELECT room_description, room_number, floor_id
        FROM indoor_space_e
        WHERE indoor_space_id = %(room_id)s
        """,
        {"room_id": room_id},
    )
    room = rows[0]

    print("User input: ", user_input)
    print("Route segments: ", len(route))
    print("Route distance:", calculate_route_distance(route), "meters")
    print("Destination:", room)

    return room


# Test1 navigation to the canteen
def test_navigation_to_canteen():
    print("--- Test 1 ---")
    user_input = "Where is the canteen?"
    expected_room = "canteen"
    actual_room = get_destination_room(user_input)
    assert actual_room["room_description"] == expected_room

# Test2 navigation to the nearest office
def test_navigation_to_nearest_office():
    print("--- Test 2 ---")
    user_input = "Where is the nearest office?"
    expected_room = "office"
    actual_room = get_destination_room(user_input)
    assert actual_room["room_description"] == expected_room



# Test3 navigation to a specific room
def test_navigation_to_specific_room():
    print("--- Test 3 ---")
    user_input = "Where is room 2.2.107?"
    expected_room = "2.2.107"
    actual_room = get_destination_room(user_input)
    assert actual_room["room_number"] == expected_room



# Test4 navigation to a non-existing room
def test_navigation_to_non_existing_room():
    print("--- Test 4 ---")
    user_input = "Where is room 9.9.999?"
    route, destination = navigation_service.handleRoute(user_input, start_location)
    assert route == []
    assert destination is None