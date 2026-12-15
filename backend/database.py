import os
import psycopg
from dotenv import load_dotenv
from pgvector.psycopg import register_vector

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URI")

if not DATABASE_URL:
    raise RuntimeError("Missing DATABASE_URL environment variable")


def get_db_connection():
    conn = psycopg.connect(DATABASE_URL)

    register_vector(conn)

    return conn


if __name__ == "__main__":
    with get_db_connection() as conn:
        result = conn.execute("SELECT version();")
        print("Database connected successfully!")
        print(result.fetchone()[0])

