"""Best-effort audit logging for SmartBank security events."""

from database.connection import get_connection


def write_audit_log(action, user_id=None, table_name="users", record_id=None, details=None):
    """Write an audit event without exposing passwords or blocking app flow."""
    connection = None
    try:
        connection = get_connection()
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO audit_logs
                    (user_id, action, table_name, record_id, details)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (user_id, action, table_name, record_id, details)
            )
        connection.commit()
        return True
    except Exception as error:
        if connection:
            try:
                connection.rollback()
            except Exception:
                pass
        print(f"Audit log write failed: {error}")
        return False
    finally:
        if connection:
            connection.close()
