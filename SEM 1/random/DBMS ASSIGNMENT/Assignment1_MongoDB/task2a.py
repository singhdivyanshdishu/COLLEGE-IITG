from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["college_db"]
students = db["students"]

result = students.find(
    {
        "department": "DSAI",
        "institute": "IIT Guwahati"
    },
    {
        "_id": 0,
        "name": 1,
        "address.city": 1
    }
)

print("DSAI Students studying at IIT Guwahati:")

for student in result:
    print(student)

client.close()
