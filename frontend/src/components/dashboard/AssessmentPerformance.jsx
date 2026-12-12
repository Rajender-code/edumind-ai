
function AssessmentPerformance({ statistics }) {
  const attempts = statistics.total_assessment_attempts ?? 0;
  const passed = statistics.passed_assessments ?? 0;

  const successRate =
    attempts > 0
      ? Math.round((passed / attempts) * 100)
      : 0;

  return (
    <div className="card border-0 shadow-sm rounded-4 p-4 h-100">
      <h5 className="fw-bold mb-3">
        Assessment Performance
      </h5>

      <div className="text-center py-3">
        <div
          className="rounded-circle border border-4 border-success d-flex flex-column justify-content-center align-items-center mx-auto"
          style={{ width: "130px", height: "130px" }}
        >
          <h2 className="fw-bold mb-0">{successRate}%</h2>
          <small className="text-muted">Pass rate</small>
        </div>
      </div>

      <div className="row text-center mt-3">
        <div className="col-6">
          <h4 className="fw-bold text-primary">{attempts}</h4>
          <small className="text-muted">Total attempts</small>
        </div>

        <div className="col-6">
          <h4 className="fw-bold text-success">{passed}</h4>
          <small className="text-muted">Passed</small>
        </div>
      </div>

      <p className="text-muted small mt-3 mb-0">
        Keep practicing to improve your assessment performance.
      </p>
    </div>
  );
}

export default AssessmentPerformance;
