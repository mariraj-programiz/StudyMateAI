
from app.memory.database import get_connection


def save_memory(memory_key, memory_value):
    connection = get_connection()

    if not connection:
        return False

    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO user_memories (memory_key, memory_value)
            VALUES (%s, %s)
            ON DUPLICATE KEY UPDATE
            memory_value = VALUES(memory_value)
        """, (memory_key, memory_value))

        connection.commit()
        return True

    except Exception as error:
        connection.rollback()
        print("Save memory error:", error)
        return False

    finally:
        cursor.close()
        connection.close()


def get_memory(memory_key):
    connection = get_connection()

    if not connection:
        return None

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT memory_value
            FROM user_memories
            WHERE memory_key = %s
            ORDER BY id DESC
            LIMIT 1
        """, (memory_key,))

        result = cursor.fetchone()
        return result[0] if result else None

    except Exception as error:
        print("Get memory error:", error)
        return None

    finally:
        cursor.close()
        connection.close()


def get_all_memories():
    connection = get_connection()

    if not connection:
        return []

    cursor = connection.cursor()

    try:
        cursor.execute("""
            SELECT memory_key, memory_value
            FROM user_memories
            ORDER BY id DESC
        """)

        return cursor.fetchall()

    except Exception as error:
        print("Get memories error:", error)
        return []

    finally:
        cursor.close()
        connection.close()
