
import psycopg

from config import DB_CONFIG


def get_connection():
    """
    PostgreSQL database ke saath connection banata hai.
    """

    try:
        connection = psycopg.connect(**DB_CONFIG)
        return connection

    except psycopg.OperationalError as error:
        print("Database connection failed!")
        print("Error:", error)
        raise
