db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a3-boundary-1",
    courseCode: "CTU-LOW-099",
    title: "Below Threshold",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: 4
  },
  {
    _id: "a3-boundary-2",
    courseCode: "CTU-EDGE-100",
    title: "Exactly Five Credits",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science",
    credits: 5
  },
  {
    _id: "a3-boundary-3",
    courseCode: "CTU-HIGH-101",
    title: "Above Threshold",
    faculty: "Faculty of Information Technology",
    department: "Department of Software Engineering",
    credits: 6
  },
  {
    _id: "a3-boundary-4",
    courseCode: "CTU-ARCH-101",
    title: "Architecture Studio",
    faculty: "Faculty of Architecture",
    department: "Department of Design",
    credits: 5
  },
  {
    _id: "a3-boundary-5",
    courseCode: "CTU-NULL-101",
    title: "Null Credits",
    faculty: "Faculty of Information Technology",
    department: "Department of Software Engineering",
    credits: null
  },
  {
    _id: "a3-boundary-6",
    courseCode: "CTU-MISS-101",
    title: "Missing Credits",
    faculty: "Faculty of Electrical Engineering",
    department: "Department of Computer Science"
  }
]);
