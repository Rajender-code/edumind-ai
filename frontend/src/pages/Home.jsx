
function Home() {
  return (
    <div className="container-fluid">
      <h2 className="fw-bold">Welcome to EduMind AI</h2>

      <p className="text-muted">
        Your intelligent personalized learning platform.
      </p>

      <div className="row g-4 mt-2">

        <div className="col-md-4">
          <div className="card shadow-sm border-0 p-3 h-100">
            <h5>
              <i className="bi bi-robot me-2"></i>
              AI Tutor
            </h5>
            <p className="text-muted mb-0">
              Learn with personalized AI assistance.
            </p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card shadow-sm border-0 p-3 h-100">
            <h5>
              <i className="bi bi-book me-2"></i>
              My Courses
            </h5>
            <p className="text-muted mb-0">
              Access your enrolled learning courses.
            </p>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card shadow-sm border-0 p-3 h-100">
            <h5>
              <i className="bi bi-graph-up me-2"></i>
              Learning Progress
            </h5>
            <p className="text-muted mb-0">
              Monitor your learning performance.
            </p>
          </div>
        </div>

      </div>
    </div>
  );
}

export default Home;
