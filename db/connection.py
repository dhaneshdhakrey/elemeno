from django.db import connections
from django.db.utils import OperationalError

def check_connection():
    db_conn = connections['default']
    try:
        db_conn.cursor()
        print("\n\n----------------------------")
        print("Database connection successful")
        print("----------------------------\n\n")
    except OperationalError:
        print("\n\n----------------------------")
        print("Database connection FAILED")
        print("----------------------------\n\n")
