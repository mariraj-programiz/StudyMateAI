
from app.database import get_db_connection


def create_session(session_name="New Chat"):
    db = get_db_connection()

    if not db:
        return None

    try:
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO chat_sessions (session_name) VALUES (%s)",
            (session_name,)
        )

        db.commit()
        session_id = cursor.lastrowid

        cursor.close()
        db.close()

        return session_id

    except Exception as error:
        print("Session creation error:", error)
        db.close()
        return None


def save_message(session_id, role, message):
    db = get_db_connection()

    if not db:
        return False

    try:
        cursor = db.cursor()

        cursor.execute(
            """INSERT INTO chat_messages
            (session_id, role, message)
            VALUES (%s, %s, %s)""",
            (session_id, role, message)
        )

        db.commit()
        cursor.close()
        db.close()

        return True

    except Exception as error:
        print("Message saving error:", error)
        db.close()
        return False


def get_messages(session_id):
    db = get_db_connection()

    if not db:
        return []

    try:
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """SELECT role, message, created_at
            FROM chat_messages
            WHERE session_id = %s
            ORDER BY id ASC""",
            (session_id,)
        )

        messages = cursor.fetchall()

        cursor.close()
        db.close()

        return messages

    except Exception as error:
        print("Message loading error:", error)
        db.close()
        return []


def get_sessions():
    db = get_db_connection()

    if not db:
        return []

    try:
        cursor = db.cursor(dictionary=True)

        cursor.execute(
            """SELECT * FROM chat_sessions
            ORDER BY updated_at DESC"""
        )

        sessions = cursor.fetchall()

        cursor.close()
        db.close()

        return sessions

    except Exception as error:
        print("Session loading error:", error)
        db.close()
        return []


def delete_session(session_id):
    db = get_db_connection()

    if not db:
        return False

    try:
        cursor = db.cursor()

        cursor.execute(
            "DELETE FROM chat_sessions WHERE id = %s",
            (session_id,)
        )

        db.commit()
        cursor.close()
        db.close()

        return True

    except Exception as error:
        print("Session deletion error:", error)
        db.close()
        return False
