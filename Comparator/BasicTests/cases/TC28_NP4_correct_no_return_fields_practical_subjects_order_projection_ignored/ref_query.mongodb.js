// Reference query that solves the task.
db.subjects.find({ "schedule.labs.0": { $exists: true } }).sort({ courseCode: 1 });
