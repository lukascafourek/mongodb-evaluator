db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a3-null-1",
    courseCode: "CTU-NULL-100",
    title: "Credits Null",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: null
  },
  {
    _id: "a3-null-2",
    courseCode: "CTU-MISS-100",
    title: "Credits Missing",
    faculty: "Faculty of Information Technology",
    department: "Department of Software Engineering"
  },
  {
    _id: "a3-null-3",
    courseCode: "CTU-ACT-200",
    title: "Active Subject",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Cybernetics",
    credits: 6
  },
  {
    _id: "a3-null-4",
    courseCode: "CTU-ACT-201",
    title: "Second Active Subject",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: 5
  },
  {
    _id: "a3-null-5",
    courseCode: "CTU-ART-200",
    title: "Studio Subject",
    faculty: null,
    department: "Department of Design",
    credits: 5
  }
]);
