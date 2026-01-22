import psycopg
from psycopg import sql

def reset_database():
    try:
        conn = psycopg.connect(
            dbname="postgres",
            user="postgres",
            password="1234",
            host="localhost",
            port="5432",
            autocommit=True
        )
        cur = conn.cursor()
        
        # Terminate connections to elemeno
        cur.execute(sql.SQL("""
            SELECT pg_terminate_backend(pg_stat_activity.pid)
            FROM pg_stat_activity
            WHERE pg_stat_activity.datname = 'elemeno'
            AND pid <> pg_backend_pid();
        """))
        
        # Drop database
        cur.execute(sql.SQL("DROP DATABASE IF EXISTS elemeno"))
        print("Database 'elemeno' dropped.")
        
        # Create database
        cur.execute(sql.SQL("CREATE DATABASE elemeno"))
        print("Database 'elemeno' created.")
        
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error resetting database: {e}")

if __name__ == "__main__":
    reset_database()
