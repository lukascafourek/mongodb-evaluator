db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a2-visible-1",
    courseCode: "CTU-DBS-101",
    title: "Database Systems",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Monday", time: "10:00", room: "T2:C3-55" }],
      labs: [{ day: "Wednesday", time: "14:30", room: "T2:C4-112" }]
    },
    assessment: { exam: true, components: [{ type: "final exam", weight: 50 }] }
  },
  {
    _id: "a2-visible-2",
    courseCode: "CTU-HIS-110",
    title: "History of Technology",
    faculty: "Faculty of Architecture",
    credits: 4,
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Tuesday", time: "09:15", room: "A-101" }]
    },
    assessment: { exam: false, components: [{ type: "essay", weight: 100 }] }
  },
  {
    _id: "a2-visible-3",
    courseCode: "CTU-PRG-100",
    title: "Programming Fundamentals",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    instructors: [{ name: "Petra Bendova", role: "lab tutor" }],
    schedule: {
      campus: "Dejvice",
      lectures: [{ day: "Tuesday", time: "08:00", room: "T2:C2-82" }],
      labs: [{ day: "Thursday", time: "10:00", room: "T2:C4-101" }]
    },
    assessment: { exam: true, components: [{ type: "weekly labs", weight: 30 }] }
  }
]);
