# Query used to get map data from the database.
# The idea is that regardless of whether we get an indoor space.
# We treat every shape the same to simplify for frontend.

# Each shape consists of 3 things:
# floor_visibility: An array containing the floors the shape should be displayed on
# space_type: Used to determine what type of space it is and how to colour it
# geometry: The multipolygon containing the coordinates used to draw the shape

# The main part has 3 steps
# 1.
# We get all indoor spaces and their corresponding floor numbers.
# Since an indoor space only belongs to one floor, we simply put
# the floor number into an array.

# 2.
# Transition areas are slightly different since they can be visible
# on multiple floors. Therefore we use the floor_restriction table
# to get all the floors associated with the specific transition area.
# I.e stairs connecting floor 1 and 2 will have floor_visibility = [1, 2]
# And then they will be visible on both floors.
# We also use accessibility to determine if transition areas are stairs or
# elevators for colouring.

# 3.
# Since we want the building outline to always be visible regardless
# of which floor is selected, we get all available floor numbers
# from the floor table and put them into an array.

# This way the frontend only needs to check if the selected floor
# exists in the floor_visibility array to determine whether to draw a shape.

def get_map_sql():
    map_sql = """
        SELECT
            ARRAY[f.floor_number] AS floor_visibility,
            s.space_type::text AS space_type,
            ST_AsGeoJSON(s.geom)::json AS geometry
        FROM indoor_space s
        JOIN floor f ON s.floor_id = f.floor_id
        WHERE s.geom IS NOT NULL AND f.floor_number IS NOT NULL

        UNION ALL

        SELECT
            ARRAY(
                SELECT DISTINCT f.floor_number
                FROM floor_restriction fr
                JOIN floor f ON fr.floor_id = f.floor_id
                WHERE fr.transition_area_id = ta.transition_area_id
                  AND f.floor_number IS NOT NULL
                ORDER BY f.floor_number
            ) AS floor_visibility,
            CASE
                WHEN ta.accessibility IS TRUE THEN 'elevator'
                WHEN ta.accessibility IS FALSE THEN 'stairs'
                ELSE 'transition'
            END AS space_type,
            ST_AsGeoJSON(ta.geom)::json AS geometry
        FROM transition_area ta
        WHERE ta.geom IS NOT NULL

        UNION ALL

        SELECT
            ARRAY(
                SELECT DISTINCT f.floor_number
                FROM floor f
                WHERE f.floor_number IS NOT NULL
                ORDER BY f.floor_number
            ) AS floor_visibility,
            'building' AS space_type,
            ST_AsGeoJSON(b.geom)::json AS geometry
        FROM building b
        WHERE b.geom IS NOT NULL
    """

    return map_sql