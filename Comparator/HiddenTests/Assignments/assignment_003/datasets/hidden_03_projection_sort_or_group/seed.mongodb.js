db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a3-group-1",
    courseCode: "CTU-ZED-300",
    title: "Late Inserted High Credits",
    faculty: "Faculty of Architecture",
    department: "Department of Design",
    credits: 7
  },
  {
    _id: "a3-group-2",
    courseCode: "CTU-DEV-200",
    title: "Development Studio",
    faculty: "Faculty of Information Technology",
    department: "Department of Software Engineering",
    credits: 5
  },
  {
    _id: "a3-group-3",
    courseCode: "CTU-SEC-210",
    title: "Security",
    faculty: "Faculty of Information Technology",
    department: "Department of Computer Systems",
    credits: 6
  },
  {
    _id: "a3-group-4",
    courseCode: "CTU-ELC-220",
    title: "Electronics",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Electronics",
    credits: 5
  },
  {
    _id: "a3-group-5",
    courseCode: "CTU-SIG-230",
    title: "Signals",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Cybernetics",
    credits: 5
  }
]);
