from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["college_db"]
students = db["students"]

# Temporary student document
temp_student = {
    "_id": 999,
    "name": "Temporary Student",
    "department": "DSAI",
    "institute": "IIT Guwahati",
    "address": {
        "city": "Guwahati",
        "pin": 781001
    },
    "courses": [
        {
            "course_code": "DA5012H",
            "title": "Databases",
            "credits": 4,
            "marks": 80
        }
    ]
}

# Insert temporary student
students.insert_one(temp_student)

print("Temporary student inserted:")
print(students.find_one({"_id": 999}))

# Delete temporary student
result = students.delete_one({"_id": 999})

print("\nDeleted documents:", result.deleted_count)

# Verify deletion
verification = students.find_one({"_id": 999})

if verification is None:
    print("Verification: Temporary student successfully deleted.")
else:
    print("Verification: Temporary student still exists.")

client.close()
