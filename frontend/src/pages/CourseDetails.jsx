
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api from "../services/api";

function CourseDetails() {
    const { slug } = useParams();

    const [course, setCourse] = useState(null);
    const [lessons, setLessons] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const fetchCourseDetails = async () => {
        try {
            setLoading(true);
            setError("");
            setCourse(null);
            setLessons([]);

            const [courseResponse, lessonsResponse] = await Promise.all([
                api.get(`courses/${slug}/`),
                api.get("lessons/", {
                    params: { course: slug },
                }),
            ]);

            const lessonData = lessonsResponse.data;

            const lessonList = Array.isArray(lessonData)
                ? lessonData
                : lessonData.results || [];

            setCourse(courseResponse.data);
            setLessons(lessonList);

        } catch (err) {
            console.error("Course details error:", err);

            if (err.response) {
                if (err.response.status === 404) {
                    setError("The requested course could not be found.");
                } else {
                    setError(
                        err.response.data?.detail ||
                        `Unable to load course. Server error: ${err.response.status}.`
                    );
                }
            } else if (err.request) {
                setError(
                    "Cannot connect to the server. Please check whether Django backend is running."
                );
            } else {
                setError("Something went wrong. Please try again.");
            }

        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (slug) {
            fetchCourseDetails();
        }

        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [slug]);

    // Loading State
    if (loading) {
        return (
            <div className="container py-5 text-center">

                <div
                    className="spinner-border text-primary"
                    role="status"
                >
                    <span className="visually-hidden">
                        Loading...
                    </span>
                </div>

                <p className="text-muted mt-3">
                    Loading course details...
                </p>

            </div>
        );
    }

    // Error State
    if (error) {
        return (
            <div className="container py-5">

                <div className="alert alert-danger shadow-sm" role="alert">

                    <h5 className="alert-heading">
                        <i className="bi bi-exclamation-triangle-fill me-2"></i>
                        Unable to Load Course
                    </h5>

                    <p>{error}</p>

                    <button
                        className="btn btn-outline-danger btn-sm"
                        onClick={fetchCourseDetails}
                    >
                        <i className="bi bi-arrow-clockwise me-2"></i>
                        Try Again
                    </button>

                </div>

                <Link to="/courses" className="btn btn-primary">
                    <i className="bi bi-arrow-left me-2"></i>
                    Back to Courses
                </Link>

            </div>
        );
    }

    // Course Not Found
    if (!course) {
        return (
            <div className="container py-5">

                <div className="alert alert-warning">
                    Course information is unavailable.
                </div>

                <Link to="/courses" className="btn btn-primary">
                    Back to Courses
                </Link>

            </div>
        );
    }

    return (
        <div className="container-fluid py-4">

            {/* Back Navigation */}
            <div className="mb-4">
                <Link
                    to="/courses"
                    className="text-decoration-none"
                >
                    <i className="bi bi-arrow-left me-2"></i>
                    Back to Courses
                </Link>
            </div>

            {/* Course Header */}
            <div className="card border-0 shadow-sm rounded-4 mb-4">

                <div className="card-body p-4 p-md-5">

                    <div className="d-flex flex-wrap gap-2 mb-3">

                        {course.category && (
                            <span className="badge bg-primary">
                                {course.category}
                            </span>
                        )}

                        {course.difficulty && (
                            <span className="badge bg-success">
                                {course.difficulty}
                            </span>
                        )}

                    </div>

                    <h1 className="fw-bold mb-3">
                        {course.title}
                    </h1>

                    <p className="text-secondary fs-5">
                        {course.description ||
                            "No course description available."}
                    </p>

                    <hr className="my-4" />

                    <div className="row g-3">

                        <div className="col-6 col-md-4">
                            <div className="text-secondary small">
                                Course Price
                            </div>

                            <h4 className="fw-bold text-primary mb-0">
                                {course.price === null ||
                                course.price === undefined
                                    ? "Free"
                                    : `₹${course.price}`}
                            </h4>
                        </div>

                        <div className="col-6 col-md-4">
                            <div className="text-secondary small">
                                Difficulty
                            </div>

                            <h5 className="fw-semibold mb-0 text-capitalize">
                                {course.difficulty || "Not specified"}
                            </h5>
                        </div>

                        <div className="col-6 col-md-4">
                            <div className="text-secondary small">
                                Total Lessons
                            </div>

                            <h5 className="fw-semibold mb-0">
                                {lessons.length}
                            </h5>
                        </div>

                    </div>

                </div>
            </div>

            {/* Course Curriculum */}
            <div className="mb-4">

                <h2 className="fw-bold">
                    <i className="bi bi-journal-bookmark me-2 text-primary"></i>
                    Course Curriculum
                </h2>

                <p className="text-secondary">
                    Explore the lessons included in this course.
                </p>

            </div>

            {/* Empty Lessons State */}
            {lessons.length === 0 ? (

                <div className="alert alert-info shadow-sm">

                    <i className="bi bi-info-circle me-2"></i>

                    No published lessons are available for this course yet.

                </div>

            ) : (

                /* Lesson Cards */
                <div className="row g-3">

                    {lessons.map((lesson, index) => (

                        <div
                            className="col-12"
                            key={lesson.id || lesson.slug}
                        >

                            <div className="card border-0 shadow-sm rounded-3">

                                <div className="card-body p-3 p-md-4">

                                    <div className="d-flex align-items-start gap-3">

                                        {/* Lesson Number */}
                                        <div
                                            className="rounded-circle bg-primary-subtle text-primary d-flex align-items-center justify-content-center flex-shrink-0"
                                            style={{
                                                width: "45px",
                                                height: "45px",
                                            }}
                                        >
                                            <strong>
                                                {lesson.position || index + 1}
                                            </strong>
                                        </div>

                                        {/* Lesson Information */}
                                        <div className="flex-grow-1 min-width-0">

                                            <h5 className="fw-semibold mb-2">
                                                {lesson.title}
                                            </h5>

                                            <div className="d-flex flex-wrap gap-3 text-secondary small">

                                                {lesson.duration_minutes > 0 && (
                                                    <span>
                                                        <i className="bi bi-clock me-1"></i>
                                                        {lesson.duration_minutes} minutes
                                                    </span>
                                                )}

                                                {lesson.is_preview && (
                                                    <span className="text-success">
                                                        <i className="bi bi-unlock me-1"></i>
                                                        Preview available
                                                    </span>
                                                )}

                                            </div>

                                            {lesson.content && (
                                                <details className="mt-3">

                                                    <summary className="text-primary fw-semibold">
                                                        View lesson description
                                                    </summary>

                                                    <p className="text-secondary mt-2 mb-0">
                                                        {lesson.content}
                                                    </p>

                                                </details>
                                            )}

                                        </div>

                                        {/* Play Lesson */}
                                        <Link
                                            to={`/lessons/${lesson.slug}`}
                                            state={{
                                                lessons,
                                                currentIndex: index,
                                                courseSlug: slug,
                                                courseTitle: course.title,
                                            }}
                                            className="btn btn-outline-primary rounded-circle flex-shrink-0"
                                            title="Open Lesson"
                                            aria-label={`Open ${lesson.title}`}
                                        >
                                            <i className="bi bi-play-fill"></i>
                                        </Link>

                                    </div>

                                </div>
                            </div>

                        </div>

                    ))}

                </div>

            )}

        </div>
    );
}

export default CourseDetails;
