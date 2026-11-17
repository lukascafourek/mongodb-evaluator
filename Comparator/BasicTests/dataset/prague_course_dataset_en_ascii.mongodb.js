// prague_course_dataset_en_ascii.mongodb.js
// Dataset: 2 collections: 20 subjects and 40 students.
// Collections:
//   - students
//   - subjects
//
// Notes:
// - Field names and domain terms are in English.
// - Values are Czech or neutral and realistic.
// - The dataset is intentionally semi-structured.
// - Students reference subjects by courseCode.
// - Some fields are arrays in some documents, single values in others, and missing in some documents.

db.students.drop();
db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "subj-001",
    courseCode: "CTU-DBS-101",
    title: "Database Systems",
    department: "Department of Computer Science",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter", "summer"],
    prerequisites: ["CTU-PRG-100"],
    tags: ["databases", "SQL", "data modelling"],
    instructors: [
      { name: "Eva Kralova", role: "lecturer", email: "eva.kralova@cvut.cz" },
      { name: "Marek Dvorak", role: "lab tutor", email: "marek.dvorak@cvut.cz" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Monday", time: "10:00", room: "T2:C3-55" }],
      labs: [{ day: "Wednesday", time: "14:30", room: "T2:C4-112" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "semester project", weight: 30 },
        { type: "midterm test", weight: 20 },
        { type: "final exam", weight: 50 }
      ]
    }
  },
  {
    _id: "subj-002",
    courseCode: "CTU-MDB-201",
    title: "MongoDB and Document Databases",
    department: "Department of Computer Science",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Master",
    semesterOffered: "summer",
    prerequisites: ["CTU-DBS-101"],
    tags: ["MongoDB", "NoSQL", "aggregation"],
    instructors: [
      { name: "Tomas Horak", role: "lecturer", email: "tomas.horak@cvut.cz" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Tuesday", time: "12:45", room: "T2:C3-132" }],
      labs: [
        { day: "Thursday", time: "09:15", room: "T2:C4-205" },
        { day: "Friday", time: "11:00", room: "T2:C4-205" }
      ]
    },
    assessment: {
      exam: true,
      components: [
        { type: "query assignment", weight: 40 },
        { type: "oral exam", weight: 20 },
        { type: "final test", weight: 40 }
      ]
    },
    resources: ["MongoDB manual", "course Git repository"]
  },
  {
    _id: "subj-003",
    courseCode: "CTU-AI-210",
    title: "Introduction to Artificial Intelligence",
    department: "Department of Cybernetics",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter"],
    prerequisites: ["CTU-MTH-120", "CTU-PRG-100"],
    tags: ["AI", "search", "knowledge representation"],
    instructors: [
      { name: "Lenka Vesela", role: "lecturer", office: "Charles Square E-421" },
      { name: "Ondrej Maly", role: "teaching assistant" }
    ],
    schedule: {
      campus: "Charles Square",
      lectures: [{ day: "Wednesday", time: "09:15", room: "KN:E-301" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "homework", weight: 35 },
        { type: "project", weight: 25 },
        { type: "exam", weight: 40 }
      ]
    }
  },
  {
    _id: "subj-004",
    courseCode: "CTU-ML-310",
    title: "Machine Learning",
    department: "Department of Cybernetics",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    language: "English",
    level: "Master",
    semesterOffered: "winter",
    prerequisites: ["CTU-AI-210", "CTU-STA-220"],
    tags: ["machine learning", "classification", "regression"],
    instructors: { name: "Pavel Cerny", role: "lecturer", email: "pavel.cerny@cvut.cz" },
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Thursday", time: "15:00", room: "T2:D2-256" }],
      labs: [{ day: "Friday", time: "08:00", room: "T2:D3-90" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "notebook assignments", weight: 30 },
        { type: "team project", weight: 30 },
        { type: "written exam", weight: 40 }
      ]
    }
  },
  {
    _id: "subj-005",
    courseCode: "CTU-NLP-330",
    title: "Natural Language Processing",
    department: "Department of Computer Science",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Master",
    semesterOffered: ["summer"],
    prerequisites: "CTU-ML-310",
    tags: ["NLP", "text mining", "language models"],
    instructors: [
      { name: "Barbora Simkova", role: "lecturer" },
      { name: "Jan Pospisil", role: "seminar tutor" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Monday", time: "16:15", room: "T2:C3-52" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "paper review", weight: 25 },
        { type: "implementation project", weight: 50 },
        { type: "presentation", weight: 25 }
      ]
    },
    resources: "ACL Anthology reading list"
  },
  {
    _id: "subj-006",
    courseCode: "CTU-WEB-150",
    title: "Web Application Development",
    department: "Department of Software Engineering",
    faculty: "Faculty of Information Technology",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter", "summer"],
    prerequisites: ["CTU-PRG-100"],
    tags: ["web", "frontend", "backend"],
    instructors: [
      { name: "David Svoboda", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      labs: [{ day: "Tuesday", time: "16:15", room: "FIT-TH:A-104" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "web project", weight: 70 },
        { type: "code review", weight: 30 }
      ]
    }
  },
  {
    _id: "subj-007",
    courseCode: "CTU-PRG-100",
    title: "Programming Fundamentals",
    department: "Department of Computer Science",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter"],
    tags: ["programming", "Python", "algorithms"],
    instructors: [
      { name: "Milan Novotny", role: "lecturer" },
      { name: "Petra Bendova", role: "lab tutor" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Tuesday", time: "08:00", room: "T2:C2-82" }],
      labs: [{ day: "Thursday", time: "10:00", room: "T2:C4-101" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "weekly labs", weight: 30 },
        { type: "programming test", weight: 30 },
        { type: "final exam", weight: 40 }
      ]
    }
  },
  {
    _id: "subj-008",
    courseCode: "CTU-MTH-120",
    title: "Discrete Mathematics",
    department: "Department of Mathematics",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    language: "English",
    level: "Bachelor",
    semesterOffered: "winter",
    tags: ["logic", "graphs", "combinatorics"],
    instructors: { name: "Alena Bartosova", role: "lecturer" },
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Friday", time: "09:15", room: "T2:D3-209" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "problem sets", weight: 20 },
        { type: "midterm", weight: 30 },
        { type: "final exam", weight: 50 }
      ]
    }
  },
  {
    _id: "subj-009",
    courseCode: "CTU-STA-220",
    title: "Statistics for Data Science",
    department: "Department of Mathematics",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["summer"],
    prerequisites: ["CTU-MTH-120"],
    tags: ["statistics", "probability", "data analysis"],
    instructors: [
      { name: "Radek Fiala", role: "lecturer", office: "T2:D4-311" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Wednesday", time: "12:45", room: "T2:D2-255" }],
      labs: [{ day: "Wednesday", time: "14:30", room: "T2:D2-255" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "R assignments", weight: 25 },
        { type: "data report", weight: 25 },
        { type: "exam", weight: 50 }
      ]
    }
  },
  {
    _id: "subj-010",
    courseCode: "CTU-CYB-240",
    title: "Cybersecurity Basics",
    department: "Department of Telecommunications",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["summer"],
    prerequisites: ["CTU-NET-180"],
    tags: ["security", "cryptography", "networks"],
    instructors: [
      { name: "Jakub Nemec", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Monday", time: "12:45", room: "T2:B2-115" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "lab tasks", weight: 40 },
        { type: "security essay", weight: 20 },
        { type: "exam", weight: 40 }
      ]
    }
  },
  {
    _id: "subj-011",
    courseCode: "CTU-NET-180",
    title: "Computer Networks",
    department: "Department of Telecommunications",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: "winter",
    prerequisites: ["CTU-PRG-100"],
    tags: ["networks", "TCP/IP", "routing"],
    instructors: [
      { name: "Viktor Urban", role: "lecturer" },
      { name: "Lucie Prochazkova", role: "lab tutor" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Thursday", time: "10:00", room: "T2:B2-110" }],
      labs: [{ day: "Friday", time: "12:45", room: "T2:B2-112" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "packet tracing labs", weight: 35 },
        { type: "midterm quiz", weight: 15 },
        { type: "final exam", weight: 50 }
      ]
    }
  },
  {
    _id: "subj-012",
    courseCode: "CTU-SWE-260",
    title: "Software Engineering",
    department: "Department of Software Engineering",
    faculty: "Faculty of Information Technology",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["summer"],
    prerequisites: ["CTU-PRG-100"],
    tags: ["requirements", "UML", "testing"],
    instructors: [
      { name: "Karel Hruby", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Tuesday", time: "14:30", room: "FIT-TH:A-145" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "team analysis", weight: 40 },
        { type: "prototype", weight: 40 },
        { type: "presentation", weight: 20 }
      ]
    }
  },
  {
    _id: "subj-013",
    courseCode: "CTU-UX-170",
    title: "User Experience Design",
    department: "Department of Software Engineering",
    faculty: "Faculty of Information Technology",
    credits: 4,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter"],
    tags: "design",
    instructors: [
      { name: "Tereza Hlavackova", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      studios: [{ day: "Monday", time: "08:00", room: "FIT-TH:B-621" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "user research", weight: 30 },
        { type: "prototype", weight: 40 },
        { type: "portfolio", weight: 30 }
      ]
    }
  },
  {
    _id: "subj-014",
    courseCode: "CTU-ROB-280",
    title: "Robotics Laboratory",
    department: "Department of Control Engineering",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: "summer",
    prerequisites: ["CTU-PRG-100", "CTU-MTH-120"],
    tags: ["robotics", "sensors", "control"],
    instructors: [
      { name: "Martin Krejci", role: "lab coordinator" },
      { name: "Ivana Ruzickova", role: "robotics tutor" }
    ],
    schedule: {
      campus: "Charles Square",
      labs: [
        { day: "Tuesday", time: "10:00", room: "KN:G-112" },
        { day: "Thursday", time: "10:00", room: "KN:G-112" }
      ]
    },
    assessment: {
      exam: false,
      components: [
        { type: "robot challenge", weight: 60 },
        { type: "lab notebook", weight: 25 },
        { type: "demo", weight: 15 }
      ]
    }
  },
  {
    _id: "subj-015",
    courseCode: "CTU-DSG-290",
    title: "Data Visualization",
    department: "Department of Computer Graphics",
    faculty: "Faculty of Electrical Engineering",
    credits: 4,
    language: "English",
    level: "Master",
    semesterOffered: ["summer"],
    prerequisites: ["CTU-STA-220"],
    tags: ["visualization", "dashboards", "D3"],
    instructors: { name: "Sarka Jelinkova", role: "lecturer" },
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Friday", time: "10:00", room: "T2:C3-132" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "visual analytics project", weight: 70 },
        { type: "critique report", weight: 30 }
      ]
    }
  },
  {
    _id: "subj-016",
    courseCode: "CTU-CLD-320",
    title: "Cloud Computing",
    department: "Department of Computer Science",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Master",
    semesterOffered: "winter",
    prerequisites: ["CTU-NET-180", "CTU-SWE-260"],
    tags: ["cloud", "containers", "distributed systems"],
    instructors: [
      { name: "Filip Toman", role: "lecturer" },
      { name: "Nina Blazkova", role: "lab tutor" }
    ],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Thursday", time: "12:45", room: "T2:C2-83" }],
      labs: [{ day: "Thursday", time: "16:15", room: "T2:C4-208" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "cloud deployment", weight: 45 },
        { type: "architecture report", weight: 25 },
        { type: "exam", weight: 30 }
      ]
    }
  },
  {
    _id: "subj-017",
    courseCode: "CTU-ETH-130",
    title: "Ethics in Technology",
    department: "Department of Humanities",
    faculty: "Faculty of Electrical Engineering",
    credits: 3,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter", "summer"],
    tags: ["ethics", "society", "technology policy"],
    instructors: [
      { name: "Marie Dolezalova", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      seminars: [{ day: "Wednesday", time: "16:15", room: "T2:A3-44" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "essay", weight: 50 },
        { type: "seminar discussion", weight: 30 },
        { type: "case study", weight: 20 }
      ]
    }
  },
  {
    _id: "subj-018",
    courseCode: "CTU-PM-200",
    title: "Project Management",
    department: "Department of Economics and Management",
    faculty: "Faculty of Electrical Engineering",
    credits: 4,
    language: "English",
    level: "Bachelor",
    semesterOffered: "summer",
    tags: ["planning", "risk management", "teamwork"],
    instructors: [
      { name: "Lukas Sykora", role: "lecturer" }
    ],
    schedule: {
      campus: "Dejvice",
      seminars: [{ day: "Monday", time: "14:30", room: "T2:A2-61" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "project plan", weight: 35 },
        { type: "risk analysis", weight: 25 },
        { type: "team presentation", weight: 40 }
      ]
    }
  },
  {
    _id: "subj-019",
    courseCode: "CTU-IOT-270",
    title: "Internet of Things",
    department: "Department of Telecommunications",
    faculty: "Faculty of Electrical Engineering",
    credits: 5,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["winter"],
    prerequisites: ["CTU-NET-180"],
    tags: ["IoT", "embedded systems", "MQTT"],
    instructors: [
      { name: "Hana Bilkova", role: "lecturer" },
      { name: "Adam Zelenka", role: "hardware tutor" }
    ],
    schedule: {
      campus: "Dejvice",
      labs: [{ day: "Wednesday", time: "08:00", room: "T2:B2-109" }]
    },
    assessment: {
      exam: true,
      components: [
        { type: "sensor project", weight: 50 },
        { type: "lab tasks", weight: 20 },
        { type: "exam", weight: 30 }
      ]
    }
  },
  {
    _id: "subj-020",
    courseCode: "CTU-LAW-110",
    title: "Data Protection and IT Law",
    department: "Department of Humanities",
    faculty: "Faculty of Electrical Engineering",
    credits: 3,
    language: "English",
    level: "Bachelor",
    semesterOffered: ["summer"],
    tags: ["GDPR", "law", "privacy"],
    instructors: { name: "Veronika Kratochvilova", role: "lecturer" },
    schedule: {
      campus: "Dejvice",
      seminars: [{ day: "Friday", time: "12:45", room: "T2:A3-51" }]
    },
    assessment: {
      exam: false,
      components: [
        { type: "legal brief", weight: 60 },
        { type: "quiz", weight: 40 }
      ]
    }
  }
]);

