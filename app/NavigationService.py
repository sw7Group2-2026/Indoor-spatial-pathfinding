from database.supa_db_handler import SupaDatabaseHandler
from interpreter.input_interpreter import InputInterpreter
from database.routing_algorithm import get_parameterised_routing_sql

class NavigationService():
    def __init__(self) -> None:
        self.db = SupaDatabaseHandler()
        self.queryHandler = InputInterpreter()

    # The queryhandler takes the query and returns the interpreted data from the user query
    # the routing then returns appropriate routing that produces the shortest path to destination found
    # during interpreting. This is then queried to the database and returned.
    def handleRoute(self, query_string, start_location):  
        queryResult = self.queryHandler.query(query_string)
        route_sql, params_list = get_parameterised_routing_sql(start_location,queryResult)
        route_data = self.db.query(route_sql, params_list)
        route_formatted = []
        for row in route_data:
            geometry = row["st_asgeojson"]
            floor = row["floor_id"]
            if geometry["type"] == "LineString":
                route_formatted.append({
                    "floor": floor,
                    "points": geometry["coordinates"]
                })
        return route_formatted