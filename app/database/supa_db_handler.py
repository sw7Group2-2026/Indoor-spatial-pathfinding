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