from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["college_db"]
students = db["students"]

# Display marks before update
print("Before Update:")

before = students.find_one(
    {"_id": 102},
    {
        "_id": 1,
        "name": 1,
        "courses": {
            "$elemMatch": {"course_code": "DA5012H"}
        }
    }
)

print(before)

# Update DA5012H marks to 85
result = students.update_one(
    {
        "_id": 102,
        "courses.course_code": "DA5012H"
    },
    {
        "$set": {
            "courses.$.marks": 85
        }
    }
)

print("\nModified documents:", result.modified_count)

# Display marks after update
print("\nAfter Update:")

after = students.find_one(
    {"_id": 102},
    {
        "_id": 1,
        "name": 1,
        "courses": {
            "$elemMatch": {"course_code": "DA5012H"}
        }
    }
)

print(after)

client.close()
