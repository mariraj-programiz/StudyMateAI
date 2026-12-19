from app.database import get_db_connection

db = get_db_connection()

if db:
    print("StudyMate MySQL Connected Successfully!")
    db.close()
else:
    print("Database Connection Failed!")