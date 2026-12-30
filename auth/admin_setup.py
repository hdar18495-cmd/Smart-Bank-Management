
import getpass
import bcrypt

from database.connection import get_connection


def create_admin():
    print("\n================================")
    print("     SMARTBANK ADMIN SETUP")
    print("================================\n")

    # Admin details
    username = input("Admin username (default: admin): ").strip()
    if not username:
        username = "admin"

    full_name = input("Admin full name: ").strip()
    email = input("Admin email (optional): ").strip() or None

    if not full_name:
        print("Error: Full name is required.")
        return

    password = getpass.getpass("Create admin password: ")
    confirm_password = getpass.getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Error: Passwords do not match.")
        return

    if len(password) < 10:
        print("Error: Password must be at least 10 characters.")
        return

    # Secure password hashing
    password_hash = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:

                # Create Admin role if it does not exist
                cursor.execute(
                    """
                    INSERT INTO roles (role_name, description)
                    VALUES (%s, %s)
                    ON CONFLICT (role_name) DO NOTHING;
                    """,
                    ("Admin", "Full access to SmartBank system")
                )

                # Get Admin role ID
                cursor.execute(
                    """
                    SELECT role_id
                    FROM roles
                    WHERE role_name = %s;
                    """,
                    ("Admin",)
                )

                role = cursor.fetchone()

                if role is None:
                    raise Exception("Admin role could not be created.")

                role_id = role[0]

                # Check whether username already exists
                cursor.execute(
                    """
                    SELECT user_id
                    FROM users
                    WHERE username = %s;
                    """,
                    (username,)
                )

                existing_user = cursor.fetchone()

                if existing_user:
                    raise Exception(
                        "This username already exists. "
                        "Choose another username."
                    )

                # Create Admin user
                cursor.execute(
                    """
                    INSERT INTO users
                    (username, password_hash, full_name, email)
                    VALUES (%s, %s, %s, %s)
                    RETURNING user_id;
                    """,
                    (username, password_hash, full_name, email)
                )

                user_id = cursor.fetchone()[0]

                # Assign Admin role to the user
                cursor.execute(
                    """
                    INSERT INTO user_roles (user_id, role_id)
                    VALUES (%s, %s)
                    ON CONFLICT DO NOTHING;
                    """,
                    (user_id, role_id)
                )

        print("\n================================")
        print(" ADMIN ACCOUNT CREATED SUCCESSFULLY!")
        print("================================")
        print("User ID:", user_id)
        print("Username:", username)
        print("Full Name:", full_name)
        print("Role: Admin")
        print("\nYour password has been securely hashed.")

    except Exception as error:
        print("\nAdmin setup failed!")
        print("Reason:", error)


if __name__ == "__main__":
    create_admin()
