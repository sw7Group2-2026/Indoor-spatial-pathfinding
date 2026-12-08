from types import SimpleNamespace
from NavigationService import NavigationService
import math


# Fixed starting position from the Device(Same as we use in the application)
start_location = SimpleNamespace(
    floor=2,
    point=(722826.18, 6172887.49)
)


# Calculate the total route length
def calculate_route_distance(route):
    total_distance = 0

    for segment in route:
        points = segment["points"]

        for i in range(len(points) - 1):
            total_distance += math.dist(points[i], points[i + 1])

    return round(total_distance, 2)


# Check if the route reaches the expected destination and compare route points with entrance coordinates on the same floor
def check_destination(route, destination):
    for entrance in destination:
        for segment in route:
            if segment["floor"] == entrance["floor_id"]:
                for point in segment["points"]:
                    for entrance_point in entrance["entrance"]["coordinates"]:
                        if math.dist(point, entrance_point) < 0.01:
                            print("Destination room:", entrance["room_number"])
                            print("Destination floor:", entrance["floor_id"])
                            return True

    return False


# Test1 navigation to the canteen
def test_navigation_to_canteen():
    navigation_service = NavigationService()
    user_input = "Where is the canteen?"

    route = navigation_service.handleRoute(user_input, start_location)

    assert len(route) > 0

    destination = navigation_service.db.query("""
        SELECT r.room_number, r.floor_id,
               ST_AsGeoJSON(t.geom)::json AS entrance
        FROM indoor_space_e r
        JOIN transition_point t
            ON ST_Intersects(t.geom, r.geom)
            AND t.floor_id = r.floor_id
        WHERE r.room_description = 'canteen';
    """)

    print("\n--- Test 1 ---")
    print("User input:", user_input)
    print("Route segments:", len(route))
    print("Route distance:", calculate_route_distance(route), "meters")

    destination_found = check_destination(route, destination)
    print("Correct destination found:", destination_found)

    assert destination_found is True


# Test2 navigation to the nearest toilet
def test_navigation_to_nearest_toilet():
    navigation_service = NavigationService()
    user_input = "Where is the nearest toilet?"

    route = navigation_service.handleRoute(user_input, start_location)

    assert len(route) > 0

    destination = navigation_service.db.query("""
        SELECT r.room_number, r.floor_id,
               ST_AsGeoJSON(t.geom)::json AS entrance
        FROM indoor_space_e r
        JOIN transition_point t
            ON ST_Intersects(t.geom, r.geom)
            AND t.floor_id = r.floor_id
        WHERE r.room_description = 'toilet';
    """)

    print("\n--- Test 2 ---")
    print("User input:", user_input)
    print("Route segments:", len(route))
    print("Route distance:", calculate_route_distance(route), "meters")

    destination_found = check_destination(route, destination)
    print("Correct destination found:", destination_found)

    assert destination_found is True


# Test3 navigation to a specific room
def test_navigation_to_specific_room():
    navigation_service = NavigationService()
    user_input = "Where is room 2.2.037?"

    route = navigation_service.handleRoute(user_input, start_location)

    assert len(route) > 0

    destination = navigation_service.db.query("""
        SELECT r.room_number, r.floor_id,
               ST_AsGeoJSON(t.geom)::json AS entrance
        FROM indoor_space_e r
        JOIN transition_point t
            ON ST_Intersects(t.geom, r.geom)
            AND t.floor_id = r.floor_id
        WHERE r.room_number = '2.2.037';
    """)

    print("\n--- Test 3 ---")
    print("User input:", user_input)
    print("Route segments:", len(route))
    print("Route distance:", calculate_route_distance(route), "meters")

    destination_found = check_destination(route, destination)
    print("Correct destination found:", destination_found)

    assert destination_found is True


# Test4 navigation to a non-existing room
def test_navigation_to_non_existing_room():
    navigation_service = NavigationService()
    user_input = "Where is room 9.9.999?"

    route = navigation_service.handleRoute(user_input, start_location)

    print("\n--- Test 4 ---")
    print("User input:", user_input)
    print("Route found:", len(route) > 0)

    assert route == []