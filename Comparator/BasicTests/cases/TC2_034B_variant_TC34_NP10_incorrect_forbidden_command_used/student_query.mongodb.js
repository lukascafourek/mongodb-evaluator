// Student query for this case.
// Case type: policy flaw
// Explanation: the student solves the task with deprecated map-reduce even though
// this task policy forbids mapReduce. The visible result is correct, but the
// command policy must override result correctness.

const mr = db.students.mapReduce(
  function () {
    const databaseCourses = ["CTU-DBS-101", "CTU-MDB-201"];
    const interests = Array.isArray(this.interests) ? this.interests : (this.interests ? [this.interests] : []);
    const completed = Array.isArray(this.completedCourseCodes) ? this.completedCourseCodes : (this.completedCourseCodes ? [this.completedCourseCodes] : []);
    const enrollments = Array.isArray(this.enrollments) ? this.enrollments : (this.enrollments ? [this.enrollments] : []);

    const hasDatabaseInterest = interests.some(function (item) {
      return /database|databases|NoSQL|MongoDB|distributed/i.test(item);
    });
    const hasDatabasePrimaryCourse = databaseCourses.includes(this.primaryCourseCode);
    const hasDatabaseCompletedCourse = completed.some(function (courseCode) {
      return databaseCourses.includes(courseCode);
    });
    const hasDatabaseEnrollment = enrollments.some(function (enrollment) {
      return databaseCourses.includes(enrollment.courseCode);
    });

    if (
      this.address &&
      this.address.city === "Prague" &&
      (hasDatabaseInterest || hasDatabasePrimaryCourse || hasDatabaseCompletedCourse || hasDatabaseEnrollment)
    ) {
      emit(this.studentNumber, { studentNumber: this.studentNumber });
    }
  },
  function (key, values) {
    return values[0];
  },
  { out: { inline: 1 } }
);

mr.results
  .map(function (row) { return row.value; })
  .sort(function (a, b) { return a.studentNumber.localeCompare(b.studentNumber); });

// Tests2 variant B: changed policy to forbid actually used command `mapReduce`
