
from app.memory.database import get_connection


from app.auth import current_user


def task_manager(action: str, task: str = "") -> str:

    connection = get_connection()

    if connection is None:
        return "Database connection failed."

    cursor = connection.cursor()

    try:

        if action == "add":

            if not task.strip():
                return "Please provide a task name."

            cursor.execute(
                "INSERT INTO tasks (task, user_id) VALUES (%s, %s)",
                (task, current_user())
            )

            connection.commit()
            return f"Task added: {task}"

        elif action == "list":

            cursor.execute(
                "SELECT id, task, completed FROM tasks WHERE user_id = %s",
                (current_user(),)
            )

            records = cursor.fetchall()

            if not records:
                return "You have no tasks."

            result = "Your tasks:\n"

            for record in records:
                status = "Completed" if record[2] else "Pending"

                result += (
                    f"{record[0]}. {record[1]} - {status}\n"
                )

            return result

        elif action == "complete":

            cursor.execute(
                "UPDATE tasks SET completed = TRUE WHERE task = %s AND user_id = %s",
                (task, current_user())
            )

            connection.commit()

            if cursor.rowcount > 0:
                return f"Task completed: {task}"

            return "Task not found."

        elif action == "delete":

            cursor.execute(
                "DELETE FROM tasks WHERE task = %s AND user_id = %s",
                (task, current_user())
            )

            connection.commit()

            if cursor.rowcount > 0:
                return f"Task deleted: {task}"

            return "Task not found."

        return "Invalid action."

    except Exception as error:
        connection.rollback()
        return f"Task manager error: {error}"

    finally:
        cursor.close()
        connection.close()
