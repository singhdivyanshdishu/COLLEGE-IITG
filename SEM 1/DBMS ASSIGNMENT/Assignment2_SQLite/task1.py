import sqlite3

# Connect to SQLite database (creates the file if it does not exist)
conn = sqlite3.connect("assignment2.db")
cursor = conn.cursor()

# Enable foreign-key enforcement
cursor.execute("PRAGMA foreign_keys = ON")

# Drop existing tables to allow clean execution
cursor.execute("DROP TABLE IF EXISTS Requires")
cursor.execute("DROP TABLE IF EXISTS Course")

# Create Course table
cursor.execute("""
    CREATE TABLE Course (
        course_id INTEGER PRIMARY KEY
    )
""")

# Create Requires table
cursor.execute("""
    CREATE TABLE Requires (
        prerequisite INTEGER,
        follow_up INTEGER,
        PRIMARY KEY (prerequisite, follow_up),
        FOREIGN KEY (prerequisite) REFERENCES Course(course_id),
        FOREIGN KEY (follow_up) REFERENCES Course(course_id)
    )
""")

# Insert the supplied course IDs
courses = [
    (5001,), (5041,), (5043,), (5049,),
    (5052,), (5216,), (5229,), (5999,)
]

cursor.executemany(
    "INSERT INTO Course (course_id) VALUES (?)",
    courses
)

# Insert the seven prerequisite relationships
requires = [
    (5001, 5041),
    (5001, 5043),
    (5001, 5049),
    (5041, 5216),
    (5043, 5052),
    (5041, 5052),
    (5052, 5229)
]

cursor.executemany(
    """
    INSERT INTO Requires (prerequisite, follow_up)
    VALUES (?, ?)
    """,
    requires
)

# Commit all changes
conn.commit()

# Display Course table
print("Course Table:")
cursor.execute("SELECT * FROM Course ORDER BY course_id")
for row in cursor.fetchall():
    print(row)

# Display Requires table
print("\nRequires Table:")
cursor.execute("""
    SELECT prerequisite, follow_up
    FROM Requires
    ORDER BY prerequisite, follow_up
""")
for row in cursor.fetchall():
    print(row)

# Display SQLite and Python versions
print("\nSQLite version:", sqlite3.sqlite_version)
print("Python version:", __import__("sys").version.split()[0])

conn.close()

