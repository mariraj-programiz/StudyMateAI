"""Run once to add user accounts to the database: python setup_db.py"""
from app.auth import TABLES, query
from app.tools.doc_search import _connect

connection, cursor = _connect()  # creates document_chunks if missing
cursor.close()
connection.close()

query("""CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(30) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL)""", write=True)

for table in TABLES:
    if not query(f"SHOW COLUMNS FROM {table} LIKE 'user_id'"):
        query(f"ALTER TABLE {table} ADD COLUMN user_id INT NULL", write=True)

# Memory keys must be unique per user, not across everyone.
indexes = query("SHOW INDEX FROM user_memories")
for name in {i[2] for i in indexes if not i[1] and i[4] == "memory_key"}:
    if name != "uniq_user_key":
        query(f"ALTER TABLE user_memories DROP INDEX `{name}`", write=True)
if not any(i[2] == "uniq_user_key" for i in query("SHOW INDEX FROM user_memories")):
    query("ALTER TABLE user_memories ADD UNIQUE uniq_user_key (user_id, memory_key)",
          write=True)

# Give existing data to an account (run again after registering).
first = query("SELECT MIN(id) FROM users")[0][0]
if first:
    for table in TABLES:
        query(f"UPDATE {table} SET user_id = %s WHERE user_id IS NULL",
              (first,), write=True)
    print("Existing data assigned to the first account.")
print("Database is ready.")
