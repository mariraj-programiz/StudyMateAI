
from app.memory.database import get_connection


def create_conversation(title="New Chat"):
    connection = get_connection()

    if not connection:
        return None

    cursor = connection.cursor()

    try:
        cursor.execute(
            "INSERT INTO conversations (title) VALUES (%s)",
            (title,)
        )

        connection.commit()

        return cursor.lastrowid

    except Exception as error:
        connection.rollback()
        print("Create conversation error:", error)
        return None

    finally:
        cursor.close()
        connection.close()


def save_message(conversation_id, role, message):
    connection = get_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            INSERT INTO messages
            (conversation_id, role, message)
            VALUES (%s, %s, %s)
            """,
            (conversation_id, role, message)
        )

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Save message error:", error)
        return False

    finally:
        cursor.close()
        connection.close()


def get_messages(conversation_id):
    connection = get_connection()

    if not connection:
        return []

    cursor = connection.cursor()

    try:
        cursor.execute(
            """
            SELECT role, message, created_at
            FROM messages
            WHERE conversation_id = %s
            ORDER BY id ASC
            """,
            (conversation_id,)
        )

        return cursor.fetchall()

    except Exception as error:
        print("Get messages error:", error)
        return []

    finally:
        cursor.close()
        connection.close()


def get_conversations():
    connection = get_connection()

    if not connection:
        return []

    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            """
            SELECT id, title, created_at
            FROM conversations
            ORDER BY id DESC
            """
        )

        return cursor.fetchall()

    except Exception as error:
        print("Get conversations error:", error)
        return []

    finally:
        cursor.close()
        connection.close()


def delete_conversation(conversation_id):
    connection = get_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM conversations WHERE id = %s",
            (conversation_id,)
        )

        connection.commit()
        return cursor.rowcount > 0

    except Exception as error:
        connection.rollback()
        print("Delete conversation error:", error)
        return False

    finally:
        cursor.close()
        connection.close()
