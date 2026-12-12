
import { Link } from "react-router-dom";

function NotFound() {
  return (
    <div className="container min-vh-100 d-flex justify-content-center align-items-center">
      <div className="text-center">

        <h1 className="display-1 fw-bold text-primary">
          404
        </h1>

        <h2 className="fw-bold">
          Page Not Found
        </h2>

        <p className="text-muted mt-3">
          Sorry! The page you are looking for does not exist
          or may have been moved.
        </p>

        <Link
          to="/dashboard"
          className="btn btn-primary mt-3"
        >
          <i className="bi bi-house-door me-2"></i>
          Back to Dashboard
        </Link>

      </div>
    </div>
  );
}

export default NotFound;
