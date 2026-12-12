
import { useState } from "react";
import { predictStudentPractice } from "../../services/mlPredictionService";

function MLPracticePrediction() {
  const [formData, setFormData] = useState({
    quiz_score: "",
    lesson_completion: "",
    skill_proficiency: "",
    study_hours: "",
    attempts: "",
  });

  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (event) => {
    const { name, value } = event.target;

    setFormData((previous) => ({
      ...previous,
      [name]: value,
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setPrediction(null);

    try {
      const studentData = {
        quiz_score: Number(formData.quiz_score),
        lesson_completion: Number(formData.lesson_completion),
        skill_proficiency: Number(formData.skill_proficiency),
        study_hours: Number(formData.study_hours),
        attempts: Number(formData.attempts),
      };

      const result = await predictStudentPractice(studentData);

      setPrediction(result);
    } catch (err) {
      console.error("ML prediction error:", err);

      setError(
        err.response?.data?.error ||
        err.response?.data?.detail ||
        "Unable to generate prediction. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const fields = [
    {
      name: "quiz_score",
      label: "Quiz Score",
      min: 0,
      max: 100,
      step: 0.1,
    },
    {
      name: "lesson_completion",
      label: "Lesson Completion (%)",
      min: 0,
      max: 100,
      step: 0.1,
    },
    {
      name: "skill_proficiency",
      label: "Skill Proficiency (%)",
      min: 0,
      max: 100,
      step: 0.1,
    },
    {
      name: "study_hours",
      label: "Daily Study Hours",
      min: 0,
      max: 24,
      step: 0.1,
    },
    {
      name: "attempts",
      label: "Assessment Attempts",
      min: 0,
      max: 100,
      step: 1,
    },
  ];

  return (
    <div className="card border-0 shadow-sm mb-4">
      <div className="card-body p-4">

        <div className="mb-3">
          <h4 className="fw-bold mb-1">
            <i className="bi bi-robot text-primary me-2"></i>
            AI-Powered Practice Prediction
          </h4>

          <p className="text-muted mb-0">
            Use machine learning to estimate whether additional
            practice may be needed.
          </p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="row g-3">

            {fields.map((field) => (
              <div
                className="col-12 col-md-6 col-lg-4"
                key={field.name}
              >
                <label
                  htmlFor={field.name}
                  className="form-label fw-semibold"
                >
                  {field.label}
                </label>

                <input
                  id={field.name}
                  name={field.name}
                  type="number"
                  className="form-control"
                  min={field.min}
                  max={field.max}
                  step={field.step}
                  value={formData[field.name]}
                  onChange={handleChange}
                  required
                />
              </div>
            ))}

          </div>

          <button
            type="submit"
            className="btn btn-primary mt-4"
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner-border spinner-border-sm me-2"></span>
                Analyzing...
              </>
            ) : (
              <>
                <i className="bi bi-stars me-2"></i>
                Generate ML Prediction
              </>
            )}
          </button>
        </form>

        {error && (
          <div className="alert alert-danger mt-4 mb-0">
            {error}
          </div>
        )}

        {prediction && (
          <div className="alert alert-light border mt-4 mb-0">

            <h5 className="fw-bold">
              <i className="bi bi-clipboard-data text-primary me-2"></i>
              ML Prediction Result
            </h5>

            <h4 className="fw-bold mt-3">
              {prediction.result}
            </h4>

            <p className="mb-2">
              Needs Practice Probability:{" "}
              <strong>
                {(prediction.needs_practice_probability * 100).toFixed(2)}%
              </strong>
            </p>

            <div className="progress" style={{ height: "12px" }}>
              <div
                className="progress-bar bg-primary"
                role="progressbar"
                style={{
                  width: `${Math.min(
                    100,
                    Math.max(
                      0,
                      prediction.needs_practice_probability * 100
                    )
                  )}%`,
                }}
              ></div>
            </div>

            <p className="text-muted small mt-3 mb-0">
              This is an experimental prediction from a model
              trained on synthetic data. Use it for learning
              demonstrations, not actual student decisions.
            </p>

          </div>
        )}

      </div>
    </div>
  );
}

export default MLPracticePrediction;
