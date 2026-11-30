
import sqlite3
from collections import defaultdict


def test_database(database_name):

    conn = sqlite3.connect(database_name)
    cursor = conn.cursor()

    # Q2(a): Find all prerequisites
    prerequisite_query = """
    WITH RECURSIVE prereq(course_id) AS (
        -- Base case: Direct prerequisites
        SELECT prerequisite
        FROM Requires
        WHERE follow_up = :start

        UNION

        -- Recursive step: Indirect prerequisites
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

    # Q2(b): Find all dependent courses
    dependent_query = """
    WITH RECURSIVE dependents(course_id) AS (
        -- Base case: Direct dependent courses
        SELECT follow_up
        FROM Requires
        WHERE prerequisite = :start

        UNION

        -- Recursive step: Indirect dependent courses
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

    # Build adjacency list from SQLite
    prerequisites = defaultdict(list)

    cursor.execute("""
        SELECT prerequisite, follow_up
        FROM Requires
    """)

    for prerequisite, follow_up in cursor.fetchall():
        prerequisites[follow_up].append(prerequisite)

    # Recursive Python function
    def all_prerequisites(course_id):

        visited = {course_id}

        def dfs(current_course):

            for prerequisite in prerequisites[current_course]:

                if prerequisite not in visited:
                    visited.add(prerequisite)
                    dfs(prerequisite)

        dfs(course_id)

        visited.remove(course_id)
        return sorted(visited)

    # Test all three starting courses
    test_courses = [5229, 5001, 5999]

    print("\nDatabase:", database_name)

    for course in test_courses:

        cursor.execute(prerequisite_query, {"start": course})
        sql_prerequisites = [row[0] for row in cursor.fetchall()]

        cursor.execute(dependent_query, {"start": course})
        dependents = [row[0] for row in cursor.fetchall()]

        python_prerequisites = all_prerequisites(course)

        print(f"\nStarting course: {course}")
        print("SQL prerequisites:   ", sql_prerequisites)
        print("Python prerequisites:", python_prerequisites)
        print("Dependent courses:   ", dependents)
        print(
            "Python and SQL match:",
            python_prerequisites == sql_prerequisites
        )

    conn.close()


# Test the original database
test_database("assignment2_cycle.db")
