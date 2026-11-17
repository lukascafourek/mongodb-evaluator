db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a2-null-1",
    courseCode: "CTU-ART-100",
    title: "Studio Basics",
    credits: 4,
    schedule: null
  },
  {
    _id: "a2-null-2",
    courseCode: "CTU-CHEM-160",
    title: "Chemistry Practice",
    credits: 5,
    schedule: { campus: "Dejvice", labs: null }
  },
  {
    _id: "a2-null-3",
    courseCode: "CTU-MECH-240",
    title: "Mechanical Workshop",
    credits: 5,
    schedule: {
      campus: "Dejvice",
      labs: [{ day: "Thursday", time: "15:00", room: "M-LAB" }]
    }
  },
  {
    _id: "a2-null-4",
    courseCode: "CTU-PHY-120",
    title: "Physics",
    credits: 6
  },
  {
    _id: "a2-null-5",
    courseCode: "CTU-EMPTY-130",
    title: "Empty Lab Array",
    credits: 4,
    schedule: { campus: "Dejvice", labs: [] }
  }
]);
