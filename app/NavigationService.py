from database.supa_db_handler import SupaDatabaseHandler
from interpreter.input_interpreter import InputInterpreter
from database.routing_algorithm import get_parameterised_routing_sql
from database.map_queries import get_map_sql

class NavigationService():
    def __init__(self) -> None:
        self.db = SupaDatabaseHandler()

        # Has an optional second parameter that is debug=True
        # If debug is set to true, it will print interpreter information
        # Example with debug set to true: InputInterpreter(db=self.db, debug=True)
        self.queryHandler = InputInterpreter(db=self.db)

    # The queryhandler takes the query and returns the interpreted data from the user query
    # the routing then returns appropriate routing that produces the shortest path to destination found
    # during interpreting. This is then queried to the database and returned.
    def handleRoute(self, query_string, start_location):  
        query_result = self.queryHandler.query(query_string)

        # Check that there are any filters, otherwise just return none.
        has_destination_filter = any((
            query_result.room_number,
            query_result.room_description,
            query_result.feature_type,
            query_result.building_name,
            query_result.address,
            query_result.floor_number is not None,
        ))

        if not has_destination_filter:
            return [], None
        
        route_sql, params_list = get_parameterised_routing_sql(start_location,query_result)
        route, destination = self.db.route_query(route_sql, params_list)
        return route, destination
    

    # This uses the map query, which takes the required sql for getting maps and formats it into a shape that the frontend accepts
    def handleMaps(self):
        map_sql = get_map_sql()
        shapes = self.db.map_query(map_sql)
        return shapes