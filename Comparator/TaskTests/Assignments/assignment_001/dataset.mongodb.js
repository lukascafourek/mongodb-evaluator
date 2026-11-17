db.students.drop();
db.students.insertMany([
  {
    "_id": "stu_100",
    "username": "kralj",
    "status": "active",
    "email": "jakub.kral@fel.cvut.cz",
    "phone": "+420601111000",
    "address": {
      "city": "Praha",
      "street": "Dejvická 10",
      "zip": "16000"
    },
    "temporaryAddress": {
      "city": "Liberec",
      "zip": "46001"
    },
    "scores": [
      91,
      98,
      93,
      94
    ],
    "completedCredits": 140,
    "extraCredits": 20
  },
  {
    "_id": "stu_101",
    "username": "svobodap",
    "status": "active",
    "email": "petr.svoboda@fel.cvut.cz",
    "phone": "+420602222111",
    "address": {
      "city": "Praha",
      "street": "Technická 2",
      "zip": "16627"
    },
    "temporaryAddress": {
      "city": "České Budějovice",
      "zip": "37001"
    },
    "scores": [
      75,
      95,
      85,
      90
    ],
    "completedCredits": 120,
    "extraCredits": 15
  },
  {
    "_id": "stu_102",
    "username": "novakj",
    "status": "active",
    "email": "jan.novak@fel.cvut.cz",
    "phone": "+420603333222",
    "address": {
      "city": "Brno",
      "street": "Veveří 15",
      "zip": "60200"
    },
    "temporaryAddress": {
      "city": "Zlín",
      "zip": "76001"
    },
    "scores": [
      80,
      90,
      85
    ],
    "completedCredits": 70,
    "extraCredits": 15
  },
  {
    "_id": "stu_103",
    "username": "horakm",
    "status": "active",
    "email": "michal.horak@fel.cvut.cz",
    "phone": "+420604444333",
    "address": {
      "city": "Brno",
      "street": "Kotlářská 8",
      "zip": "60200"
    },
    "temporaryAddress": {
      "city": "Jihlava",
      "zip": "58601"
    },
    "scores": [
      85,
      80,
      90
    ],
    "completedCredits": 70,
    "extraCredits": 15
  },
  {
    "_id": "stu_104",
    "username": "dvorakm",
    "status": "active",
    "email": "martin.dvorak@fel.cvut.cz",
    "phone": "+420605555444",
    "address": {
      "city": "Plzeň",
      "street": "Univerzitní 22",
      "zip": "30100"
    },
    "temporaryAddress": {
      "city": "Ostrava",
      "zip": "70200"
    },
    "scores": [
      79,
      88,
      73,
      82
    ],
    "completedCredits": 100,
    "extraCredits": 10
  },
  {
    "_id": "stu_105",
    "username": "cernyk",
    "status": "active",
    "email": "karel.cerny@fel.cvut.cz",
    "phone": "+420606666555",
    "address": {
      "city": "Olomouc",
      "street": "tř. Svobody 5",
      "zip": "77900"
    },
    "temporaryAddress": {
      "city": "Olomouc",
      "zip": "77900"
    },
    "scores": [
      75,
      82,
      80,
      72,
      78,
      83
    ],
    "completedCredits": 135,
    "extraCredits": 5
  },
  {
    "_id": "stu_106",
    "username": "veselal",
    "status": "active",
    "email": "lucie.vesela@fel.cvut.cz",
    "phone": "+420607777666",
    "address": {
      "city": "Hradec Králové",
      "street": "Gočárova 12",
      "zip": "50002"
    },
    "temporaryAddress": {
      "city": "Pardubice",
      "zip": "53002"
    },
    "scores": [
      70,
      78,
      74,
      72
    ],
    "completedCredits": 95,
    "extraCredits": 10
  },
  {
    "_id": "stu_107",
    "username": "pokornat",
    "status": "active",
    "email": "tereza.pokorna@fel.cvut.cz",
    "phone": "+420608888777",
    "address": {
      "city": "Ústí nad Labem",
      "street": "Mírové nám. 3",
      "zip": "40001"
    },
    "temporaryAddress": {
      "city": "Teplice",
      "zip": "41501"
    },
    "scores": [
      65,
      72,
      68,
      69
    ],
    "completedCredits": 60,
    "extraCredits": 5
  },
  {
    "_id": "stu_108",
    "username": "malyp",
    "status": "inactive",
    "email": "pavel.maly@fel.cvut.cz",
    "phone": "+420609999888",
    "address": {
      "city": "Praha",
      "street": "Karlovo nám. 13",
      "zip": "12000"
    },
    "temporaryAddress": {
      "city": "Kladno",
      "zip": "27201"
    },
    "scores": [
      92,
      88,
      90,
      90
    ],
    "completedCredits": 150,
    "extraCredits": 10
  },
  {
    "_id": "stu_109",
    "username": "jelinkovaa",
    "status": "active",
    "email": "anna.jelinkova@fel.cvut.cz",
    "phone": "+420721111222",
    "address": {
      "city": "Praha",
      "street": "Jugoslávských partyzánů 3",
      "zip": "16000"
    },
    "temporaryAddress": {
      "city": "Beroun",
      "zip": "26601"
    },
    "scores": [],
    "completedCredits": 150,
    "extraCredits": 20
  },
  {
    "_id": "stu_110",
    "username": "urbanece",
    "status": "active",
    "email": "eduard.urbanec@fel.cvut.cz",
    "phone": "+420722333444",
    "address": {
      "city": "Praha",
      "street": "Thákurova 7",
      "zip": "16629"
    },
    "temporaryAddress": {
      "city": "Kolín",
      "zip": "28002"
    },
    "completedCredits": 30,
    "extraCredits": 0
  }
]);
