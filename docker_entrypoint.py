import os
import sys
import subprocess
import time

def wait_for_db():
    """Wait for the database to be available."""
    print("Waiting for database...")
    from django.db import connections
    from django.db.utils import OperationalError
    conn = connections['default']
    retries = 30
    while retries > 0:
        try:
            conn.ensure_connection()
            print("Database available!")
            return True
        except OperationalError:
            retries -= 1
            print(f"Database unavailable, waiting 1 second... ({retries} retries left)")
            time.sleep(1)
    return False

def main():
    # Set up Django environment
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
    
    # Wait for DB
    if not wait_for_db():
        print("Could not connect to database. Exiting.")
        sys.exit(1)

    # Run Migrations
    print("Running migrations...")
    subprocess.run([sys.executable, 'manage.py', 'migrate'], check=True)

    # Start Server
    print("Starting server...")
    subprocess.run([sys.executable, 'manage.py', 'runserver', '0.0.0.0:8000'], check=True)

if __name__ == '__main__':
    main()
