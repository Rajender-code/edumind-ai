
import { useEffect, useState } from "react";
import { getStudentPredictionHistory } from "../../services/mlPredictionService";

function MLPredictionHistory() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const loadHistory = async () => {
      try {
        const data = await getStudentPredictionHistory();
        setHistory(data.results || []);
      } catch (err) {
        console.error("Prediction history error:", err);

        setError(
          err.response?.data?.detail ||
          "Unable to load prediction history."
        );
      } finally {
        setLoading(false);
      }
    };

    loadHistory();
  }, []);

  return (
    <div className="card border-0 shadow-sm mb-4">
      <div className="card-body p-4">

        <h4 className="fw-bold mb-1">
          <i className="bi bi-clock-history text-primary me-2"></i>
          My ML Prediction History
        </h4>

        <p className="text-muted mb-4">
          Review your previous machine learning predictions.
        </p>

        {loading && (
          <div className="text-center py-3">
            <div className="spinner-border text-primary"></div>
            <p className="text-muted mt-2">
              Loading prediction history...
            </p>
          </div>
        )}

        {error && (
          <div className="alert alert-danger">
            {error}
          </div>
        )}

        {!loading && !error && history.length === 0 && (
          <div className="alert alert-info mb-0">
            No prediction history found. Generate your first
            ML prediction to see it here.
          </div>
        )}

        {!loading && !error && history.length > 0 && (
          <>
            <div className="mb-3">
              <span className="badge bg-primary">
                Total Predictions: {history.length}
              </span>
            </div>

            <div className="table-responsive">
              <table className="table table-hover align-middle">
                <thead className="table-light">
                  <tr>
                    <th>Date</th>
                    <th>Quiz Score</th>
                    <th>Result</th>
                    <th>Probability</th>
                  </tr>
                </thead>

                <tbody>
                  {history.map((item) => (
                    <tr key={item.id}>
                      <td>
                        {new Date(item.created_at).toLocaleString()}
                      </td>

                      <td>{item.quiz_score}%</td>

                      <td>
                        <span
                          className={`badge ${
                            item.prediction === 1
                              ? "bg-warning text-dark"
                              : "bg-success"
                          }`}
                        >
                          {item.result}
                        </span>
                      </td>

                      <td className="fw-semibold">
                        {(
                          item.needs_practice_probability * 100
                        ).toFixed(2)}%
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}

        <p className="text-muted small mb-0">
          Predictions are experimental and based on a model
          trained using synthetic data.
        </p>

      </div>
    </div>
  );
}

export default MLPredictionHistory;
