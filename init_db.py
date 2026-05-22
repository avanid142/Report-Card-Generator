import sqlite3

conn = sqlite3.connect("database.db")

conn.execute("DROP TABLE IF EXISTS marks")
conn.execute("DROP TABLE IF EXISTS students")

conn.execute("""
CREATE TABLE students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    college TEXT,
    department TEXT,
    name TEXT,
    roll TEXT,
    total INTEGER,
    average REAL,
    grade TEXT
)
""")

conn.execute("""
CREATE TABLE marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject_name TEXT,
    score INTEGER,
    FOREIGN KEY(student_id) REFERENCES students(id)
)
""")

conn.close()
print("Database created successfully!")