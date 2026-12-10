import os
from pathlib import Path
import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg import ClientCursor

from abstractions.db_handler import DatabaseHandler

class SupaDatabaseHandler(DatabaseHandler):
    def __init__(self):
        load_dotenv()
        self._connection_string = os.getenv("DATABASE_URL")
        
        ROOT = Path(__file__).resolve().parent
        self._cert = str(ROOT / "sb_cert.crt")

    # Pyscopg connect is what connects to db with connection string
    # Row factory basically lets us return the info as an object that can be
    # indexed like a hash table instead of a tuple we'd have to index using integers. similar to array.
    def query(self, sql: str, params=None):
        with psycopg.connect(
            self._connection_string,
            sslmode="verify-full",
            sslrootcert=self._cert,
            row_factory=dict_row,
            cursor_factory=ClientCursor,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute(sql, params)

                # Moves on through sql code regardless of whether some code does not return
                # This ensures we move to end of inserted sql code no matter what in the
                # case of long sql code like the routing algorithm.
                while cur.nextset():
                    pass

                if cur.description is not None:
                    return cur.fetchall()

                return None

    def route_query(self, route_sql, route_params):
        route_data = self.query(route_sql, route_params)
        route_formatted = []
        destination = None
        for row in route_data:
            # Destination is an object that contains a room_id and multiPolygon
            # These can be indexed to get the values.
            if row["destination"] is not None:
                destination = row["destination"]

            geometry = row["st_asgeojson"]
            # The last two shapes returned in the route are multipolygons. But we only wish for the route so we check for linestrings
            if geometry["type"] == "LineString":
                route_formatted.append({
                    "floor": row["floor_id"],
                    "points": geometry["coordinates"],
                })
                
        return route_formatted, destination

    def map_query(self, map_sql):
        rows = self.query(map_sql)
        shapes = []

        # This loops through the geometries returned from the database
        # It then formats it in a way that the frontend can interpret
        for row in rows:
            geometry = row["geometry"]
            coordinates = geometry["coordinates"]
            shapes.append({
                "floor": row["floor"],
                "space_type": row["space_type"],
                "multipolygon": coordinates,
                "transition_area_floor_restriction": row[
                    "transition_area_floor_restriction"
                ],
            })

        return shapes