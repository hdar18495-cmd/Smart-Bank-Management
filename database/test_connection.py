
from database.connection import get_connection


def test_database():

    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            result = cursor.fetchone()

        print("\n================================")
        print(" SMARTBANK DATABASE CONNECTED!")
        print("================================")
        print("PostgreSQL Version:")
        print(result[0])

    except Exception as error:
        print("\nDatabase test failed!")
        print("Reason:", error)

    finally:
        if connection is not None:
            connection.close()


if __name__ == "__main__":
    test_database()