db.students.insertMany([
  {
    _id: "stu-2024-001",
    studentNumber: "FEE241037",
    firstName: "Anna",
    surname: "Novakova",
    dateOfBirth: "2002-04-18",
    citizenship: "Czech Republic",
    contact: { email: "anna.novakova@student.cvut.cz", phone: "+420 731 204 118" },
    address: { city: "Prague", district: "Vinohrady", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English", "German"],
    interests: ["databases", "hiking", "classical music"],
    enrollments: [
      { courseCode: "CTU-DBS-101", semester: "2023W", status: "passed", grade: "B", points: 84, attempts: 1 },
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "enrolled", attendance: 92 },
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "A", points: 91 }
    ],
    advisor: { name: "Eva Kralova", department: "Department of Computer Science" }
  },
  {
    _id: "stu-2024-002",
    studentNumber: "FEE241052",
    firstName: "Petr",
    "last name": "Svoboda",
    dateOfBirth: "2001-11-09",
    citizenship: "Czech Republic",
    contact: { email: "petr.svoboda@student.cvut.cz" },
    address: { city: "Brno", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cybernetics and Robotics", degree: "Bachelor", year: 3 },
    languages: "English",
    interests: ["robotics", "cycling"],
    enrollments: [
      { courseCode: "CTU-ROB-280", semester: "2024S", status: "passed", grade: "A", points: 93 },
      { courseCode: "CTU-AI-210", semester: "2023W", status: "passed", grade: "B", points: 82 }
    ],
    equipment: { laptop: "Lenovo ThinkPad T14", operatingSystem: "Ubuntu" }
  },
  {
    _id: "stu-2024-003",
    studentNumber: "FIT240118",
    firstName: "Tereza",
    surname: "Kucerova",
    dateOfBirth: "2003-01-27",
    citizenship: "Czech Republic",
    contact: { email: "tereza.kucerova@student.fit.cvut.cz", secondaryEmail: "tereza.kucerova@example.com" },
    address: { city: "Pilsen", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Software Engineering", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English"],
    interests: "UX design",
    enrollments: [
      { courseCode: "CTU-WEB-150", semester: "2024S", status: "passed", grade: "A", points: 95 },
      { courseCode: "CTU-UX-170", semester: "2023W", status: "passed", grade: "B", points: 86 },
      { courseCode: "CTU-SWE-260", semester: "2024S", status: "enrolled", team: "Blue Lynx" }
    ],
    portfolio: { url: "https://portfolio.example.cz/tereza-kucerova", projects: ["community library redesign", "student housing portal"] }
  },
  {
    _id: "stu-2024-004",
    studentNumber: "FEE241079",
    firstName: "Martin",
    surname: "Prochazka",
    dateOfBirth: "2000-08-12",
    citizenship: "Slovakia",
    contact: { email: "martin.prochazka@student.cvut.cz", phone: "+420 604 775 219" },
    address: { city: "Prague", district: "Dejvice", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Science", degree: "Master", year: 1 },
    languages: ["Slovak", "Czech", "English"],
    enrollments: [
      { courseCode: "CTU-ML-310", semester: "2024W", status: "enrolled", attendance: 88 },
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 75 },
      { courseCode: "CTU-NET-180", semester: "2022W", status: "passed", grade: "A", points: 90 }
    ],
    workExperience: [
      { company: "Prague Data Hub", role: "junior backend developer", months: 10 }
    ]
  },
  {
    _id: "stu-2024-005",
    studentNumber: "FEE241084",
    firstName: "Lucie",
    "last name": "Horakova",
    dateOfBirth: "2002-06-02",
    citizenship: "Czech Republic",
    contact: { email: "lucie.horakova@student.cvut.cz" },
    address: { city: "Olomouc", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English", "Spanish"],
    interests: ["data visualization", "photography"],
    enrollments: [
      { courseCode: "CTU-DSG-290", semester: "2024S", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "B", points: 83 }
    ],
    scholarship: { type: "merit", awardedFor: "excellent study results", year: 2024 }
  },
  {
    _id: "stu-2024-006",
    studentNumber: "FEE241096",
    firstName: "Jakub",
    surname: "Nemec",
    dateOfBirth: "2001-02-15",
    citizenship: "Czech Republic",
    contact: { email: "jakub.nemec@student.cvut.cz", phone: "+420 777 119 804" },
    address: { city: "Liberec", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cybersecurity", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    certificates: ["Cisco CCNA Introduction"],
    enrollments: [
      { courseCode: "CTU-CYB-240", semester: "2024S", status: "passed", grade: "B", points: 81 },
      { courseCode: "CTU-NET-180", semester: "2023W", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "C", points: 74 }
    ]
  },
  {
    _id: "stu-2024-007",
    studentNumber: "FIT240141",
    firstName: "Michaela",
    surname: "Fialova",
    dateOfBirth: "2003-09-21",
    citizenship: "Czech Republic",
    contact: { email: "michaela.fialova@student.fit.cvut.cz" },
    address: { city: "Hradec Kralove", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Web and Software Engineering", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English", "French"],
    interests: ["frontend development", "accessibility"],
    enrollments: [
      { courseCode: "CTU-WEB-150", semester: "2024S", status: "passed", grade: "B", points: 85 },
      { courseCode: "CTU-SWE-260", semester: "2024S", status: "enrolled", team: "Green Heron" },
      { courseCode: "CTU-ETH-130", semester: "2023W", status: "passed", grade: "A", points: 96 }
    ],
    volunteering: [
      { organization: "Czechitas", activity: "coding workshop mentor", year: 2023 }
    ]
  },
  {
    _id: "stu-2024-008",
    studentNumber: "FEE241103",
    firstName: "Ondrej",
    surname: "Maly",
    dateOfBirth: "2000-12-03",
    citizenship: "Czech Republic",
    contact: { email: "ondrej.maly@student.cvut.cz" },
    address: { city: "Prague", district: "Karlin", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Artificial Intelligence", degree: "Master", year: 1 },
    languages: ["Czech", "English"],
    interests: ["natural language processing", "jazz"],
    enrollments: [
      { courseCode: "CTU-NLP-330", semester: "2024S", status: "enrolled", project: { title: "Czech news summarizer", repository: "gitlab.cvut.cz/ondrej/news-summary" } },
      { courseCode: "CTU-ML-310", semester: "2023W", status: "passed", grade: "A", points: 90 }
    ],
    publicationInterest: { area: "text classification", preferredVenue: "student research conference" }
  },
  {
    _id: "stu-2024-009",
    studentNumber: "FEE241115",
    firstName: "Barbora",
    "last name": "Simkova",
    dateOfBirth: "2002-03-30",
    citizenship: "Czech Republic",
    contact: { email: "barbora.simkova@student.cvut.cz", phone: "+420 602 440 731" },
    address: { city: "Ceske Budejovice", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English", "Italian"],
    enrollments: [
      { courseCode: "CTU-DBS-101", semester: "2023W", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "B", points: 86 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "passed", grade: "A", points: 91 }
    ],
    clubMemberships: ["Data Science Club", "University Choir"]
  },
  {
    _id: "stu-2024-010",
    studentNumber: "FEE241121",
    firstName: "Viktor",
    surname: "Urban",
    dateOfBirth: "1999-07-07",
    citizenship: "Czech Republic",
    contact: { email: "viktor.urban@student.cvut.cz" },
    address: { city: "Ostrava", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Networks", degree: "Master", year: 2 },
    languages: "Czech",
    certificates: "MikroTik MTCNA",
    enrollments: [
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 81 },
      { courseCode: "CTU-CYB-240", semester: "2023S", status: "passed", grade: "B", points: 80 },
      { courseCode: "CTU-IOT-270", semester: "2023W", status: "passed", grade: "A", points: 93 }
    ],
    internship: { company: "Brno Cloud Services", role: "network operations intern", city: "Brno" }
  },
  {
    _id: "stu-2024-011",
    studentNumber: "FIT240168",
    firstName: "Eliska",
    surname: "Dvorakova",
    dateOfBirth: "2004-01-05",
    citizenship: "Czech Republic",
    contact: { email: "eliska.dvorakova@student.fit.cvut.cz" },
    address: { city: "Pardubice", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Information Systems", degree: "Bachelor", year: 1 },
    languages: ["Czech", "English"],
    enrollments: { courseCode: "CTU-PRG-100", semester: "2024W", status: "enrolled", attendance: 89 },
    orientation: { mentor: "Michaela Fialova", group: "FIT first-year support" }
  },
  {
    _id: "stu-2024-012",
    studentNumber: "FEE241176",
    firstName: "Filip",
    surname: "Toman",
    dateOfBirth: "2000-05-17",
    citizenship: "Czech Republic",
    contact: { email: "filip.toman@student.cvut.cz", phone: "+420 608 991 104" },
    address: { city: "Kladno", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cloud and Distributed Systems", degree: "Master", year: 1 },
    languages: ["Czech", "English", "Polish"],
    interests: ["containers", "distributed databases"],
    enrollments: [
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 95 },
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-NET-180", semester: "2022W", status: "passed", grade: "B", points: 79 }
    ],
    projectWork: [
      { title: "Kubernetes cost monitor", courseCode: "CTU-CLD-320", role: "team lead" }
    ]
  },
  {
    _id: "stu-2024-013",
    studentNumber: "FEE241182",
    firstName: "Nina",
    "last name": "Blazkova",
    dateOfBirth: "2001-10-10",
    citizenship: "Czech Republic",
    contact: { email: "nina.blazkova@student.cvut.cz" },
    address: { city: "Prague", district: "Holesovice", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Data Science", degree: "Master", year: 1 },
    languages: ["Czech", "English", "German"],
    interests: ["data ethics", "visual analytics"],
    enrollments: [
      { courseCode: "CTU-DSG-290", semester: "2024S", status: "passed", grade: "A", points: 96 },
      { courseCode: "CTU-ML-310", semester: "2023W", status: "passed", grade: "B", points: 84 },
      { courseCode: "CTU-ETH-130", semester: "2024S", status: "passed", grade: "A", points: 97 }
    ],
    researchAssistantship: { lab: "Visual Computing Lab", topic: "explainable dashboards" }
  },
  {
    _id: "stu-2024-014",
    studentNumber: "FEE241190",
    firstName: "Adam",
    surname: "Zelenka",
    dateOfBirth: "2002-08-24",
    citizenship: "Czech Republic",
    contact: { email: "adam.zelenka@student.cvut.cz" },
    address: { city: "Zlin", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Internet of Things", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    interests: ["embedded devices", "cycling computers"],
    enrollments: [
      { courseCode: "CTU-IOT-270", semester: "2023W", status: "passed", grade: "A", points: 91 },
      { courseCode: "CTU-CYB-240", semester: "2024S", status: "enrolled", attendance: 78 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "passed", grade: "C", points: 71 }
    ],
    hardwareKits: [
      { name: "ESP32 starter kit", issued: "2023-10-03" },
      { name: "LoRa sensor board", issued: "2024-02-14" }
    ]
  },
  {
    _id: "stu-2024-015",
    studentNumber: "FEE241204",
    firstName: "Hana",
    surname: "Bilkova",
    dateOfBirth: "2003-05-29",
    citizenship: "Czech Republic",
    contact: { email: "hana.bilkova@student.cvut.cz", secondaryEmail: "hana.bilkova@outlook.com" },
    address: { city: "Jihlava", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English"],
    enrollments: [
      { courseCode: "CTU-MTH-120", semester: "2023W", status: "passed", grade: "B", points: 82 },
      { courseCode: "CTU-STA-220", semester: "2024S", status: "enrolled", attendance: 91 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "A", points: 89 }
    ],
    notes: { accessibility: "prefers lecture slides before class" }
  },
  {
    _id: "stu-2024-016",
    studentNumber: "FIT240211",
    firstName: "Karel",
    surname: "Hruby",
    dateOfBirth: "2001-12-18",
    citizenship: "Czech Republic",
    contact: { email: "karel.hruby@student.fit.cvut.cz" },
    address: { city: "Prague", district: "Smichov", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Software Engineering", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    interests: ["requirements engineering", "board games"],
    enrollments: [
      { courseCode: "CTU-SWE-260", semester: "2024S", status: "passed", grade: "B", points: 87 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "passed", grade: "B", points: 82 },
      { courseCode: "CTU-WEB-150", semester: "2023S", status: "passed", grade: "A", points: 93 }
    ],
    teamRoles: [
      { courseCode: "CTU-SWE-260", role: "requirements analyst" }
    ]
  },
  {
    _id: "stu-2024-017",
    studentNumber: "FEE241225",
    firstName: "Sarka",
    "last name": "Jelinkova",
    dateOfBirth: "1999-09-02",
    citizenship: "Czech Republic",
    contact: { email: "sarka.jelinkova@student.cvut.cz", phone: "+420 721 485 333" },
    address: { city: "Prague", district: "Zizkov", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Data Science", degree: "Master", year: 2 },
    languages: ["Czech", "English", "French"],
    interests: ["visualization", "urban data"],
    enrollments: [
      { courseCode: "CTU-NLP-330", semester: "2024S", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-DSG-290", semester: "2023S", status: "passed", grade: "A", points: 95 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "B", points: 81 }
    ],
    thesis: { title: "Visual exploration of Prague public transport delays", supervisor: "Sarka Jelinkova" }
  },
  {
    _id: "stu-2024-018",
    studentNumber: "FEE241239",
    firstName: "Radek",
    surname: "Fiala",
    dateOfBirth: "2000-04-14",
    citizenship: "Czech Republic",
    contact: { email: "radek.fiala@student.cvut.cz" },
    address: { city: "Mlada Boleslav", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Applied Mathematics", degree: "Master", year: 1 },
    languages: ["Czech", "English"],
    interests: ["probability", "football analytics"],
    enrollments: [
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "A", points: 98 },
      { courseCode: "CTU-ML-310", semester: "2024W", status: "enrolled", attendance: 84 },
      { courseCode: "CTU-ETH-130", semester: "2024S", status: "passed", grade: "B", points: 78 }
    ],
    competitionResults: [
      { event: "Student Data Challenge Prague", placement: 2, year: 2023 }
    ]
  },
  {
    _id: "stu-2024-019",
    studentNumber: "FEE241246",
    firstName: "Marie",
    surname: "Dolezalova",
    dateOfBirth: "2002-11-26",
    citizenship: "Czech Republic",
    contact: { email: "marie.dolezalova@student.cvut.cz" },
    address: { city: "Tabor", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Technology and Society", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English"],
    enrollments: [
      { courseCode: "CTU-ETH-130", semester: "2023W", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "A", points: 90 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "enrolled", team: "Policy Lab" }
    ],
    communityWork: { organization: "Prague Digital Inclusion Initiative", role: "volunteer coordinator" }
  },
  {
    _id: "stu-2024-020",
    studentNumber: "FEE241258",
    firstName: "Tomas",
    surname: "Horak",
    dateOfBirth: "2001-01-19",
    citizenship: "Czech Republic",
    contact: { email: "tomas.horak@student.cvut.cz", phone: "+420 733 810 446" },
    address: { city: "Prague", district: "Brevnov", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Science", degree: "Master", year: 1 },
    languages: ["Czech", "English"],
    interests: ["NoSQL databases", "distributed systems"],
    primaryCourseCode: "CTU-MDB-201",
    completedCourseCodes: ["CTU-DBS-101", "CTU-NET-180", "CTU-PRG-100"],
    enrollments: [
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "A", points: 97 },
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 86 }
    ],
    assistantship: { courseCode: "CTU-DBS-101", role: "student lab assistant", semester: "2024W" }
  },
{
    _id: "stu-2024-021",
    studentNumber: "FEE241271",
    firstName: "Veronika",
    surname: "Kratochvilova",
    dateOfBirth: "2002-02-08",
    citizenship: "Czech Republic",
    contact: { email: "veronika.kratochvilova@student.cvut.cz" },
    address: { city: "Prague", district: "Nusle", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Technology and Society", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    interests: ["privacy law", "public speaking"],
    enrollments: [
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "A", points: 95 },
      { courseCode: "CTU-ETH-130", semester: "2023W", status: "passed", grade: "A", points: 90 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "passed", grade: "B", points: 83 }
    ],
    seminarWork: { title: "GDPR obligations for student projects", courseCode: "CTU-LAW-110" }
  },
  {
    _id: "stu-2024-022",
    studentNumber: "FIT240264",
    firstName: "David",
    "last name": "Svoboda",
    dateOfBirth: "2003-07-13",
    citizenship: "Czech Republic",
    contact: { email: "david.svoboda@student.fit.cvut.cz", phone: "+420 605 304 287" },
    address: { city: "Kolin", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Web and Software Engineering", degree: "Bachelor", year: 2 },
    languages: "English",
    interests: ["backend development", "floorball"],
    enrollments: [
      { courseCode: "CTU-WEB-150", semester: "2024S", status: "passed", grade: "A", points: 91 },
      { courseCode: "CTU-SWE-260", semester: "2024S", status: "enrolled", team: "Silver Foxes" }
    ],
    projectLinks: [
      { courseCode: "CTU-WEB-150", url: "https://gitlab.cvut.cz/david-svoboda/timetable-app", type: "repository" }
    ]
  },
  {
    _id: "stu-2024-023",
    studentNumber: "FEE241288",
    firstName: "Alena",
    surname: "Bartosova",
    dateOfBirth: "2001-03-04",
    citizenship: "Czech Republic",
    contact: { email: "alena.bartosova@student.cvut.cz" },
    address: { city: "Usti nad Labem", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Applied Mathematics", degree: "Master", year: 1 },
    languages: ["Czech", "English", "German"],
    enrollments: [
      { courseCode: "CTU-MTH-120", semester: "2022W", status: "passed", grade: "A", points: 97 },
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-ML-310", semester: "2024W", status: "enrolled", attendance: 87 }
    ],
    competitionResults: { event: "Czech Student Mathematics Contest", placement: 3, year: 2022 }
  },
  {
    _id: "stu-2024-024",
    studentNumber: "FEE241294",
    firstName: "Milan",
    surname: "Novotny",
    dateOfBirth: "2004-06-22",
    citizenship: "Czech Republic",
    contact: { email: "milan.novotny@student.cvut.cz" },
    address: { city: "Prague", district: "Modrany", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 1 },
    languages: ["Czech", "English"],
    interests: "programming contests",
    enrollments: { courseCode: "CTU-PRG-100", semester: "2024W", status: "enrolled", attendance: 96 },
    devices: [
      { type: "laptop", model: "Dell XPS 13" },
      { type: "microcontroller kit", model: "Arduino Uno" }
    ]
  },
  {
    _id: "stu-2024-025",
    studentNumber: "FEE241305",
    firstName: "Petra",
    "last name": "Bendova",
    dateOfBirth: "2002-12-11",
    citizenship: "Czech Republic",
    contact: { email: "petra.bendova@student.cvut.cz", secondaryEmail: "petra.bendova@example.cz" },
    address: { city: "Karlovy Vary", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English", "Russian"],
    interests: ["algorithms", "student mentoring"],
    completedCourseCodes: ["CTU-PRG-100", "CTU-MTH-120"],
    enrollments: [
      { courseCode: "CTU-DBS-101", semester: "2024W", status: "enrolled", attendance: 78 },
      { courseCode: "CTU-ETH-130", semester: "2024S", status: "passed", grade: "B", points: 84 }
    ]
  },
  {
    _id: "stu-2024-026",
    studentNumber: "FEE241319",
    firstName: "Krystof",
    surname: "Vlcek",
    dateOfBirth: "2000-09-16",
    citizenship: "Czech Republic",
    contact: { email: "krystof.vlcek@student.cvut.cz", phone: "+420 734 201 987" },
    address: { city: "Prague", district: "Vrsovice", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Science", degree: "Master", year: 2 },
    languages: ["Czech", "English"],
    interests: ["NoSQL databases", "distributed tracing"],
    enrollments: [
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "A", points: 96 },
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 90 },
      { courseCode: "CTU-NLP-330", semester: "2024S", status: "passed", grade: "B", points: 82 }
    ],
    workExperience: [
      { company: "Prague Software Workshop", role: "database intern", months: 8 },
      { company: "Czech Cloud Lab", role: "DevOps assistant", months: 4 }
    ]
  },
  {
    _id: "stu-2024-027",
    studentNumber: "FIT240277",
    firstName: "Ivana",
    surname: "Ruzickova",
    dateOfBirth: "2003-04-03",
    citizenship: "Czech Republic",
    contact: { email: "ivana.ruzickova@student.fit.cvut.cz" },
    address: { city: "Pisek", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Human-Computer Interaction", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English"],
    interests: ["interaction design", "robotics outreach"],
    enrollments: [
      { courseCode: "CTU-UX-170", semester: "2023W", status: "passed", grade: "A", points: 93 },
      { courseCode: "CTU-ROB-280", semester: "2024S", status: "enrolled", attendance: 85 }
    ],
    portfolio: {
      projects: [
        { title: "Museum kiosk prototype", tool: "Figma" },
        { title: "Robot control panel redesign", tool: "React" }
      ]
    }
  },
  {
    _id: "stu-2024-028",
    studentNumber: "FEE241326",
    firstName: "Roman",
    surname: "Kopecky",
    dateOfBirth: "2001-05-25",
    citizenship: "Czech Republic",
    contact: { email: "roman.kopecky@student.cvut.cz" },
    address: { city: "Brno", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cybersecurity", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    certificates: ["Linux Essentials", "Cisco CCNA Introduction"],
    enrollments: [
      { courseCode: "CTU-CYB-240", semester: "2024S", status: "passed", grade: "A", points: 90 },
      { courseCode: "CTU-NET-180", semester: "2023W", status: "passed", grade: "B", points: 86 }
    ],
    labAccess: { networkLab: true, securityLab: true, validUntil: "2025-06-30" }
  },
  {
    _id: "stu-2024-029",
    studentNumber: "FEE241337",
    firstName: "Klara",
    "last name": "Sedlackova",
    dateOfBirth: "2002-10-02",
    citizenship: "Czech Republic",
    contact: { email: "klara.sedlackova@student.cvut.cz" },
    address: { city: "Litomysl", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Data Science", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    interests: ["statistics", "public transport data"],
    enrollments: [
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-DSG-290", semester: "2024S", status: "passed", grade: "B", points: 85 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "enrolled", attendance: 80 }
    ],
    dataProjects: [
      { title: "Regional train delay dashboard", courseCode: "CTU-DSG-290", dataset: "public transport timetable" }
    ]
  },
  {
    _id: "stu-2024-030",
    studentNumber: "FEE241349",
    firstName: "Samuel",
    surname: "Kovac",
    dateOfBirth: "2000-01-28",
    citizenship: "Slovakia",
    contact: { email: "samuel.kovac@student.cvut.cz", phone: "+420 608 204 715" },
    address: { city: "Prague", district: "Bubenec", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Artificial Intelligence", degree: "Master", year: 1 },
    languages: ["Slovak", "Czech", "English"],
    interests: ["machine learning", "ice hockey analytics"],
    primaryCourseCode: "CTU-ML-310",
    enrollments: [
      { courseCode: "CTU-ML-310", semester: "2024W", status: "enrolled", attendance: 93 },
      { courseCode: "CTU-AI-210", semester: "2023W", status: "passed", grade: "A", points: 91 },
      { courseCode: "CTU-STA-220", semester: "2023S", status: "passed", grade: "B", points: 80 }
    ]
  },
  {
    _id: "stu-2024-031",
    studentNumber: "FEE241356",
    firstName: "Natalie",
    surname: "Peskova",
    dateOfBirth: "2003-08-08",
    citizenship: "Czech Republic",
    contact: { email: "natalie.peskova@student.cvut.cz" },
    address: { city: "Trebic", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Internet of Things", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English", "Spanish"],
    interests: ["smart homes", "sensors"],
    enrollments: [
      { courseCode: "CTU-IOT-270", semester: "2024W", status: "enrolled", attendance: 82 },
      { courseCode: "CTU-NET-180", semester: "2023W", status: "passed", grade: "B", points: 78 }
    ],
    hardwareKits: { name: "ESP32 starter kit", issued: "2024-09-19" }
  },
  {
    _id: "stu-2024-032",
    studentNumber: "FIT240289",
    firstName: "Matej",
    surname: "Kral",
    dateOfBirth: "2002-05-06",
    citizenship: "Czech Republic",
    contact: { email: "matej.kral@student.fit.cvut.cz" },
    address: { city: "Prague", district: "Letna", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Information Systems", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    interests: ["business analysis", "testing"],
    enrollments: [
      { courseCode: "CTU-SWE-260", semester: "2024S", status: "passed", grade: "A", points: 90 },
      { courseCode: "CTU-PM-200", semester: "2024S", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-DBS-101", semester: "2023W", status: "passed", grade: "B", points: 81 }
    ],
    teamRoles: "project coordinator"
  },
  {
    _id: "stu-2024-033",
    studentNumber: "FEE241367",
    firstName: "Ema",
    "last name": "Cerna",
    dateOfBirth: "2004-02-19",
    citizenship: "Czech Republic",
    contact: { email: "ema.cerna@student.cvut.cz" },
    address: { city: "Frydek-Mistek", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Open Informatics", degree: "Bachelor", year: 1 },
    languages: ["Czech", "English"],
    enrollments: [
      { courseCode: "CTU-PRG-100", semester: "2024W", status: "enrolled", attendance: 88 },
      { courseCode: "CTU-MTH-120", semester: "2024W", status: "enrolled", attendance: 79 }
    ],
    orientation: { mentor: "Anna Novakova", group: "FEE first-year group B" }
  },
  {
    _id: "stu-2024-034",
    studentNumber: "FEE241374",
    firstName: "Richard",
    surname: "Benes",
    dateOfBirth: "2001-06-30",
    citizenship: "Czech Republic",
    contact: { email: "richard.benes@student.cvut.cz", secondaryEmail: "richard.benes@example.com" },
    address: { city: "Most", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cloud and Distributed Systems", degree: "Master", year: 1 },
    languages: ["Czech", "English"],
    certificates: ["Kubernetes and Cloud Native Associate"],
    enrollments: [
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 89 },
      { courseCode: "CTU-NET-180", semester: "2022W", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "B", points: 85 }
    ],
    deploymentProject: {
      courseCode: "CTU-CLD-320",
      services: ["API gateway", "MongoDB replica set", "monitoring dashboard"]
    }
  },
  {
    _id: "stu-2024-035",
    studentNumber: "FEE241382",
    firstName: "Sofie",
    surname: "Markova",
    dateOfBirth: "2003-11-12",
    citizenship: "Czech Republic",
    contact: { email: "sofie.markova@student.cvut.cz" },
    address: { city: "Pribram", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Technology and Society", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English", "French"],
    interests: ["digital inclusion", "education policy"],
    enrollments: [
      { courseCode: "CTU-ETH-130", semester: "2023W", status: "passed", grade: "A", points: 95 },
      { courseCode: "CTU-LAW-110", semester: "2024S", status: "passed", grade: "B", points: 84 }
    ],
    communityWork: [
      { organization: "Prague Digital Inclusion Initiative", role: "workshop assistant" },
      { organization: "Local library Pribram", role: "digital literacy tutor" }
    ]
  },
  {
    _id: "stu-2024-036",
    studentNumber: "FEE241391",
    firstName: "Daniel",
    surname: "Vesely",
    dateOfBirth: "2002-09-05",
    citizenship: "Czech Republic",
    contact: { email: "daniel.vesely@student.cvut.cz", phone: "+420 603 418 209" },
    address: { city: "Prague", district: "Vysocany", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Networks", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English"],
    enrollments: [
      { courseCode: "CTU-NET-180", semester: "2023W", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-CYB-240", semester: "2024S", status: "passed", grade: "B", points: 83 },
      { courseCode: "CTU-IOT-270", semester: "2024W", status: "enrolled", attendance: 77 }
    ],
    networkLabResults: [
      { lab: "routing", points: 18 },
      { lab: "firewall rules", points: 16 }
    ]
  },
  {
    _id: "stu-2024-037",
    studentNumber: "FIT240301",
    firstName: "Adela",
    "last name": "Sykorova",
    dateOfBirth: "2003-03-17",
    citizenship: "Czech Republic",
    contact: { email: "adela.sykorova@student.fit.cvut.cz" },
    address: { city: "Prague", district: "Strasnice", country: "Czech Republic" },
    study: { faculty: "Faculty of Information Technology", program: "Design and Software", degree: "Bachelor", year: 2 },
    languages: ["Czech", "English"],
    interests: ["UX research", "illustration"],
    enrollments: [
      { courseCode: "CTU-UX-170", semester: "2023W", status: "passed", grade: "A", points: 97 },
      { courseCode: "CTU-WEB-150", semester: "2024S", status: "passed", grade: "B", points: 82 }
    ],
    portfolio: "https://portfolio.example.cz/adela-sykorova"
  },
  {
    _id: "stu-2024-038",
    studentNumber: "FEE241408",
    firstName: "Michal",
    surname: "Pokorny",
    dateOfBirth: "2001-07-21",
    citizenship: "Czech Republic",
    contact: { email: "michal.pokorny@student.cvut.cz" },
    address: { city: "Cesky Krumlov", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Cybernetics and Robotics", degree: "Bachelor", year: 3 },
    languages: ["Czech", "English", "German"],
    interests: ["mobile robotics", "mountain biking"],
    enrollments: [
      { courseCode: "CTU-ROB-280", semester: "2024S", status: "passed", grade: "B", points: 86 },
      { courseCode: "CTU-AI-210", semester: "2023W", status: "passed", grade: "B", points: 80 },
      { courseCode: "CTU-MTH-120", semester: "2022W", status: "passed", grade: "C", points: 72 }
    ],
    robotChallenge: { robotName: "MoleBot", bestRunSeconds: 47.8 }
  },
  {
    _id: "stu-2024-039",
    studentNumber: "FEE241416",
    firstName: "Laura",
    surname: "Havlickova",
    dateOfBirth: "2000-12-27",
    citizenship: "Czech Republic",
    contact: { email: "laura.havlickova@student.cvut.cz" },
    address: { city: "Prague", district: "Podoli", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Artificial Intelligence", degree: "Master", year: 2 },
    languages: ["Czech", "English"],
    interests: ["language models", "digital humanities"],
    enrollments: [
      { courseCode: "CTU-NLP-330", semester: "2024S", status: "passed", grade: "A", points: 94 },
      { courseCode: "CTU-ML-310", semester: "2023W", status: "passed", grade: "A", points: 92 },
      { courseCode: "CTU-ETH-130", semester: "2024S", status: "passed", grade: "B", points: 80 }
    ],
    thesis: {
      title: "Named entity recognition in Czech historical newspapers",
      keywords: ["NLP", "Czech language", "archives"]
    }
  },
  {
    _id: "stu-2024-040",
    studentNumber: "FEE241424",
    firstName: "Vaclav",
    "last name": "Capek",
    dateOfBirth: "1999-11-04",
    citizenship: "Czech Republic",
    contact: { email: "vaclav.capek@student.cvut.cz", phone: "+420 728 516 902" },
    address: { city: "Prague", district: "Stresovice", country: "Czech Republic" },
    study: { faculty: "Faculty of Electrical Engineering", program: "Computer Science", degree: "Master", year: 2 },
    languages: ["Czech", "English", "German"],
    interests: ["database performance", "orienteering"],
    primaryCourseCode: "CTU-DBS-101",
    completedCourseCodes: ["CTU-PRG-100", "CTU-MTH-120", "CTU-DBS-101", "CTU-MDB-201"],
    enrollments: [
      { courseCode: "CTU-DBS-101", semester: "2022W", status: "passed", grade: "A", points: 98 },
      { courseCode: "CTU-MDB-201", semester: "2024S", status: "passed", grade: "A", points: 95 },
      { courseCode: "CTU-CLD-320", semester: "2024W", status: "enrolled", attendance: 91 }
    ],
    assistantship: [
      { courseCode: "CTU-DBS-101", role: "student lab assistant", semester: "2024W" },
      { courseCode: "CTU-MDB-201", role: "query clinic mentor", semester: "2024S" }
    ]
  }
]);

print("Inserted " + db.students.countDocuments() + " students and " + db.subjects.countDocuments() + " subjects.");
