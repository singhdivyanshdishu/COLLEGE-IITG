from pymongo import MongoClient
import json
import os

# Connect to the local MongoDB server
client = MongoClient("mongodb://localhost:27017/")

# Access the database and collection
db = client["college_db"]
students = db["students"]

# Create the Database folder if it does not exist
os.makedirs("Database", exist_ok=True)

# Retrieve all student documents
student_data = list(students.find())

# Export documents to a JSON file
with open("Database/college_db_students.json", "w") as file:
    json.dump(student_data, file, indent=4)

print("Database exported successfully!")
print("Total documents exported:", len(student_data))
print("Output: Database/college_db_students.json")

client.close()
