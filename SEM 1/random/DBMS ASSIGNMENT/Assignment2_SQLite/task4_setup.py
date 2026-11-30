
import sqlite3
import shutil
import os

original_db = "assignment2.db"
cycle_db = "assignment2_cycle.db"

# Remove an older test copy, if it exists
if os.path.exists(cycle_db):
    os.remove(cycle_db)

# Copy the original database
shutil.copy2(original_db, cycle_db)

# Connect to the copied database
conn = sqlite3.connect(cycle_db)
cursor = conn.cursor()

# Enable foreign-key enforcement
cursor.execute("PRAGMA foreign_keys = ON")

# Add an edge that creates a cycle
cursor.execute("""
    INSERT INTO Requires (prerequisite, follow_up)
    VALUES (?, ?)
""", (5229, 5001))

conn.commit()

# Display the updated relationships
print("Requires table in cycle-test database:")
cursor.execute("""
    SELECT prerequisite, follow_up
    FROM Requires
    ORDER BY prerequisite, follow_up
""")

for row in cursor.fetchall():
    print(row)

# Verify the number of relationships
cursor.execute("SELECT COUNT(*) FROM Requires")
print("\nTotal relationships:", cursor.fetchone()[0])

conn.close()

