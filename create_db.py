import psycopg
from psycopg import sql

def create_database():
    try:
        # Connect to default 'postgres' database
        conn = psycopg.connect(
            dbname="postgres",
            user="postgres",
            password="1234",
            host="localhost",
            port="5432",
            autocommit=True
        )
        cur = conn.cursor()
        
        # Check if database exists
        cur.execute("SELECT 1 FROM pg_database WHERE datname = 'elemeno'")
        exists = cur.fetchone()
        
        if not exists:
            cur.execute(sql.SQL("CREATE DATABASE elemeno"))
            print("Database 'elemeno' created successfully.")
        else:
            print("Database 'elemeno' already exists.")
            
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Error creating database: {e}")

if __name__ == "__main__":
    create_database()
