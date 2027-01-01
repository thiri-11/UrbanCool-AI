
import os

import psycopg
from dotenv import load_dotenv

# Load environment variables from project root
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    """Create a secure connection to Neon PostgreSQL."""

    if not DATABASE_URL:
        raise RuntimeError(
            "DATABASE_URL is missing. Check your .env file."
        )

    return psycopg.connect(
        DATABASE_URL,
        connect_timeout=15
    )


def test_connection():
    """Verify Neon PostgreSQL connectivity."""

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    current_database(),
                    current_user,
                    version(),
                    PostGIS_Full_Version();
            """)

            result = cur.fetchone()

            print("Neon connection successful!")
            print("Database:", result[0])
            print("User:", result[1])
            print("PostgreSQL:", result[2].split(",")[0])
            print("PostGIS:", result[3].split()[0])


if __name__ == "__main__":
    test_connection()
