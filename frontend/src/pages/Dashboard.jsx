import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";

function Dashboard() {
  const navigate = useNavigate();
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchHistory = async () => {
    try {
      const response = await api.get("/history");
      setHistory(response.data);
    } catch (historyError) {
      setError(historyError.response?.data?.detail || "Could not load history");
    }
  };

  useEffect(() => {
    fetchHistory();
  }, []);

  const checkUrl = async () => {
    if (!url.trim()) return;

    setLoading(true);
    setError("");

    try {
      const response = await api.post("/predict", { url });
      setResult(response.data);
      setUrl("");
      fetchHistory();
    } catch (predictError) {
      setError(predictError.response?.data?.detail || "Prediction failed");
    } finally {
      setLoading(false);
    }
  };

  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("userName");
    navigate("/");
  };

  return (
    <div className="dashboard-wrapper">
      <header className="dashboard-header">
        <h2>Malicious URL Detector</h2>
        <div className="user-controls">
          <span className="username">{localStorage.getItem("userName") || "User"}</span>
          <button onClick={logout}>Logout</button>
        </div>
      </header>

      <section className="card">
        <h3>Check URL</h3>
        <div className="search-row">
          <input
            type="text"
            placeholder="Enter URL to analyze (e.g., https://example.com)..."
            value={url}
            onChange={(event) => setUrl(event.target.value)}
          />
          <button onClick={checkUrl} disabled={loading}>
            {loading ? "Analyzing..." : "Analyze URL"}
          </button>
        </div>

        {result && (
          <div className="result-card">
            <div className="result-header">
              <span className={`status-badge ${result.prediction.toLowerCase()}`}>
                {result.prediction}
              </span>
              <div className="confidence-meter">
                <span style={{color: 'var(--text-muted)'}}>Confidence:</span>
                <div className="meter-bg">
                  <div 
                    className="meter-fill" 
                    style={{ 
                      width: `${(result.confidence * 100).toFixed(2)}%`,
                      background: result.prediction.toLowerCase() === 'safe' ? 'var(--safe)' : 'var(--danger)'
                    }}
                  />
                </div>
                <strong>{(result.confidence * 100).toFixed(2)}%</strong>
              </div>
            </div>
            
            <div className="result-details">
              <h4 style={{ marginBottom: '12px', color: 'var(--text-main)' }}>Analysis Details</h4>
              <ul>
                {result.explanation.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {error && <p className="error">{error}</p>}
      </section>

      <section className="card">
        <h3>Analysis History</h3>
        {history.length === 0 ? (
          <div className="empty-state">No URLs analyzed yet. Enter a URL above to get started.</div>
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Target URL</th>
                  <th>Status</th>
                  <th>Confidence</th>
                  <th>Timestamp</th>
                </tr>
              </thead>
              <tbody>
                {history.map((item) => (
                  <tr key={`${item.url}-${item.created_at}`}>
                    <td>{item.url}</td>
                    <td>
                      <span className={`table-status ${item.prediction.toLowerCase()}`}>
                        {item.prediction}
                      </span>
                    </td>
                    <td>{(item.confidence * 100).toFixed(2)}%</td>
                    <td>{new Date(item.created_at).toLocaleString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

export default Dashboard;
