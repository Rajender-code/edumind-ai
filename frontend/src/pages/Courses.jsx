
import { useEffect, useState } from "react";
import api from "../services/api";
import CourseCard from "../components/CourseCard";

function Courses() {
    const [courses, setCourses] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState("");

    const [search, setSearch] = useState("");
    const [category, setCategory] = useState("all");
    const [difficulty, setDifficulty] = useState("all");
    const [sortBy, setSortBy] = useState("default");

    // Fetch courses from backend
    const fetchCourses = async () => {
        try {
            setLoading(true);
            setError("");

            const response = await api.get("courses/");

            const courseData = Array.isArray(response.data)
                ? response.data
                : response.data.results || [];

            setCourses(courseData);

        } catch (err) {
            console.error("Courses loading error:", err);

            if (err.response) {
                setError(
                    err.response.data?.detail ||
                    `Unable to load courses. Server returned ${err.response.status}.`
                );
            } else if (err.request) {
                setError(
                    "Cannot connect to the server. Please check whether Django backend is running."
                );
            } else {
                setError("Something went wrong while loading courses.");
            }

        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        fetchCourses();
    }, []);

    // Get unique course categories
    const categories = [
        ...new Set(
            courses
                .map((course) => course.category)
                .filter(Boolean)
        ),
    ];

    // Search and filter
    const filteredCourses = courses.filter((course) => {
        const title = (course.title || "").toLowerCase();
        const description = (course.description || "").toLowerCase();
        const searchText = search.trim().toLowerCase();

        const matchesSearch =
            title.includes(searchText) ||
            description.includes(searchText);

        const matchesCategory =
            category === "all" || course.category === category;

        const matchesDifficulty =
            difficulty === "all" || course.difficulty === difficulty;

        return matchesSearch && matchesCategory && matchesDifficulty;
    });

    // Sort courses
    const sortedCourses = [...filteredCourses].sort((a, b) => {
        if (sortBy === "name") {
            return (a.title || "").localeCompare(b.title || "");
        }

        if (sortBy === "price-low") {
            return Number(a.price || 0) - Number(b.price || 0);
        }

        if (sortBy === "price-high") {
            return Number(b.price || 0) - Number(a.price || 0);
        }

        return 0;
    });

    // Reset filters
    const clearFilters = () => {
        setSearch("");
        setCategory("all");
        setDifficulty("all");
        setSortBy("default");
    };

    return (
        <div className="container-fluid">

            {/* Page Heading */}
            <div className="mb-4">
                <h2 className="fw-bold">Explore Courses</h2>

                <p className="text-muted">
                    Discover courses and develop your skills with EduMind AI.
                </p>
            </div>

            {/* Search and Filters */}
            <div className="card border-0 shadow-sm mb-4">
                <div className="card-body">
                    <div className="row g-3">

                        <div className="col-12 col-md-6">
                            <label className="form-label fw-semibold">
                                Search Courses
                            </label>

                            <div className="input-group">
                                <span className="input-group-text">
                                    <i className="bi bi-search"></i>
                                </span>

                                <input
                                    type="search"
                                    className="form-control"
                                    placeholder="Search by course title or description..."
                                    value={search}
                                    onChange={(e) => setSearch(e.target.value)}
                                    aria-label="Search courses"
                                />
                            </div>
                        </div>

                        <div className="col-12 col-md-3">
                            <label className="form-label fw-semibold">
                                Category
                            </label>

                            <select
                                className="form-select"
                                value={category}
                                onChange={(e) => setCategory(e.target.value)}
                            >
                                <option value="all">All Categories</option>

                                {categories.map((item) => (
                                    <option key={item} value={item}>
                                        {item}
                                    </option>
                                ))}
                            </select>
                        </div>

                        <div className="col-12 col-md-3">
                            <label className="form-label fw-semibold">
                                Difficulty
                            </label>

                            <select
                                className="form-select"
                                value={difficulty}
                                onChange={(e) => setDifficulty(e.target.value)}
                            >
                                <option value="all">All Levels</option>
                                <option value="beginner">Beginner</option>
                                <option value="intermediate">Intermediate</option>
                                <option value="advanced">Advanced</option>
                            </select>
                        </div>

                    </div>
                </div>
            </div>

            {/* Loading State */}
            {loading && (
                <div className="text-center py-5">
                    <div
                        className="spinner-border text-primary"
                        role="status"
                    >
                        <span className="visually-hidden">
                            Loading...
                        </span>
                    </div>

                    <p className="text-muted mt-3">
                        Loading your courses...
                    </p>
                </div>
            )}

            {/* Error State */}
            {!loading && error && (
                <div className="alert alert-danger shadow-sm" role="alert">

                    <div className="d-flex align-items-start gap-3">
                        <i className="bi bi-exclamation-triangle-fill fs-4"></i>

                        <div>
                            <h5 className="alert-heading">
                                Unable to Load Courses
                            </h5>

                            <p>{error}</p>

                            <button
                                className="btn btn-outline-danger btn-sm"
                                onClick={fetchCourses}
                            >
                                <i className="bi bi-arrow-clockwise me-2"></i>
                                Try Again
                            </button>
                        </div>
                    </div>

                </div>
            )}

            {/* Course Results */}
            {!loading && !error && (
                <>

                    <div className="d-flex flex-wrap justify-content-between align-items-center gap-3 mb-3">

                        <h5 className="fw-bold mb-0">
                            Available Courses
                        </h5>

                        <div className="d-flex align-items-center gap-2">

                            <label className="text-muted">
                                Sort by:
                            </label>

                            <select
                                className="form-select"
                                style={{ width: "190px" }}
                                value={sortBy}
                                onChange={(e) => setSortBy(e.target.value)}
                            >
                                <option value="default">Default</option>
                                <option value="name">Course Name</option>
                                <option value="price-low">
                                    Price: Low to High
                                </option>
                                <option value="price-high">
                                    Price: High to Low
                                </option>
                            </select>

                        </div>

                        <span className="badge bg-primary">
                            {sortedCourses.length} Courses
                        </span>

                    </div>

                    {/* Course Cards */}
                    {sortedCourses.length > 0 ? (

                        <div className="row g-4">

                            {sortedCourses.map((course) => (
                                <div
                                    className="col-12 col-md-6 col-xl-4"
                                    key={course.id}
                                >
                                    <CourseCard course={course} />
                                </div>
                            ))}

                        </div>

                    ) : (

                        /* Empty State */
                        <div className="text-center py-5 bg-white rounded shadow-sm">

                            <i className="bi bi-search display-4 text-muted"></i>

                            <h5 className="mt-3">
                                No Courses Found
                            </h5>

                            <p className="text-muted">
                                Try changing your search or filters.
                            </p>

                            <button
                                className="btn btn-outline-primary"
                                onClick={clearFilters}
                            >
                                <i className="bi bi-arrow-counterclockwise me-2"></i>
                                Clear Filters
                            </button>

                        </div>

                    )}

                </>
            )}

        </div>
    );
}

export default Courses;
