from pymongo import MongoClient

# 1. Connect to MongoDB server
client = MongoClient("mongodb://localhost:27017/")

# 2. Create/select database and collection
db = client["college_db"]
students = db["students"]

# 3. Student records
student_data = [
    {
        "_id": 101,
        "name": "Aarav Sharma",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 82},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 91},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 78}
        ]
    },
    {
        "_id": 102,
        "name": "Ananya Das",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 68},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 88},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 74}
        ]
    },
    {
        "_id": 103,
        "name": "Rohan Mehta",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 76},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 84},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 80}
        ]
    },
    {
        "_id": 104,
        "name": "Priya Nair",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 89},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 77},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 86}
        ]
    },
    {
        "_id": 105,
        "name": "Ishita Roy",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 71},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 80},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 69}
        ]
    },
    {
        "_id": 106,
        "name": "Kabir Verma",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 93},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 81},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 90}
        ]
    },
    {
        "_id": 107,
        "name": "Meera Iyer",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 79},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 95},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 83}
        ]
    },
    {
        "_id": 108,
        "name": "Aditya Rao",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 73},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 90},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 82}
        ]
    },
    {
        "_id": 109,
        "name": "Sana Khan",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 87},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 89},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 92}
        ]
    },
    {
        "_id": 110,
        "name": "Vikram Singh",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 75},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 72},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 88}
        ]
    },
    {
        "_id": 111,
        "name": "Diya Patel",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 66},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 70},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 91}
        ]
    },
    {
        "_id": 112,
        "name": "Arjun Bose",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 84},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 86},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 79}
        ]
    },
    {
        "_id": 113,
        "name": "Nisha Gupta",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 90},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 92},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 85}
        ]
    },
    {
        "_id": 114,
        "name": "Rahul Menon",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 77},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 79},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 81}
        ]
    },
    {
        "_id": 115,
        "name": "Tara Dutta",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 81},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 87},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 76}
        ]
    },
    {
        "_id": 116,
        "name": "Dev Malhotra",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 72},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 87},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 90}
        ]
    },
    {
        "_id": 117,
        "name": "Pooja Sen",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 88},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 83},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 94}
        ]
    },
    {
        "_id": 118,
        "name": "Karan Joshi",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Shillong", "pin": 793001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 92},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 75},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 89}
        ]
    },
    {
        "_id": 119,
        "name": "Simran Kaur",
        "department": "DSAI",
        "institute": "IIT Guwahati",
        "address": {"city": "Jorhat", "pin": 785001},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 74},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 79},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 68}
        ]
    },
    {
        "_id": 120,
        "name": "Manav Kapoor",
        "department": "CSE",
        "institute": "IIT Guwahati",
        "address": {"city": "Guwahati", "pin": 781039},
        "courses": [
            {"course_code": "DA5012H", "title": "Databases", "credits": 4, "marks": 86},
            {"course_code": "DA5101H", "title": "Machine Learning", "credits": 3, "marks": 90},
            {"course_code": "DA5102H", "title": "Data Structures and Algorithms", "credits": 4, "marks": 87}
        ]
    }
]

# 4. Validate the student data
for student in student_data:
    course_codes = [course["course_code"] for course in student["courses"]]

    # Ensure no duplicate course codes for a student
    assert len(course_codes) == len(set(course_codes))

    for course in student["courses"]:
        # Marks must be between 0 and 100
        assert 0 <= course["marks"] <= 100

        # Credits must be positive integers
        assert isinstance(course["credits"], int) and course["credits"] > 0

# 5. Insert the records into MongoDB
students.delete_many({})  # Clear old records if this script is rerun
result = students.insert_many(student_data)

print("Database:", db.name)
print("Collection:", students.name)
print("Total documents inserted:", len(result.inserted_ids))

client.close()
