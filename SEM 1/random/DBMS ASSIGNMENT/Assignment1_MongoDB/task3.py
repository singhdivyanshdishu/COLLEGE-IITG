from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["college_db"]
students = db["students"]

pipeline = [
    {
        "$unwind": "$courses"
    },
    {
        "$group": {
            "_id": "$courses.course_code",
            "enrollment_count": {"$sum": 1},
            "average_marks": {"$avg": "$courses.marks"}
        }
    },
    {
        "$match": {
            "enrollment_count": {"$gte": 3}
        }
    },
    {
        "$sort": {
            "average_marks": -1,
            "_id": 1
        }
    },
    {
        "$project": {
            "_id": 0,
            "course_code": "$_id",
            "enrollment_count": 1,
            "average_marks": {"$round": ["$average_marks", 2]}
        }
    }
]

result = students.aggregate(pipeline)

print("Course-wise Enrollment and Average Marks:")

for course in result:
    print(course)

client.close()
