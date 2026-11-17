db.students.drop();
db.students.insertMany([
  {
    "_id": "stu_201",
    "username": "novakj",
    "department": "Cybernetics",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36DS2",
        "semester": "Winter",
        "grade": 1.0,
        "credits": 6,
        "completed": true
      },
      {
        "courseCode": "B4M36OSW",
        "semester": "Winter",
        "grade": 2.0,
        "credits": 5,
        "completed": true
      },
      {
        "courseCode": "B4M36PAI",
        "semester": "Winter",
        "grade": 4.0,
        "credits": 6,
        "completed": false
      }
    ]
  },
  {
    "_id": "stu_202",
    "username": "svobodap",
    "department": "Cybernetics",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36DS2",
        "semester": "Winter",
        "grade": 2.0,
        "credits": 5,
        "completed": true
      },
      {
        "courseCode": "B4M36OMO",
        "semester": "Summer",
        "grade": 1.5,
        "credits": 5,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_203",
    "username": "horakm",
    "department": "Cybernetics",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36SAN",
        "semester": "Summer",
        "grade": 2.5,
        "credits": 5,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_204",
    "username": "dvorakm",
    "department": "Computer Science",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36AG1",
        "semester": "Winter",
        "grade": 1.0,
        "credits": 6,
        "completed": true
      },
      {
        "courseCode": "B4M36ZKS",
        "semester": "Summer",
        "grade": 2.0,
        "credits": 6,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_205",
    "username": "cernyk",
    "department": "Computer Science",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36PDB",
        "semester": "Winter",
        "grade": 2.0,
        "credits": 6,
        "completed": true
      },
      {
        "courseCode": "B4M36KBE",
        "semester": "Summer",
        "grade": 1.0,
        "credits": 6,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_206",
    "username": "kralj",
    "department": "Software Engineering",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36EAR",
        "semester": "Winter",
        "grade": 2.5,
        "credits": 5,
        "completed": true
      },
      {
        "courseCode": "B4M36TS1",
        "semester": "Winter",
        "grade": 3.0,
        "credits": 4,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_207",
    "username": "pokornat",
    "department": "Electronics",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36EL1",
        "semester": "Winter",
        "grade": 3.0,
        "credits": 5,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_208",
    "username": "malyp",
    "department": "Robotics",
    "studyProgram": "Bachelor",
    "enrollments": [
      {
        "courseCode": "B0B36PRP",
        "semester": "Winter",
        "grade": 1.0,
        "credits": 6,
        "completed": true
      }
    ]
  },
  {
    "_id": "stu_209",
    "username": "jelinkovaa",
    "department": "Cybernetics",
    "studyProgram": "Master",
    "enrollments": []
  },
  {
    "_id": "stu_210",
    "username": "urbanece",
    "department": "Power Engineering",
    "studyProgram": "Master",
    "enrollments": [
      {
        "courseCode": "B4M36EPE",
        "semester": "Summer",
        "grade": 1.0,
        "credits": 6,
        "completed": false
      }
    ]
  }
]);
