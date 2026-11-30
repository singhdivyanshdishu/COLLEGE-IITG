import sqlite3

conn = sqlite3.connect("assignment2.db")
cursor = conn.cursor()

# Starting course
start_course = 5229

# Q2(a): Find all direct and indirect prerequisites
query = """
WITH RECURSIVE prereq(course_id) AS (

    -- Base case: Find direct prerequisites
    SELECT prerequisite
    FROM Requires
    WHERE follow_up = :start

    UNION

    -- Recursive step: Find prerequisites of discovered courses
    SELECT r.prerequisite
    FROM Requires AS r
    JOIN prereq AS p
        ON r.follow_up = p.course_id
)

SELECT course_id
FROM prereq
WHERE course_id <> :start
ORDER BY course_id;
"""

cursor.execute(query, {"start": start_course})

print(f"All prerequisites of course {start_course}:")
for row in cursor.fetchall():
    print(row[0])

conn.close()

