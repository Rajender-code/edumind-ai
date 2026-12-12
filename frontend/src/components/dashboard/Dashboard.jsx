
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";

import {
  getMyProfile,
  getMySkills,
  getMyLearningGoals,
  getMyRecommendations,
  getMyAdaptiveLearningPath,
} from "../../services/userService";

import {
  getAdminDashboard,
  getInstructorDashboard,
  getStudentDashboard,
  getStudentLearningInsights,
} from "../../services/analyticsService";

import AssessmentPerformance from "./AssessmentPerformance";
import LearningChart from "./LearningChart";
import LearningProgress from "./LearningProgress";
import MLPracticePrediction from "./MLPracticePrediction";
import MLPredictionHistory from "./MLPredictionHistory";


/* --------------------------------------------------
   HELPER FUNCTIONS
-------------------------------------------------- */

const normalizeList = (data, keys = []) => {
  if (Array.isArray(data)) {
    return data;
  }

  if (!data || typeof data !== "object") {
    return [];
  }

  if (Array.isArray(data.results)) {
    return data.results;
  }

  for (const key of keys) {
    if (Array.isArray(data[key])) {
      return data[key];
    }
  }

  return [];
};


const getStatistics = (data) => {
  if (!data || typeof data !== "object") {
    return {};
  }

  return (
    data.statistics ||
    data.stats ||
    data.dashboard ||
    data
  );
};


