db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a2-boundary-1",
    courseCode: "CTU-ACT-050",
    title: "Activity Without Lab",
    credits: 3,
    schedule: { campus: "Dejvice", labs: [] }
  },
  {
    _id: "a2-boundary-2",
    courseCode: "CTU-IOT-220",
    title: "IoT Laboratory",
    credits: 5,
    schedule: {
      campus: "Dejvice",
      labs: [
        { day: "Monday", time: "08:00", room: "LAB-1" },
        { day: "Wednesday", time: "10:00", room: "LAB-2" }
      ]
    }
  },
  {
    _id: "a2-boundary-3",
    courseCode: "CTU-ROB-230",
    title: "Robotics",
    credits: 6,
    schedule: {
      campus: "Charles Square",
      lectures: [{ day: "Tuesday", time: "11:00", room: "R-10" }],
      labs: [{ day: "Friday", time: "12:45", room: "R-LAB" }]
    }
  },
  {
    _id: "a2-boundary-4",
    courseCode: "CTU-NULL-240",
    title: "Null Lab Field",
    credits: 4,
    schedule: { campus: "Dejvice", labs: null }
  },
  {
    _id: "a2-boundary-5",
    courseCode: "CTU-MISS-250",
    title: "Missing Schedule",
    credits: 4
  }
]);
