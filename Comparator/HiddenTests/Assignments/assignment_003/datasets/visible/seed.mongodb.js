db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a3-visible-1",
    courseCode: "CTU-DBS-101",
    title: "Database Systems",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: 6
  },
  {
    _id: "a3-visible-2",
    courseCode: "CTU-PRG-100",
    title: "Programming Fundamentals",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: 6
  },
  {
    _id: "a3-visible-3",
    courseCode: "CTU-WEB-150",
    title: "Web Application Development",
    faculty: "Faculty of Information Technology",
    department: "Department of Software Engineering",
    credits: 5
  },
  {
    _id: "a3-visible-4",
    courseCode: "CTU-HIS-110",
    title: "History of Technology",
    faculty: "Faculty of Architecture",
    department: "Department of Humanities",
    credits: 4
  }
]);