const formatLabel = (value) => {
  return String(value)
    .replace(/_/g, " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
};


const formatValue = (value) => {
  if (value === null || value === undefined) {
    return "Not available";
  }

  if (typeof value === "boolean") {
    return value ? "Yes" : "No";
  }

  if (Array.isArray(value)) {
    return value.join(", ");
  }

  if (typeof value === "object") {
    return JSON.stringify(value);
  }

  return String(value);
};


/* --------------------------------------------------
   PROCESS AND REMOVE DUPLICATE RECOMMENDATIONS
-------------------------------------------------- */

const processRecommendations = (data) => {

  const recommendationData = normalizeList(
    data,
    ["recommendations"]
  );

  const uniqueLessons = new Map();

  recommendationData.forEach((recommendation) => {

    const lessons = Array.isArray(
      recommendation.recommended_lessons
    )
      ? recommendation.recommended_lessons
      : [];

    lessons.forEach((lesson) => {

      const lessonKey =
        lesson.lesson_id ??
        lesson.id ??
        lesson.lesson_slug ??
        lesson.slug ??
        lesson.lesson_title ??
        lesson.title;

      if (lessonKey === null || lessonKey === undefined) {
        return;
      }

      if (uniqueLessons.has(lessonKey)) {

        const existingLesson = uniqueLessons.get(lessonKey);

        if (
          recommendation.skill_name &&
          !existingLesson.matched_skills.includes(
            recommendation.skill_name
          )
        ) {
          existingLesson.matched_skills.push(
            recommendation.skill_name
          );
        }

        if (
          recommendation.reason &&
          !existingLesson.reasons.includes(
            recommendation.reason
          )
        ) {
          existingLesson.reasons.push(
            recommendation.reason
          );
        }

        existingLesson.recommendation_score = Math.max(
          Number(existingLesson.recommendation_score) || 0,
          Number(recommendation.recommendation_score) || 0
        );

      } else {

        uniqueLessons.set(lessonKey, {

          ...lesson,

          course_id: recommendation.course_id,

          course_title: recommendation.course_title,

          course_category: recommendation.course_category,

          matched_skills: recommendation.skill_name
            ? [recommendation.skill_name]
            : [],

          reasons: recommendation.reason
            ? [recommendation.reason]
            : [],

          recommendation_score:
            recommendation.recommendation_score ?? 0,

        });

      }

    });

  });

  return Array.from(uniqueLessons.values());

};


/* --------------------------------------------------
   DASHBOARD COMPONENT
-------------------------------------------------- */

function Dashboard() {

  const [profile, setProfile] = useState(null);

  const [statistics, setStatistics] = useState({});

  const [skills, setSkills] = useState([]);

  const [learningGoals, setLearningGoals] = useState([]);

  const [recommendations, setRecommendations] = useState([]);

  const [adaptivePaths, setAdaptivePaths] = useState([]);

  const [learningInsights, setLearningInsights] = useState(null);

  const [loading, setLoading] = useState(true);

  const [error, setError] = useState("");

  const role =
    profile?.role ||
    profile?.profile?.role ||
    "student";


  /* --------------------------------------------------
     LOAD DASHBOARD DATA
  -------------------------------------------------- */

  useEffect(() => {

    let isMounted = true;

    const loadDashboard = async () => {

      setLoading(true);
      setError("");

      try {

        const profileResponse = await getMyProfile();

        if (!isMounted) return;

        setProfile(profileResponse);

        const userRole =
          profileResponse?.role ||
          profileResponse?.profile?.role ||
          "student";

        const requests = [
          getMySkills(),
          getMyLearningGoals(),
          getMyRecommendations(),
          getMyAdaptiveLearningPath(),
        ];

        let dashboardRequest;

        if (userRole === "admin") {
          dashboardRequest = getAdminDashboard();
        } else if (userRole === "instructor") {
          dashboardRequest = getInstructorDashboard();
        } else {
          dashboardRequest = getStudentDashboard();
        }

        requests.push(dashboardRequest);

        if (userRole === "student") {
          requests.push(getStudentLearningInsights());
        }

        const results = await Promise.allSettled(requests);

        if (!isMounted) return;


        /* SKILLS */

        if (results[0].status === "fulfilled") {

          setSkills(
            normalizeList(results[0].value, [
              "skills",
            ])
          );

        }


        /* LEARNING GOALS */

        if (results[1].status === "fulfilled") {

          setLearningGoals(
            normalizeList(results[1].value, [
              "learning_goals",
              "goals",
            ])
          );

        }


        /* RECOMMENDATIONS */

        if (results[2].status === "fulfilled") {

          setRecommendations(
            processRecommendations(results[2].value)
          );

        } else {

          setRecommendations([]);

          console.error(
            "Unable to load recommendations:",
            results[2].reason
          );

        }


        /* ADAPTIVE LEARNING PATHS */

        if (results[3].status === "fulfilled") {

          setAdaptivePaths(
            normalizeList(results[3].value, [
              "learning_paths",
              "paths",
            ])
          );

        }


        /* DASHBOARD ANALYTICS */

        const dashboardResult = results[4];

        if (dashboardResult.status === "fulfilled") {

          setStatistics(
            getStatistics(dashboardResult.value)
          );

        }


        /* AI LEARNING INSIGHTS */

        if (
          userRole === "student" &&
          results[5]?.status === "fulfilled"
        ) {

          setLearningInsights(results[5].value);

        }

      } catch (err) {

        console.error("Dashboard loading error:", err);

        if (isMounted) {

          setError(
            err.response?.data?.detail ||
            err.response?.data?.error ||
            "Unable to load your dashboard. Please refresh the page."
          );

        }

      } finally {

        if (isMounted) {
          setLoading(false);
        }

      }

    };

    loadDashboard();

    return () => {
      isMounted = false;
    };

  }, []);


  /* --------------------------------------------------
     LOADING SCREEN
  -------------------------------------------------- */

  if (loading) {

    return (

      <div className="container py-5 text-center">

        <div
          className="spinner-border text-primary"
          role="status"
        />

        <p className="text-muted mt-3">
          Loading your EduMind AI dashboard...
        </p>

      </div>

    );

  }


  /* --------------------------------------------------
     PROFILE INFORMATION
  -------------------------------------------------- */

  const username =
    profile?.username ||
    profile?.user?.username ||
    "Student";

  const activeGoals = learningGoals.filter(
    (goal) => goal.status === "active"
  );

  const totalSkills = skills.length;


  /* --------------------------------------------------
     DASHBOARD UI
  -------------------------------------------------- */

  return (

    <div className="container-fluid py-4">

      {/* WELCOME SECTION */}

      <div className="mb-4">

        <h2 className="fw-bold">
          Welcome back, {username}!
        </h2>

        <p className="text-muted">
          Welcome to your EduMind AI personalized learning dashboard.
        </p>

        <span className="badge bg-primary text-capitalize">
          {role}
        </span>

      </div>


      {/* ERROR MESSAGE */}

      {error && (

        <div className="alert alert-danger">
          {error}
        </div>

      )}


      {/* ANALYTICS STATISTICS */}

      <div className="row g-3 mb-4">

        <div className="col-12 col-md-6 col-xl-3">

          <div className="card border-0 shadow-sm rounded-4 h-100">

            <div className="card-body">

              <p className="text-muted mb-1">
                Total Enrollments
              </p>

              <h3 className="fw-bold text-primary">
                {statistics.total_enrollments ?? 0}
              </h3>

            </div>

          </div>

        </div>


        <div className="col-12 col-md-6 col-xl-3">

          <div className="card border-0 shadow-sm rounded-4 h-100">

            <div className="card-body">

              <p className="text-muted mb-1">
                Completed Lessons
              </p>

              <h3 className="fw-bold text-success">
                {statistics.completed_lessons ?? 0}
              </h3>

            </div>

          </div>

        </div>


        <div className="col-12 col-md-6 col-xl-3">

          <div className="card border-0 shadow-sm rounded-4 h-100">

            <div className="card-body">

              <p className="text-muted mb-1">
                Passed Assessments
              </p>

              <h3 className="fw-bold text-info">
                {statistics.passed_assessments ?? 0}
              </h3>

            </div>

          </div>

        </div>


        <div className="col-12 col-md-6 col-xl-3">

          <div className="card border-0 shadow-sm rounded-4 h-100">

            <div className="card-body">

              <p className="text-muted mb-1">
                My Skills
              </p>

              <h3 className="fw-bold text-warning">
                {totalSkills}
              </h3>

            </div>

          </div>

        </div>

      </div>


      {/* STUDENT ANALYTICS */}

      {role === "student" && (

        <>

          <div className="row g-4 mb-4">

            <div className="col-12 col-lg-6">

              <LearningProgress
                statistics={statistics}
              />

            </div>

            <div className="col-12 col-lg-6">

              <AssessmentPerformance
                statistics={statistics}
              />

            </div>

          </div>


          <div className="mb-4">

            <LearningChart
              statistics={statistics}
            />

          </div>

        </>

      )}


      {/* MY SKILLS */}

      {role === "student" && (

        <div className="card border-0 shadow-sm rounded-4 mb-4">

          <div className="card-body p-4">

            <h4 className="fw-bold mb-3">
              My Skills
            </h4>

            {skills.length > 0 ? (

              <div className="row g-3">

                {skills.map((skill) => {

                  const proficiency = Math.min(
                    100,
                    Math.max(
                      0,
                      Number(skill.proficiency_score) || 0
                    )
                  );

                  return (

                    <div
                      className="col-12 col-md-6"
                      key={skill.id || skill.skill_name}
                    >

                      <div className="border rounded-3 p-3">

                        <div className="d-flex justify-content-between align-items-center mb-2">

                          <strong>
                            {skill.skill_name}
                          </strong>

                          <span className="badge bg-primary">
                            {proficiency.toFixed(1)}%
                          </span>

                        </div>

                        <div
                          className="progress"
                          style={{ height: "10px" }}
                        >

                          <div
                            className="progress-bar bg-success"
                            role="progressbar"
                            style={{
                              width: `${proficiency}%`,
                            }}
                            aria-valuenow={proficiency}
                            aria-valuemin="0"
                            aria-valuemax="100"
                          />

                        </div>

                        <div className="d-flex justify-content-between mt-2">

                          <small className="text-muted text-capitalize">
                            {skill.status || "Not assessed"}
                          </small>

                          <small className="text-muted">
                            {skill.questions_attempted ?? 0} questions attempted
                          </small>

                        </div>

                      </div>

                    </div>

                  );

                })}

              </div>

            ) : (

              <p className="text-muted mb-0">
                No skills available yet. Complete lessons and assessments to develop your skills.
              </p>

            )}

          </div>

        </div>

      )}


      {/* MY LEARNING GOALS */}

      {role === "student" && (

        <div className="mb-4">

          <h4 className="fw-bold mb-3">
            My Learning Goals
          </h4>

          {activeGoals.length > 0 ? (

            <div className="row g-3">

              {activeGoals.map((goal) => {

                const priorityClass =
                  goal.priority === "high"
                    ? "bg-danger"
                    : goal.priority === "medium"
                    ? "bg-warning text-dark"
                    : "bg-success";

                const progress = Math.min(
                  100,
                  Math.max(
                    0,
                    Number(goal.progress_percentage) || 0
                  )
                );

                const completedLessons =
                  Number(goal.completed_lessons) || 0;

                const totalLessons =
                  Number(goal.total_lessons) || 0;

                return (

                  <div
                    className="col-12 col-lg-6"
                    key={goal.id}
                  >

                    <div className="card border-0 shadow-sm rounded-4 h-100">

                      <div className="card-body p-4">

                        <div className="d-flex justify-content-between align-items-start gap-2">

                          <h5 className="fw-bold">
                            {goal.title}
                          </h5>

                          <span className={`badge ${priorityClass} text-capitalize`}>
                            {goal.priority || "low"}
                          </span>

                        </div>

                        <p className="text-muted">
                          {goal.description}
                        </p>

                        <p className="small text-muted">
                          Target skill: {goal.target_skill || "Not specified"}
                        </p>


                        <div className="mt-3">

                          <div className="d-flex justify-content-between mb-2">

                            <strong>
                              Goal Progress
                            </strong>

                            <strong className="text-primary">
                              {progress.toFixed(1)}%
                            </strong>

                          </div>

                          <div
                            className="progress"
                            role="progressbar"
                            aria-label={`${goal.title} progress`}
                            aria-valuenow={progress}
                            aria-valuemin="0"
                            aria-valuemax="100"
                            style={{ height: "10px" }}
                          >

                            <div
                              className="progress-bar bg-success"
                              style={{
                                width: `${progress}%`,
                              }}
                            />

                          </div>

                          <small className="text-muted d-block mt-2">
                            {completedLessons} of {totalLessons} lessons completed
                          </small>

                        </div>


                        <div className="d-flex flex-wrap gap-3 mt-3">

                          <small className="text-muted">
                            Weekly study hours: {goal.weekly_study_hours ?? 0}
                          </small>

                          {goal.target_date && (

                            <small className="text-muted">
                              Target date: {goal.target_date}
                            </small>

                          )}

                        </div>

                      </div>

                    </div>

                  </div>

                );

              })}

            </div>

          ) : (

            <p className="text-muted">
              You do not have any active learning goals yet.
            </p>

          )}

        </div>

      )}


      {/* RECOMMENDED LESSONS */}

      {role === "student" && (

        <div className="card border-0 shadow-sm rounded-4 mb-4">

          <div className="card-body p-4">

            <h4 className="fw-bold mb-3">
              Recommended Lessons
            </h4>

            {recommendations.length > 0 ? (

              <div className="row g-3">

                {recommendations.map((lesson, index) => {

                  const lessonSlug =
                    lesson.lesson_slug ||
                    lesson.slug;

                  return (

                    <div
                      className="col-12 col-md-6 col-lg-4"
                      key={
                        lesson.lesson_id ||
                        lesson.id ||
                        lessonSlug ||
                        index
                      }
                    >

                      <div className="border rounded-3 p-3 h-100">

                        <h6 className="fw-bold">
                          {lesson.lesson_title ||
                            lesson.title ||
                            "Recommended lesson"}
                        </h6>

                        <p className="text-muted small mb-2">
                          {lesson.course_title ||
                            lesson.course?.title ||
                            "Personalized recommendation"}
                        </p>


                        {/* MATCHED SKILLS */}

                        {lesson.matched_skills?.length > 0 && (

                          <p className="small mb-2">

                            <strong>
                              Skills:
                            </strong>{" "}

                            {lesson.matched_skills.join(", ")}

                          </p>

                        )}


                        {/* RECOMMENDATION REASONS */}

                        {lesson.reasons?.length > 0 && (

                          <p className="small text-muted">
                            {lesson.reasons.join(" ")}
                          </p>

                        )}


                        {/* DURATION */}

                        {lesson.duration_minutes !== undefined &&
                          lesson.duration_minutes !== null && (

                            <small className="text-muted d-block mb-3">
                              Duration: {lesson.duration_minutes} minutes
                            </small>

                          )}


                        {/* START LEARNING */}

                        {lessonSlug && (

                          <Link
                            to={`/lessons/${lessonSlug}`}
                            className="btn btn-outline-primary btn-sm"
                          >
                            Start Learning
                          </Link>

                        )}

                      </div>

                    </div>

                  );

                })}

              </div>

            ) : (

              <p className="text-muted mb-0">
                No recommendations available right now. Continue learning to receive personalized recommendations.
              </p>

            )}

          </div>

        </div>

      )}


      {/* ADAPTIVE LEARNING PATHS */}

      {role === "student" && (

        <div className="card border-0 shadow-sm rounded-4 mb-4">

          <div className="card-body p-4">

            <h4 className="fw-bold mb-3">
              Adaptive Learning Paths
            </h4>

            {adaptivePaths.length > 0 ? (

              adaptivePaths.map((path, index) => {

                const completed =
                  Number(path.completed_lessons ?? 0);

                const total =
                  Number(path.total_lessons ?? 0);

                const remaining =
                  Number(path.remaining_lessons ?? 0);

                const progress =
                  total > 0
                    ? Math.min(
                        100,
                        Math.max(
                          0,
                          (completed / total) * 100
                        )
                      )
                    : 0;

                const courseTitle =
                  path.course_title ||
                  path.course?.title ||
                  path.title ||
                  "Recommended learning path";

                const estimatedMinutes =
                  path.estimated_remaining_minutes ??
                  path.estimated_minutes;

                const lessons = Array.isArray(path.lessons)
                  ? path.lessons
                  : [];

                return (

                  <div
                    className="border rounded-3 p-3 mb-3"
                    key={path.id || path.course_id || index}
                  >

                    <h5 className="fw-bold mb-3">
                      {courseTitle}
                    </h5>


                    {/* RECOMMENDATION SCORE */}

                    {path.recommendation_score !== undefined && (

                      <p className="text-muted small mb-2">
                        Recommendation score:{" "}
                        {path.recommendation_score}
                      </p>

                    )}


                    {/* MATCHED SKILLS */}

                    {Array.isArray(path.matched_skills) &&
                      path.matched_skills.length > 0 && (

                        <p className="text-muted small mb-3">
                          Matched skills:{" "}
                          {path.matched_skills.join(", ")}
                        </p>

                      )}


                    {/* ADAPTIVE PATH PROGRESS */}

                    <div className="d-flex justify-content-between mb-2">

                      <strong>
                        Adaptive Path Completion
                      </strong>

                      <strong>
                        {progress.toFixed(1)}%
                      </strong>

                    </div>

                    <div
                      className="progress mb-3"
                      style={{ height: "10px" }}
                    >

                      <div
                        className="progress-bar bg-primary"
                        role="progressbar"
                        style={{
                          width: `${progress}%`,
                        }}
                        aria-valuenow={progress}
                        aria-valuemin="0"
                        aria-valuemax="100"
                      />

                    </div>


                    {/* PROGRESS COUNTS */}

                    <div className="row text-center mb-3">

                      <div className="col-4">

                        <h5 className="fw-bold mb-0 text-success">
                          {completed}
                        </h5>

                        <small className="text-muted">
                          Completed
                        </small>

                      </div>

                      <div className="col-4">

                        <h5 className="fw-bold mb-0 text-primary">
                          {total}
                        </h5>

                        <small className="text-muted">
                          Total Lessons
                        </small>

                      </div>

                      <div className="col-4">

                        <h5 className="fw-bold mb-0 text-warning">
                          {remaining}
                        </h5>

                        <small className="text-muted">
                          Remaining
                        </small>

                      </div>

                    </div>


                    {/* INDIVIDUAL ADAPTIVE LESSONS */}

                    {lessons.length > 0 && (

                      <div className="mt-3">

                        <h6 className="fw-bold mb-3">
                          Your Recommended Learning Sequence
                        </h6>

                        {lessons.map((lesson, lessonIndex) => {

                          const status =
                            lesson.status || "upcoming";

                          const statusClasses = {
                            completed: "bg-success",
                            current: "bg-primary",
                            upcoming: "bg-secondary",
                          };

                          const statusLabels = {
                            completed: "Completed",
                            current: "Current Lesson",
                            upcoming: "Upcoming",
                          };

                          return (

                            <div
                              key={lesson.lesson_id || lessonIndex}
                              className="d-flex align-items-center justify-content-between border rounded-3 p-3 mb-2 gap-3"
                            >

                              <div className="me-2">

                                <div className="fw-semibold">
                                  {lesson.position || lessonIndex + 1}.{" "}
                                  {lesson.lesson_title || "Untitled lesson"}
                                </div>

                                <small className="text-muted">
                                  {lesson.duration_minutes ?? 0} minutes
                                </small>

                                {Array.isArray(lesson.matched_skills) &&
                                  lesson.matched_skills.length > 0 && (

                                    <div className="text-muted small mt-1">
                                      Skills:{" "}
                                      {lesson.matched_skills.join(", ")}
                                    </div>

                                  )}

                              </div>


                              <span
                                className={`badge flex-shrink-0 ${
                                  statusClasses[status] ||
                                  "bg-secondary"
                                }`}
                              >
                                {statusLabels[status] || status}
                              </span>

                            </div>

                          );

                        })}

                      </div>

                    )}


                    {/* ESTIMATED REMAINING TIME */}

                    {estimatedMinutes !== undefined &&
                      estimatedMinutes !== null && (

                        <p className="text-muted small mt-3 mb-0">

                          <i className="bi bi-clock me-2"></i>

                          Estimated remaining learning time:{" "}
                          {estimatedMinutes} minutes

                        </p>

                      )}

                  </div>

                );

              })

            ) : (

              <p className="text-muted mb-0">
                Your adaptive learning paths will appear here.
              </p>

            )}

          </div>

        </div>

      )}


      {/* AI LEARNING INSIGHTS */}

      {role === "student" && (

        <div className="card border-0 shadow-sm rounded-4 mb-4">

          <div className="card-body p-4">

            <h4 className="fw-bold mb-3">

              <i className="bi bi-stars text-primary me-2"></i>

              AI Learning Insights

            </h4>

            {learningInsights ? (

              <div>

                {typeof learningInsights === "string" ? (

                  <p className="mb-0">
                    {learningInsights}
                  </p>

                ) : (

                  Object.entries(learningInsights).map(
                    ([key, value]) => {

                      if (
                        value === null ||
                        value === undefined ||
                        typeof value === "object"
                      ) {
                        return null;
                      }

                      return (

                        <div
                          className="mb-3"
                          key={key}
                        >

                          <strong>
                            {formatLabel(key)}
                          </strong>

                          <p className="text-muted mb-0">
                            {formatValue(value)}
                          </p>

                        </div>

                      );

                    }
                  )

                )}

              </div>

            ) : (

              <p className="text-muted mb-0">
                AI learning insights are not available yet.
                Continue learning to receive more personalized insights.
              </p>

            )}

          </div>

        </div>

      )}


      {/* ML PRACTICE PREDICTION */}

      {role === "student" && (

        <MLPracticePrediction />

      )}


      {/* ML PREDICTION HISTORY */}

      {role === "student" && (

        <MLPredictionHistory />

      )}


      {/* ADMIN / INSTRUCTOR ANALYTICS */}

      {(role === "admin" || role === "instructor") && (

        <div className="row g-4 mb-4">

          <div className="col-12">

            <LearningChart
              statistics={statistics}
            />

          </div>

        </div>

      )}


      {/* ADDITIONAL ANALYTICS INFORMATION */}

      <div className="card border-0 shadow-sm rounded-4 mb-4">

        <div className="card-body p-4">

          <h5 className="fw-bold mb-3">
            Dashboard Summary
          </h5>

          <div className="row g-3">

            {[
              ["Active Enrollments", statistics.active_enrollments],
              ["Completed Enrollments", statistics.completed_enrollments],
              ["Total Lessons", statistics.total_lessons],
              ["Total Assessment Attempts", statistics.total_assessment_attempts],
            ].map(([label, value]) => (

              <div
                className="col-12 col-md-6 col-lg-3"
                key={label}
              >

                <div className="bg-light rounded-3 p-3">

                  <small className="text-muted">
                    {label}
                  </small>

                  <h4 className="fw-bold mb-0">
                    {value ?? 0}
                  </h4>

                </div>

              </div>

            ))}

          </div>

        </div>

      </div>


      {/* FOOTER */}

      <div className="text-center text-muted small py-3">

        EduMind AI — Intelligent Personalized Learning Platform

      </div>

    </div>

  );

}

export default Dashboard;
