import { useEffect, useState } from "react";
import "./EvaluationDashboard.css";

const API_URL = "http://127.0.0.1:8000";

function EvaluationDashboard() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadDashboard() {
    try {
      setLoading(true);
      setError("");

      const response = await fetch(
        `${API_URL}/evaluation/dashboard`
      );

      if (!response.ok) {
        throw new Error("Unable to load evaluation dashboard.");
      }

      const result = await response.json();
      setData(result);

    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  if (loading) {
    return <p>Loading evaluation dashboard...</p>;
  }

  if (error) {
    return (
      <div className="evaluation-dashboard">
        <p className="dashboard-error">{error}</p>
        <button onClick={loadDashboard}>Retry</button>
      </div>
    );
  }

  const totalClaims =
    data.supported_claims +
    data.unsupported_claims +
    data.insufficient_claims;

  const supportedPercentage = totalClaims
    ? (data.supported_claims / totalClaims) * 100
    : 0;

  return (
    <div className="evaluation-dashboard">
      <div className="dashboard-heading">
        <div>
          <h2>GraphRAG Evaluation Dashboard</h2>
          <p>Monitor answer quality and faithfulness.</p>
        </div>

        <button onClick={loadDashboard}>
          Refresh
        </button>
      </div>

      <div className="dashboard-cards">

        <div className="dashboard-card">
          <p>Total Questions</p>
          <h2>{data.total_questions}</h2>
        </div>

        <div className="dashboard-card">
          <p>Average Faithfulness</p>
          <h2>{data.average_faithfulness}%</h2>
        </div>

        <div className="dashboard-card">
          <p>Supported Claims</p>
          <h2>{data.supported_claims}</h2>
        </div>

        <div className="dashboard-card">
          <p>Average Evaluation Time</p>
          <h2>{data.average_latency_ms} ms</h2>
        </div>

      </div>

      <div className="dashboard-section">
        <h3>Claim Distribution</h3>

        <div className="claim-bar">
          <div
            className="claim-supported"
            style={{ width: `${supportedPercentage}%` }}
          />
        </div>

        <div className="claim-stats">
          <p>
            Supported: {data.supported_claims}
          </p>

          <p>
            Unsupported: {data.unsupported_claims}
          </p>

          <p>
            Insufficient: {data.insufficient_claims}
          </p>
        </div>
      </div>

      <div className="dashboard-section">
        <h3>Evaluation History</h3>

        {data.history.length === 0 ? (
          <p>No evaluation history available.</p>
        ) : (
          <div className="history-list">
            {data.history.map((item, index) => (
              <div className="history-card" key={index}>
                <h4>{item.question}</h4>

                <p>
                  Faithfulness: {item.faithfulness_score}%
                </p>

                <p>
                  Supported: {item.supported_claims}
                  {" | "}
                  Unsupported: {item.unsupported_claims}
                  {" | "}
                  Insufficient: {item.insufficient_claims}
                </p>

                <p>
                  Evaluation time: {item.latency_ms} ms
                </p>

                <details>
                  <summary>View claim evaluation</summary>

                  {item.evaluation?.claims?.map(
                    (claim, claimIndex) => (
                      <div
                        className="history-claim"
                        key={claimIndex}
                      >
                        <strong>{claim.verdict}</strong>
                        <p>{claim.claim}</p>
                        <small>{claim.reason}</small>
                      </div>
                    )
                  )}
                </details>
              </div>
            ))}
          </div>
        )}
      </div>

      <p className="dashboard-note">
        Scores are automated LLM-based evaluation estimates,
        not guarantees of factual correctness.
      </p>
    </div>
  );
}

export default EvaluationDashboard;