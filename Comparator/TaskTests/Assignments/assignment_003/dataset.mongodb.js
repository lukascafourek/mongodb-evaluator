db.students.drop();
db.students.insertMany([
  {
    "_id": "stu_300",
    "username": "kralj",
    "status": "active",
    "department": "Computer Science",
    "thesisId": "th_00",
    "bonusPoints": 10
  },
  {
    "_id": "stu_301",
    "username": "svobodap",
    "status": "active",
    "department": "Computer Science",
    "thesisId": "th_01",
    "bonusPoints": 12
  },
  {
    "_id": "stu_302",
    "username": "novakj",
    "status": "active",
    "department": "Cybernetics",
    "thesisId": "th_02",
    "bonusPoints": 10
  },
  {
    "_id": "stu_303",
    "username": "horakm",
    "status": "active",
    "department": "Cybernetics",
    "thesisId": "th_03",
    "bonusPoints": 10
  },
  {
    "_id": "stu_304",
    "username": "dvorakm",
    "status": "active",
    "department": "Computer Science",
    "thesisId": "th_04",
    "bonusPoints": 8
  },
  {
    "_id": "stu_305",
    "username": "cernyk",
    "status": "active",
    "department": "Software Engineering",
    "thesisId": "th_05",
    "bonusPoints": 15
  },
  {
    "_id": "stu_306",
    "username": "veselal",
    "status": "active",
    "department": "Software Engineering",
    "thesisId": "th_06",
    "bonusPoints": 5
  },
  {
    "_id": "stu_307",
    "username": "pokornat",
    "status": "active",
    "department": "Computer Science",
    "thesisId": "th_07",
    "bonusPoints": 14
  },
  {
    "_id": "stu_308",
    "username": "malyp",
    "status": "inactive",
    "department": "Computer Science",
    "thesisId": "th_08",
    "bonusPoints": 20
  },
  {
    "_id": "stu_309",
    "username": "urbanece",
    "status": "active",
    "department": "Cybernetics",
    "thesisId": "th_99",
    "bonusPoints": 10
  }
]);
db.theses.drop();
db.theses.insertMany([
  {
    "_id": "th_00",
    "thesisCode": "DP-2026-00",
    "title": "Distributed Consensus in Edge Computing",
    "supervisor": "prof. Ing. Pavel Kuchar, DrSc.",
    "department": "Computer Science",
    "status": "approved",
    "reviewScores": [
      96,
      98,
      94
    ],
    "basePoints": 90
  },
  {
    "_id": "th_01",
    "thesisCode": "DP-2026-01",
    "title": "Automated Evaluation of NoSQL Queries",
    "supervisor": "Ing. Jan Marek, Ph.D.",
    "department": "Computer Science",
    "status": "approved",
    "reviewScores": [
      88,
      94,
      91
    ],
    "basePoints": 85
  },
  {
    "_id": "th_02",
    "thesisCode": "DP-2026-02",
    "title": "Robotic Path Planning in Dynamic Environments",
    "supervisor": "doc. Ing. Tomas Vacek, Ph.D.",
    "department": "Cybernetics",
    "status": "approved",
    "reviewScores": [
      85,
      90,
      80
    ],
    "basePoints": 75
  },
  {
    "_id": "th_03",
    "thesisCode": "DP-2026-03",
    "title": "Deep Reinforcement Learning for Drone Control",
    "supervisor": "doc. Ing. Tomas Vacek, Ph.D.",
    "department": "Cybernetics",
    "status": "approved",
    "reviewScores": [
      80,
      85,
      90
    ],
    "basePoints": 75
  },
  {
    "_id": "th_04",
    "thesisCode": "DP-2026-04",
    "title": "Neural Network Hardware Accelerators on FPGA",
    "supervisor": "Ing. Marie Prochazkova, Ph.D.",
    "department": "Cybernetics",
    "status": "approved",
    "reviewScores": [
      78,
      86,
      82
    ],
    "basePoints": 80
  },
  {
    "_id": "th_05",
    "thesisCode": "DP-2026-05",
    "title": "Microservice Observability and Distributed Tracing",
    "supervisor": "Ing. Jan Marek, Ph.D.",
    "department": "Software Engineering",
    "status": "approved",
    "reviewScores": [
      77,
      81,
      77
    ],
    "basePoints": 70
  },
  {
    "_id": "th_06",
    "thesisCode": "DP-2026-06",
    "title": "Automated UI Testing with Playwright",
    "supervisor": "Ing. Jan Marek, Ph.D.",
    "department": "Software Engineering",
    "status": "approved",
    "reviewScores": [
      72,
      76,
      74
    ],
    "basePoints": 65
  },
  {
    "_id": "th_07",
    "thesisCode": "DP-2026-07",
    "title": "Zero-Knowledge Proofs in Identity Management",
    "supervisor": "Ing. Marie Prochazkova, Ph.D.",
    "department": "Computer Science",
    "status": "draft",
    "reviewScores": [
      92,
      94,
      90
    ],
    "basePoints": 88
  },
  {
    "_id": "th_08",
    "thesisCode": "DP-2026-08",
    "title": "High-Performance Graph Databases",
    "supervisor": "prof. Ing. Pavel Kuchar, DrSc.",
    "department": "Computer Science",
    "status": "approved",
    "reviewScores": [
      95,
      91,
      93
    ],
    "basePoints": 85
  }
]);
