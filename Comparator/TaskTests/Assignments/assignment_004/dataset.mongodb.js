db.students.drop();
db.students.insertMany([
  {
    "_id": "stu_400",
    "username": "kralj",
    "status": "active",
    "email": "jakub.kral@fel.cvut.cz",
    "phone": "+420601111000",
    "department": "Computer Science",
    "gpa": 1.15,
    "contact": {
      "city": "Praha",
      "zip": "16000",
      "office": "E-301"
    },
    "certifications": [
      {
        "name": "MongoDB Developer",
        "level": "Advanced",
        "score": 96
      },
      {
        "name": "Kubernetes Admin",
        "level": "Advanced",
        "score": 92
      }
    ],
    "examScores": [
      88,
      91,
      95,
      98
    ]
  },
  {
    "_id": "stu_401",
    "username": "svobodap",
    "status": "active",
    "email": "petr.svoboda@fel.cvut.cz",
    "phone": "+420602222111",
    "department": "Computer Science",
    "gpa": 1.35,
    "contact": {
      "city": "Praha",
      "zip": "16627",
      "office": "E-204"
    },
    "certifications": [
      {
        "name": "MongoDB Developer",
        "level": "Advanced",
        "score": 90
      },
      {
        "name": "Docker Associate",
        "level": "Basic",
        "score": 84
      }
    ],
    "examScores": [
      76,
      82,
      91,
      89
    ]
  },
  {
    "_id": "stu_402",
    "username": "novakj",
    "status": "active",
    "email": "jan.novak@fel.cvut.cz",
    "phone": "+420603333222",
    "department": "Cybernetics",
    "gpa": 1.5,
    "contact": {
      "city": "Brno",
      "zip": "60200",
      "office": "B-105"
    },
    "certifications": [
      {
        "name": "ROS2 Navigation",
        "level": "Advanced",
        "score": 88
      }
    ],
    "examScores": [
      75,
      80,
      85,
      90
    ]
  },
  {
    "_id": "stu_403",
    "username": "horakm",
    "status": "active",
    "email": "michal.horak@fel.cvut.cz",
    "phone": "+420604444333",
    "department": "Cybernetics",
    "gpa": 1.5,
    "contact": {
      "city": "Brno",
      "zip": "60200",
      "office": "B-108"
    },
    "certifications": [
      {
        "name": "Industrial PLC",
        "level": "Advanced",
        "score": 88
      }
    ],
    "examScores": [
      70,
      78,
      85,
      90
    ]
  },
  {
    "_id": "stu_404",
    "username": "dvorakm",
    "status": "active",
    "email": "martin.dvorak@fel.cvut.cz",
    "phone": "+420605555444",
    "department": "Software Engineering",
    "gpa": 1.75,
    "contact": {
      "city": "Plzeň",
      "zip": "30100",
      "office": "S-412"
    },
    "certifications": [
      {
        "name": "AWS Architect",
        "level": "Advanced",
        "score": 86
      },
      {
        "name": "Terraform Associate",
        "level": "Intermediate",
        "score": 80
      }
    ],
    "examScores": [
      72,
      79,
      84,
      86
    ]
  },
  {
    "_id": "stu_405",
    "username": "cernyk",
    "status": "active",
    "email": "karel.cerny@fel.cvut.cz",
    "phone": "+420606666555",
    "department": "Software Engineering",
    "gpa": 1.9,
    "contact": {
      "city": "Olomouc",
      "zip": "77900",
      "office": "S-110"
    },
    "certifications": [
      {
        "name": "Spring Professional",
        "level": "Advanced",
        "score": 85
      }
    ],
    "examScores": [
      68,
      74,
      80,
      82
    ]
  },
  {
    "_id": "stu_406",
    "username": "veselal",
    "status": "active",
    "email": "lucie.vesela@fel.cvut.cz",
    "phone": "+420607777666",
    "department": "Computer Science",
    "gpa": 1.4,
    "contact": {
      "city": "Hradec Králové",
      "zip": "50002",
      "office": "E-102"
    },
    "certifications": [
      {
        "name": "MongoDB Developer",
        "level": "Advanced",
        "score": 70
      },
      {
        "name": "GitLab Fundamentals",
        "level": "Basic",
        "score": 95
      }
    ],
    "examScores": [
      80,
      84,
      88,
      92
    ]
  },
  {
    "_id": "stu_407",
    "username": "pokornat",
    "status": "active",
    "email": "tereza.pokorna@fel.cvut.cz",
    "phone": "+420608888777",
    "department": "Electronics",
    "gpa": 2.2,
    "contact": {
      "city": "Ústí nad Labem",
      "zip": "40001",
      "office": "L-201"
    },
    "certifications": [
      {
        "name": "Embedded C",
        "level": "Advanced",
        "score": 89
      }
    ],
    "examScores": [
      60,
      65,
      70,
      72
    ]
  },
  {
    "_id": "stu_408",
    "username": "malyp",
    "status": "inactive",
    "email": "pavel.maly@fel.cvut.cz",
    "phone": "+420609999888",
    "department": "Computer Science",
    "gpa": 1.25,
    "contact": {
      "city": "Praha",
      "zip": "12000",
      "office": "E-305"
    },
    "certifications": [
      {
        "name": "Cybersecurity Expert",
        "level": "Advanced",
        "score": 94
      }
    ],
    "examScores": [
      85,
      89,
      92,
      95
    ]
  }
]);
