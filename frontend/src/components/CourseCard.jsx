
import { Link } from "react-router-dom";

function CourseCard({ course }) {
  const description = course.description
    ? course.description.length > 120
      ? course.description.slice(0, 120) + "..."
      : course.description
    : "Explore this course and start learning.";

  const price = Number(course.price || 0);

  return (
    <div className="card border-0 shadow-sm h-100 course-card">

      {/* Course Header */}
      <div
        className="bg-primary text-white d-flex align-items-center justify-content-center position-relative"
        style={{ height: "170px" }}
      >
        <i className="bi bi-book-half display-2"></i>

        <span className="badge bg-light text-primary position-absolute top-0 end-0 m-3">
          Online Course
        </span>
      </div>

      {/* Course Information */}
      <div className="card-body d-flex flex-column p-4">

        {/* Category and Difficulty */}
        <div className="d-flex justify-content-between align-items-center flex-wrap gap-2 mb-3">

          <span className="badge bg-primary-subtle text-primary">
            {course.category || "General"}
          </span>

          <span className="badge bg-success-subtle text-success text-capitalize">
            {course.difficulty || "All levels"}
          </span>

        </div>

        {/* Course Title */}
        <h5 className="card-title fw-bold mb-3">
          {course.title}
        </h5>

        {/* Course Description */}
        <p className="card-text text-muted mb-4">
          {description}
        </p>

        {/* Course Footer */}
        <div className="mt-auto">

          <hr />

          <div className="d-flex justify-content-between align-items-center mb-3">

            <div>
              <small className="text-muted d-block">
                Course Price
              </small>

              <span className="fs-5 fw-bold text-primary">
                {price === 0
                  ? "Free"
                  : `₹${price.toLocaleString("en-IN")}`}
              </span>
            </div>

            <div className="text-end">
              <small className="text-muted d-block">
                Learning Mode
              </small>

              <span className="fw-semibold">
                <i className="bi bi-laptop me-1"></i>
                Online
              </span>
            </div>

          </div>

          {/* View Course Button */}
          <Link
            to={`/courses/${course.slug}`}
            className="btn btn-primary w-100"
          >
            Explore Course
            <i className="bi bi-arrow-right ms-2"></i>
          </Link>

        </div>

      </div>
    </div>
  );
}

export default CourseCard;
