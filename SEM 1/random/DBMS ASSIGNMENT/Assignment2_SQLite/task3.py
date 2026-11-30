import sqlite3
from collections import defaultdict


# Connect to the SQLite database
conn = sqlite3.connect("assignment2.db")
cursor = conn.cursor()

# Build an adjacency list:
# Key = follow_up course
# Value = list of its direct prerequisites
prerequisites = defaultdict(list)

cursor.execute("""
    SELECT prerequisite, follow_up
    FROM Requires
""")

for prerequisite, follow_up in cursor.fetchall():
    prerequisites[follow_up].append(prerequisite)


# Recursive function to find all prerequisites
def all_prerequisites(course_id):

    # Store visited courses to avoid duplicates and cycles
    visited = {course_id}

    def dfs(current_course):

        # Visit all direct prerequisites of current course
        for prerequisite in prerequisites[current_course]:

            if prerequisite not in visited:
                visited.add(prerequisite)

                # Recursively find prerequisites of this prerequisite
                dfs(prerequisite)

    # Start recursive traversal
    dfs(course_id)

    # Exclude the starting course and return sorted results
    visited.remove(course_id)

    return sorted(visited)


# Test the function
start_course = 5229

result = all_prerequisites(start_course)

print(f"All prerequisites of course {start_course}:")
print(result)

conn.close()
