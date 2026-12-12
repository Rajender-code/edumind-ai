function LearningProgress({ statistics = {} }) {
  // Prefer lesson-based progress.
  // Fall back to enrollment-based progress if lesson data is unavailable.
  const total =
    statistics.total_lessons ??
    statistics.total_enrollments ??
    0;

  const completed =
    statistics.completed_lessons ??
    statistics.completed_enrollments ??
    0;

  const percentage =
    total > 0
      ? Math.min(100, Math.round((completed / total) * 100))
      : 0;

  const usingLessonData =
    statistics.total_lessons !== undefined &&
    statistics.total_lessons !== null;

  return (
    <div className="card border-0 shadow-sm rounded-4 p-4 h-100">
      <h5 className="fw-bold mb-3">
        Learning Progress
      </h5>

      <div className="d-flex justify-content-between mb-2">
        <span className="text-muted">
          {usingLessonData ? "Lesson completion" : "Course completion"}
        </span>

        <strong>{percentage}%</strong>
      </div>

      <div
        className="progress mb-3"
        style={{ height: "12px" }}
      >
        <div
          className="progress-bar bg-success"
          role="progressbar"
          style={{ width: `${percentage}%` }}
          aria-valuenow={percentage}
          aria-valuemin="0"
          aria-valuemax="100"
        />
      </div>

      <div className="row text-center mt-3">
        <div className="col-6">
          <h4 className="fw-bold">{completed}</h4>

          <small className="text-muted">
            {usingLessonData ? "Completed Lessons" : "Completed"}
          </small>
        </div>

        <div className="col-6">
          <h4 className="fw-bold">{total}</h4>

          <small className="text-muted">
            {usingLessonData ? "Total Lessons" : "Enrolled"}
          </small>
        </div>
      </div>

      <p className="text-muted small mt-3 mb-0">
        {percentage === 100
          ? "Excellent! You have completed all your lessons."
          : "Continue completing your lessons to improve your learning progress."}
      </p>
    </div>
  );
}

export default LearningProgress;