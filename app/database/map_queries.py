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
def get_map_sql():
    map_sql = """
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
    """
    return map_sql