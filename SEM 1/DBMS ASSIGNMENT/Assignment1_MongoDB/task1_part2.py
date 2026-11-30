from pymongo import MongoClient
from pprint import pprint

# Connect to MongoDB
client = MongoClient("mongodb://localhost:27017/")

# Access database and collection
db = client["college_db"]
students = db["students"]

# Retrieve student with roll number 101
student = students.find_one({"_id": 101})

# Display the stored document
print("Stored Student Document:")
pprint(student)

client.close()
