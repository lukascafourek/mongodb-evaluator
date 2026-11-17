db.subjects.drop();

db.subjects.insertMany([
  {
    _id: "a2-sort-1",
    courseCode: "CTU-ZEN-300",
    title: "Zen of Debugging",
    faculty: "Faculty of Information Technology",
    credits: 5,
    department: "Department of Software Engineering",
    schedule: {
      campus: "Dejvice",
      labs: [
        { day: "Friday", time: "14:00", room: "FIT-5" },
        { day: "Monday", time: "09:00", room: "FIT-1" }
      ]
    },
    assessment: { exam: false, components: [{ type: "lab work", weight: 100 }] }
  },
  {
    _id: "a2-sort-2",
    courseCode: "CTU-ALG-100",
    title: "Algorithms Lab",
    faculty: "Faculty of Electrical Engineering",
    credits: 6,
    schedule: {
      campus: "Dejvice",
      labs: [
        { day: "Tuesday", time: "08:00", room: "A-LAB" },
        { day: "Thursday", time: "08:00", room: "B-LAB" }
      ]
    }
  },
  {
    _id: "a2-sort-4",
    courseCode: "CTU-BIO-150",
    title: "Bioinstrumentation Lab",
    faculty: "Faculty of Biomedical Engineering",
    credits: 5,
    phone: "+420222000150",
    address: "Lab Avenue 150",
    internalNotes: "extra projection trap",
    createdAt: "2026-02-15",
    debugOnly: true,
    schedule: {
      campus: "Kladno",
      labs: [
        { day: "Wednesday", time: "13:00", room: "BIO-1" },
        { day: "Friday", time: "09:00", room: "BIO-2" }
      ]
    }
  },
  {
    _id: "a2-sort-3",
    courseCode: "CTU-THE-200",
    title: "Theory Seminar",
    faculty: "Faculty of Electrical Engineering",
    credits: 4,
    schedule: {
      campus: "Charles Square",
      lectures: [{ day: "Wednesday", time: "10:00", room: "S-2" }]
    }
  },
  {
    _id: "a2-sort-5",
    courseCode: "CTU-EMPTY-250",
    title: "Empty Practice",
    faculty: "Faculty of Electrical Engineering",
    credits: 3,
    schedule: {
      campus: "Dejvice",
      labs: []
    }
  }
]);
