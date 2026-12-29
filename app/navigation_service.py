from database.supa_db_handler import SupaDatabaseHandler
from interpreter.input_interpreter import InputInterpreter
from database.sql_transformer import SQLTransformer

class NavigationService():
    def __init__(self) -> None:
        self.db = SupaDatabaseHandler()

        # Has an optional second parameter that is debug=True
        # If debug is set to true, it will print interpreter information
        # Example with debug set to true: InputInterpreter(db=self.db, debug=True)
        self.interpreter = InputInterpreter(db=self.db)

        self.sql_transformer = SQLTransformer()

    # The interpreter takes the query and returns the interpreted data from the user query
    # the routing then returns appropriate routing that produces the shortest path to destination found
    # during interpreting. This is then queried to the database and returned.
    def handleRoute(self, query_string, start_location):  
        
        structured_user_query = self.interpreter.query(query_string)

        if structured_user_query.is_empty():
            print(structured_user_query.feature_type, structured_user_query.room_description)
            print("NO ROUTE")
            return [], None

        route_sql, params = self.sql_transformer.get_route_sql(start_location, structured_user_query)
        route, destination = self.db.route_query(route_sql, params)
        return route, destination
    

    # This uses the map query, which takes the required sql for getting maps and formats it into a shape that the frontend accepts
    def handleMaps(self):
        map_sql = self.sql_transformer.get_map_sql()
        shapes = self.db.map_query(map_sql)
        return shapes