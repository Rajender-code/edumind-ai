
import { useState } from "react";

import {
  generateAIQuiz,
  scoreAIQuiz,
} from "../services/aiQuizService";

function AIQuiz() {
  const [topic, setTopic] = useState("Python Functions");
  const [difficulty, setDifficulty] = useState("beginner");
  const [questionCount, setQuestionCount] = useState(5);
  const [personalized, setPersonalized] = useState(true);

  const [quiz, setQuiz] = useState(null);
  const [answers, setAnswers] = useState({});
  const [results, setResults] = useState(null);

  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const getErrorMessage = (err, fallback) => {
    const data = err.response?.data;

    if (typeof data?.error === "string") {
      return data.error;
    }

    if (typeof data?.detail === "string") {
      return data.detail;
    }

    if (data && typeof data === "object") {
      const firstValue = Object.values(data)[0];

      if (Array.isArray(firstValue)) {
        return firstValue[0];
      }

      if (typeof firstValue === "string") {
        return firstValue;
      }
    }

    return fallback;
  };

  // -----------------------------------------
  // GENERATE PERSONALIZED QUIZ
  // -----------------------------------------

  const handleGenerateQuiz = async (event) => {
    event.preventDefault();

    if (!topic.trim()) {
      setError("Please enter a topic.");
      return;
    }

    try {
      setLoading(true);
      setError("");
      setQuiz(null);
      setAnswers({});
      setResults(null);

      const data = await generateAIQuiz({
        topic: topic.trim(),
        difficulty,
        question_count: Number(questionCount),
        personalized,
      });

      setQuiz(data);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to generate quiz. Please try again."
        )
      );
    } finally {
      setLoading(false);
    }
  };

  // -----------------------------------------
  // SELECT ANSWER
  // -----------------------------------------

  const handleAnswerChange = (questionIndex, optionIndex) => {
    setAnswers((previous) => ({
      ...previous,
      [questionIndex]: optionIndex,
    }));
  };

  // -----------------------------------------
  // SUBMIT QUIZ
  // -----------------------------------------

  const handleSubmitQuiz = async () => {
    if (!quiz) return;

    if (Object.keys(answers).length !== quiz.questions.length) {
      setError("Please answer every question before submitting.");
      return;
    }

    try {
      setSubmitting(true);
      setError("");

      const scoreData = await scoreAIQuiz({
        quiz_id: quiz.quiz_id,
        answers,
      });

      setResults(scoreData);
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to submit quiz. Please try again."
        )
      );
    } finally {
      setSubmitting(false);
    }
  };

  // -----------------------------------------
  // RESET QUIZ
  // -----------------------------------------

  const resetQuiz = () => {
    setQuiz(null);
    setAnswers({});
    setResults(null);
    setError("");
  };

  // -----------------------------------------
  // USER INTERFACE
  // -----------------------------------------

  return (
    <div className="container py-4">

      <div className="mb-4">
        <h2>
          <i className="bi bi-robot me-2"></i>
          AI Practice Quiz
        </h2>

        <p className="text-muted">
          Generate personalized practice questions using EduMind AI.
          Your performance helps track your learning progress.
        </p>
      </div>

      {/* QUIZ GENERATION FORM */}

      {!quiz && (
        <div className="card shadow-sm">
          <div className="card-body">

            <form onSubmit={handleGenerateQuiz}>

              <div className="mb-3">
                <label className="form-label">
                  Quiz Topic
                </label>

                <input
                  type="text"
                  className="form-control"
                  value={topic}
                  onChange={(event) =>
                    setTopic(event.target.value)
                  }
                  placeholder="Example: Python Functions"
                  required
                />
              </div>

              <div className="mb-3">
                <label className="form-label">
                  Preferred Difficulty
                </label>

                <select
                  className="form-select"
                  value={difficulty}
                  onChange={(event) =>
                    setDifficulty(event.target.value)
                  }
                >
                  <option value="beginner">Beginner</option>
                  <option value="intermediate">Intermediate</option>
                  <option value="advanced">Advanced</option>
                </select>

                <small className="text-muted">
                  When a matching skill record exists,
                  EduMind AI automatically adjusts difficulty
                  using your proficiency.
                </small>
              </div>

              <div className="mb-3">
                <label className="form-label">
                  Number of Questions
                </label>

                <select
                  className="form-select"
                  value={questionCount}
                  onChange={(event) =>
                    setQuestionCount(Number(event.target.value))
                  }
                >
                  <option value={3}>3</option>
                  <option value={5}>5</option>
                  <option value={10}>10</option>
                </select>
              </div>

              <div className="form-check mb-3">
                <input
                  className="form-check-input"
                  type="checkbox"
                  id="personalizedQuiz"
                  checked={personalized}
                  onChange={(event) =>
                    setPersonalized(event.target.checked)
                  }
                />

                <label
                  className="form-check-label"
                  htmlFor="personalizedQuiz"
                >
                  Enable personalized difficulty
                </label>
              </div>

              <button
                type="submit"
                className="btn btn-primary"
                disabled={loading}
              >
                {loading
                  ? "Generating Quiz..."
                  : "Generate Quiz"}
              </button>

            </form>
          </div>
        </div>
      )}

      {/* ERROR MESSAGE */}

      {error && (
        <div className="alert alert-danger mt-3" role="alert">
          {error}
        </div>
      )}

      {/* QUIZ QUESTIONS */}

      {quiz && (
        <div className="card shadow-sm mt-3">
          <div className="card-body">

            <h4>{quiz.title}</h4>

            <p className="text-muted">
              Topic: {quiz.topic}
              {" | "}
              Difficulty: {quiz.difficulty}
            </p>

            {quiz.proficiency_score !== null &&
              quiz.proficiency_score !== undefined && (
                <div className="alert alert-info">
                  Your previous skill proficiency:{" "}
                  <strong>{quiz.proficiency_score}%</strong>
                </div>
              )}

            {!results && (
              <>
                {quiz.questions.map((question, questionIndex) => (
                  <div
                    className="border rounded p-3 mb-3"
                    key={questionIndex}
                  >
                    <h5>
                      {questionIndex + 1}. {question.question}
                    </h5>

                    {question.options.map((option, optionIndex) => (
                      <div
                        className="form-check mb-2"
                        key={optionIndex}
                      >
                        <input
                          className="form-check-input"
                          type="radio"
                          name={`question-${questionIndex}`}
                          id={`question-${questionIndex}-option-${optionIndex}`}
                          checked={
                            answers[questionIndex] === optionIndex
                          }
                          onChange={() =>
                            handleAnswerChange(
                              questionIndex,
                              optionIndex
                            )
                          }
                          disabled={submitting}
                        />

                        <label
                          className="form-check-label"
                          htmlFor={`question-${questionIndex}-option-${optionIndex}`}
                        >
                          {option}
                        </label>
                      </div>
                    ))}
                  </div>
                ))}

                <button
                  className="btn btn-success"
                  onClick={handleSubmitQuiz}
                  disabled={submitting}
                >
                  {submitting
                    ? "Checking Answers..."
                    : "Submit Quiz"}
                </button>
              </>
            )}

            {/* QUIZ RESULTS */}

            {results && (
              <div className="mt-4">

                <h4 className="text-success">
                  Quiz Completed!
                </h4>

                <div className="alert alert-info">
                  <h5>
                    Your Score: {results.score}/
                    {results.total_questions}
                  </h5>

                  <h5>
                    Percentage: {results.percentage}%
                  </h5>

                  <p className="mb-0">
                    Status:{" "}
                    <strong>
                      {results.passed ? "Passed" : "Needs Practice"}
                    </strong>
                  </p>
                </div>

                {/* PERSONALIZED FEEDBACK */}

                <div className="card mb-3">
                  <div className="card-body">
                    <h5>EduMind AI Feedback</h5>
                    <p className="mb-0">
                      {results.feedback}
                    </p>
                  </div>
                </div>

                {/* UPDATED SKILL PROGRESS */}

                {results.skill_progress && (
                  <div className="card mb-3">
                    <div className="card-body">
                      <h5>Updated Skill Progress</h5>

                      <p>
                        Skill:{" "}
                        <strong>{results.skill_name}</strong>
                      </p>

                      <h4>
                        {results.skill_progress.proficiency_score}%
                      </h4>

                      <div className="progress mb-3">
                        <div
                          className="progress-bar"
                          role="progressbar"
                          style={{
                            width: `${results.skill_progress.proficiency_score}%`,
                          }}
                          aria-valuenow={
                            results.skill_progress.proficiency_score
                          }
                          aria-valuemin="0"
                          aria-valuemax="100"
                        >
                          {results.skill_progress.proficiency_score}%
                        </div>
                      </div>

                      <p>
                        Skill status:{" "}
                        <strong>
                          {results.skill_progress.status}
                        </strong>
                      </p>

                      <p>
                        Questions attempted:{" "}
                        {results.skill_progress.questions_attempted}
                      </p>

                      <p className="mb-0">
                        Correct answers:{" "}
                        {results.skill_progress.correct_answers}
                      </p>
                    </div>
                  </div>
                )}

                {/* STRENGTHS */}

                {results.strengths?.length > 0 && (
                  <div className="card mb-3">
                    <div className="card-body">
                      <h5 className="text-success">
                        <i className="bi bi-check-circle me-2"></i>
                        Strengths
                      </h5>

                      <ul className="mb-0">
                        {results.strengths.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}

                {/* WEAKNESSES */}

                {results.weaknesses?.length > 0 && (
                  <div className="card mb-3">
                    <div className="card-body">
                      <h5 className="text-danger">
                        <i className="bi bi-book me-2"></i>
                        Topics to Improve
                      </h5>

                      <ul className="mb-0">
                        {results.weaknesses.map((item, index) => (
                          <li key={index}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                )}

                {/* QUESTION-WISE RESULTS */}

                <h5 className="mt-4 mb-3">
                  Question-wise Review
                </h5>

                {results.results.map((result, index) => (
                  <div
                    className="border rounded p-3 mb-3"
                    key={index}
                  >
                    <h6>
                      Question {index + 1}:{" "}
                      {result.is_correct ? (
                        <span className="text-success">
                          Correct
                        </span>
                      ) : (
                        <span className="text-danger">
                          Incorrect
                        </span>
                      )}
                    </h6>

                    <p>
                      {result.question || quiz.questions[index]?.question}
                    </p>

                    <p>
                      Your answer:{" "}
                      <strong>
                        {quiz.questions[index]?.options[
                          result.selected_answer
                        ]}
                      </strong>
                    </p>

                    <p>
                      Correct option:{" "}
                      <strong>
                        {quiz.questions[index]?.options[
                          result.correct_answer
                        ]}
                      </strong>
                    </p>

                    <p className="mb-0">
                      <strong>Explanation:</strong>{" "}
                      {result.explanation}
                    </p>
                  </div>
                ))}

                <button
                  className="btn btn-primary mt-2"
                  onClick={resetQuiz}
                >
                  <i className="bi bi-arrow-repeat me-2"></i>
                  Generate Another Quiz
                </button>

              </div>
            )}

          </div>
        </div>
      )}

    </div>
  );
}

export default AIQuiz;
