import sqlite3

conn = sqlite3.connect("assignment2.db")
cursor = conn.cursor()

# Starting course
start_course = 5001

# Q2(b): Find all direct and indirect dependent courses
query = """
WITH RECURSIVE dependents(course_id) AS (

    -- Base case: Find direct dependent courses
    SELECT follow_up
    FROM Requires
    WHERE prerequisite = :start

    UNION

    -- Recursive step: Find dependents of discovered courses
    SELECT r.follow_up
    FROM Requires AS r
    JOIN dependents AS d
        ON r.prerequisite = d.course_id
)

SELECT course_id
FROM dependents
WHERE course_id <> :start
ORDER BY course_id;
"""

cursor.execute(query, {"start": start_course})

print(f"All courses dependent on {start_course}:")
for row in cursor.fetchall():
    print(row[0])

conn.close()
