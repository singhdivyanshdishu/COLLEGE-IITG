from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["college_db"]
students = db["students"]

result = students.find(
    {
        "courses": {
            "$elemMatch": {
                "course_code": "DA5012H",
                "marks": {"$gte": 75}
            }
        }
    },
    {
        "_id": 1,
        "name": 1,
        "courses": {
            "$elemMatch": {
                "course_code": "DA5012H",
                "marks": {"$gte": 75}
            }
        }
    }
)

print("Students scoring at least 75 in DA5012H:")

for student in result:
    print(student)

client.close()

