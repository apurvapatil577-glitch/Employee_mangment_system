import sqlite3

conn = sqlite3.connect("employee.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS employees(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    first_name TEXT,
    email TEXT,
    country TEXT,
    state TEXT,
    city TEXT,
    photo TEXT,
    resume TEXT,
    video TEXT
)
""")

conn.commit()
conn.close()

print("Database Created Successfully")