
import { useEffect, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import api from "../services/api";

function LessonDetails() {
  const { slug } = useParams();
  const location = useLocation();

  const navigationData = location.state || {};

  const lessons = navigationData.lessons || [];
  const currentIndex = navigationData.currentIndex ?? -1;
  const courseSlug = navigationData.courseSlug;
  const courseTitle = navigationData.courseTitle;

  const [lesson, setLesson] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [retryCount, setRetryCount] = useState(0);

  // Lesson progress states
  const [isCompleted, setIsCompleted] = useState(false);
  const [progressLoading, setProgressLoading] = useState(false);
  const [completing, setCompleting] = useState(false);
  const [progressError, setProgressError] = useState("");

  // Fetch lesson details
  useEffect(() => {
    let isActive = true;

    const fetchLesson = async () => {
      try {
        setLoading(true);
        setError("");
        setLesson(null);

        if (!slug) {
          setError("Invalid lesson address.");
          return;
        }

        const response = await api.get(`lessons/${slug}/`);

        if (isActive) {
          setLesson(response.data);
        }
      } catch (err) {
        console.error("Lesson loading error:", err);

        if (isActive) {
          if (err.response?.status === 404) {
            setError("This lesson could not be found.");
          } else if (err.response) {
            setError(
              err.response.data?.detail ||
              "The server could not load this lesson. Please try again."
            );
          } else if (err.request) {
            setError(
              "Unable to connect to the server. Check that your Django backend is running."
            );
          } else {
            setError("Something went wrong. Please try again.");
          }
        }
      } finally {
        if (isActive) {
          setLoading(false);
        }
      }
    };

    fetchLesson();

    return () => {
      isActive = false;
    };
  }, [slug, retryCount]);

  // Fetch logged-in student's progress for this lesson
  useEffect(() => {
    if (!lesson?.id) {
      return;
    }

    let isActive = true;

    const fetchProgress = async () => {
      try {
        setProgressLoading(true);
        setProgressError("");
        setIsCompleted(false);

        const response = await api.get("lessons/progress/");

        const progressList = Array.isArray(response.data)
          ? response.data
          : [];

        const currentProgress = progressList.find(
          (item) => Number(item.lesson) === Number(lesson.id)
        );

        if (isActive) {
          setIsCompleted(currentProgress?.is_completed === true);
        }
      } catch (err) {
        console.error("Lesson progress loading error:", err);

        if (isActive) {
          setProgressError(
            err.response?.data?.detail ||
            "Unable to load lesson completion status."
          );
        }
      } finally {
        if (isActive) {
          setProgressLoading(false);
        }
      }
    };

    fetchProgress();

    return () => {
      isActive = false;
    };
  }, [lesson?.id]);

  // Mark lesson as completed
  const handleMarkCompleted = async () => {
    if (!lesson?.id || completing || isCompleted) {
      return;
    }

    try {
      setCompleting(true);
      setProgressError("");

      const response = await api.post("lessons/progress/", {
        lesson: lesson.id,
        is_completed: true,
      });

      setIsCompleted(response.data.is_completed === true);
    } catch (err) {
      console.error("Lesson completion error:", err);

      setProgressError(
        err.response?.data?.detail ||
        "Unable to save lesson progress. Please try again."
      );
    } finally {
      setCompleting(false);
    }
  };

  const handleRetry = () => {
    setRetryCount((count) => count + 1);
  };

  if (loading) {
    return (
      <div className="container py-5 text-center">
        <div
          className="spinner-border text-primary"
          role="status"
          aria-label="Loading lesson"
        />

        <p className="mt-3 text-secondary">
          Loading lesson...
        </p>
      </div>
    );
  }

  if (error || !lesson) {
    return (
      <div className="container py-5">
        <div className="card border-0 shadow-sm rounded-4">
          <div className="card-body text-center p-5">
            <i className="bi bi-exclamation-circle text-danger fs-1"></i>

            <h4 className="fw-bold mt-3">
              Unable to Load Lesson
            </h4>

            <p className="text-secondary">
              {error || "Lesson not found."}
            </p>

            <div className="d-flex justify-content-center gap-2 flex-wrap">
              <button
                className="btn btn-primary"
                onClick={handleRetry}
              >
                <i className="bi bi-arrow-clockwise me-2"></i>
                Try Again
              </button>

              <Link
                to={courseSlug ? `/courses/${courseSlug}` : "/courses"}
                className="btn btn-outline-secondary"
              >
                Back to Courses
              </Link>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const previousLesson =
    currentIndex > 0 ? lessons[currentIndex - 1] : null;

  const nextLesson =
    currentIndex >= 0 && currentIndex < lessons.length - 1
      ? lessons[currentIndex + 1]
      : null;

  // YouTube video URL handling
  const getYouTubeEmbedUrl = (url) => {
    try {
      const parsedUrl = new URL(url);
      const hostname = parsedUrl.hostname.toLowerCase();

      if (hostname === "youtu.be") {
        const videoId = parsedUrl.pathname.slice(1);

        return videoId
          ? `https://www.youtube.com/embed/${videoId}`
          : null;
      }

      if (
        hostname === "youtube.com" ||
        hostname.endsWith(".youtube.com") ||
        hostname === "youtube-nocookie.com" ||
        hostname.endsWith(".youtube-nocookie.com")
      ) {
        const videoId = parsedUrl.searchParams.get("v");

        if (videoId) {
          return `https://www.youtube.com/embed/${videoId}`;
        }

        const embedMatch = parsedUrl.pathname.match(
          /^\/embed\/([a-zA-Z0-9_-]+)/
        );

        if (embedMatch) {
          return `https://www.youtube-nocookie.com/embed/${embedMatch[1]}`;
        }
      }

      return null;
    } catch {
      return null;
    }
  };

  const videoEmbedUrl = lesson.video_url
    ? getYouTubeEmbedUrl(lesson.video_url)
    : null;

  return (
    <div className="container-fluid py-4">

      {/* BACK TO COURSE */}

      <div className="mb-4">
        <Link
          to={courseSlug ? `/courses/${courseSlug}` : "/courses"}
          className="text-decoration-none"
          style={{ color: "#0d6efd" }}
        >
          <i className="bi bi-arrow-left me-2"></i>
          Back to {courseTitle || "Courses"}
        </Link>
      </div>

      {/* LESSON HEADER */}

      <div className="card border-0 shadow-sm rounded-4 mb-4">
        <div className="card-body p-4">

          <span className="badge bg-primary mb-3">
            {lesson.course_title || courseTitle || "Learning"}
          </span>

          <h1
            className="fw-bold mb-3"
            style={{
              color: "#212529",
              fontSize: "clamp(1.7rem, 4vw, 2.4rem)",
              lineHeight: "1.3",
              opacity: 1,
            }}
          >
            {lesson.title}
          </h1>

          <div
            className="d-flex flex-wrap gap-3"
            style={{ color: "#6c757d" }}
          >
            <span>
              <i className="bi bi-clock me-2"></i>
              {lesson.duration_minutes || 0} minutes
            </span>

            <span>
              <i className="bi bi-book me-2"></i>
              Lesson {lesson.position}
            </span>

            {lesson.is_preview && (
              <span className="text-success">
                <i className="bi bi-unlock me-2"></i>
                Preview available
              </span>
            )}
          </div>
        </div>
      </div>

      {/* LESSON VIDEO */}

      {lesson.video_url && (
        <div className="card border-0 shadow-sm rounded-4 mb-4">
          <div className="card-body p-4">

            <h4 className="fw-bold mb-3" style={{ color: "#212529" }}>
              <i className="bi bi-play-circle me-2 text-primary"></i>
              Lesson Video
            </h4>

            {videoEmbedUrl ? (
              <div className="ratio ratio-16x9">
                <iframe
                  src={videoEmbedUrl}
                  title={lesson.title}
                  allowFullScreen
                  allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
                />
              </div>
            ) : (
              <a
                href={lesson.video_url}
                target="_blank"
                rel="noopener noreferrer"
                className="btn btn-outline-primary"
              >
                <i className="bi bi-box-arrow-up-right me-2"></i>
                Open Lesson Video
              </a>
            )}

          </div>
        </div>
      )}

      {/* LESSON CONTENT */}

      <div className="card border-0 shadow-sm rounded-4 mb-4">
        <div className="card-body p-4 p-md-5">

          <h3
            className="fw-bold mb-4"
            style={{ color: "#212529" }}
          >
            <i className="bi bi-journal-text me-2 text-primary"></i>
            Lesson Content
          </h3>

          {lesson.content ? (
            <div
              className="lesson-content"
              style={{
                color: "#343a40",
                whiteSpace: "pre-wrap",
                lineHeight: "1.9",
                fontSize: "16px",
                opacity: 1,
              }}
            >
              {lesson.content}
            </div>
          ) : (
            <div className="alert alert-info">
              Lesson content has not been added yet.
            </div>
          )}

        </div>
      </div>

      {/* LESSON COMPLETION */}

      <div className="card border-0 shadow-sm rounded-4 mb-4">
        <div className="card-body p-4">

          <h5 className="fw-bold mb-3">
            <i className="bi bi-check-circle me-2 text-primary"></i>
            Lesson Progress
          </h5>

          {progressLoading ? (
            <div className="text-secondary">
              <span className="spinner-border spinner-border-sm me-2" />
              Checking completion status...
            </div>
          ) : isCompleted ? (
            <div className="alert alert-success mb-0">
              <i className="bi bi-check-circle-fill me-2"></i>
              <strong>Lesson Completed!</strong>
              <p className="mb-0 mt-1">
                Your progress has been saved successfully.
              </p>
            </div>
          ) : (
            <>
              <p className="text-secondary">
                Finished studying this lesson? Mark it as completed
                to update your learning progress.
              </p>

              <button
                type="button"
                className="btn btn-success"
                onClick={handleMarkCompleted}
                disabled={completing}
              >
                {completing ? (
                  <>
                    <span className="spinner-border spinner-border-sm me-2" />
                    Saving Progress...
                  </>
                ) : (
                  <>
                    <i className="bi bi-check-circle me-2"></i>
                    Mark as Completed
                  </>
                )}
              </button>
            </>
          )}

          {progressError && (
            <div className="alert alert-danger mt-3 mb-0">
              {progressError}
            </div>
          )}

        </div>
      </div>

      {/* PREVIOUS AND NEXT LESSON NAVIGATION */}

      <div className="d-flex justify-content-between align-items-center gap-3 flex-wrap mb-4">

        {previousLesson ? (
          <Link
            to={`/lessons/${previousLesson.slug}`}
            state={{
              lessons,
              currentIndex: currentIndex - 1,
              courseSlug,
              courseTitle,
            }}
            className="btn btn-outline-primary"
          >
            <i className="bi bi-arrow-left me-2"></i>
            Previous Lesson
          </Link>
        ) : (
          <span />
        )}

        {nextLesson ? (
          <Link
            to={`/lessons/${nextLesson.slug}`}
            state={{
              lessons,
              currentIndex: currentIndex + 1,
              courseSlug,
              courseTitle,
            }}
            className="btn btn-primary"
          >
            Next Lesson
            <i className="bi bi-arrow-right ms-2"></i>
          </Link>
        ) : (
          <Link
            to={courseSlug ? `/courses/${courseSlug}` : "/courses"}
            className="btn btn-success"
          >
            Back to Course
            <i className="bi bi-check-circle ms-2"></i>
          </Link>
        )}

      </div>

    </div>
  );
}

export default LessonDetails;