import { useEffect, useState } from "react";
import axios from "axios";

// Empty string = relative URL → Vite proxy forwards to http://localhost:5000
// This eliminates ALL cross-origin / CORS issues completely
const API = "";

function Dashboard() {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [connectionError, setConnectionError] = useState(false);

  // ─────────────────────────────────────
  // Fetch Alerts
  // ─────────────────────────────────────
  const fetchAlerts = async () => {
    try {
      const res = await axios.get(`${API}/api/alerts`);
      setAlerts(res.data);
      setConnectionError(false);
    } catch (error) {
      console.error("Fetch error:", error.message);
      setConnectionError(true);
    } finally {
      setLoading(false);
    }
  };

  // ─────────────────────────────────────
  // Delete Single Alert
  // ─────────────────────────────────────
  const deleteAlert = async (id) => {
    try {
      await axios.delete(`${API}/api/alerts/${id}`);
      fetchAlerts();
    } catch (error) {
      console.error("Delete error:", error.message);
    }
  };

  // ─────────────────────────────────────
  // Clear All Alerts
  // ─────────────────────────────────────
  const clearAll = async () => {
    try {
      await axios.delete(`${API}/api/alerts/all`);
      fetchAlerts();
    } catch (error) {
      console.error("Clear all error:", error.message);
    }
  };

  // ─────────────────────────────────────
  // Auto Refresh every 3 seconds
  // ─────────────────────────────────────
  useEffect(() => {
    fetchAlerts();
    const interval = setInterval(fetchAlerts, 3000);
    return () => clearInterval(interval);
  }, []);

  const highCount = alerts.filter(
    (a) => a.severity === "high" || a.severity === "critical"
  ).length;

  return (
    <div className="dashboard">
      <div className="topbar">
        <h1>AI Surveillance Dashboard</h1>
        <button className="clear-btn" onClick={clearAll}>
          Clear Logs
        </button>
      </div>

      {/* Connection Error Banner */}
      {connectionError && (
        <div
          style={{
            background: "#ff4444",
            color: "white",
            padding: "15px",
            borderRadius: "8px",
            marginBottom: "20px",
            textAlign: "center",
            fontWeight: "bold",
          }}
        >
          ⚠️ Cannot connect to backend API. Make sure dashboard-api is running
          on port 5000.
        </div>
      )}

      {/* Stats */}
      <div className="stats-grid">
        <div className="stat-card">
          <h3>Total Alerts</h3>
          <p>{alerts.length}</p>
        </div>
        <div className="stat-card">
          <h3>High Priority</h3>
          <p>{highCount}</p>
        </div>
        <div className="stat-card">
          <h3>Live Status</h3>
          <p className={connectionError ? "status-error" : "status-active"}>
            {connectionError ? "Disconnected" : "Active"}
          </p>
        </div>
      </div>

      {/* Logs */}
      <div className="alerts-box">
        <h2>Recent Logs</h2>

        {loading ? (
          <p>Loading...</p>
        ) : alerts.length === 0 ? (
          <div style={{ textAlign: "center", padding: "40px", color: "#999" }}>
            <p>No alerts yet</p>
            <small>Alerts will appear here when detections occur</small>
          </div>
        ) : (
          alerts.map((alert) => (
            <div key={alert._id} className={`alert-card ${alert.severity}`}>
              <div className="alert-head">
                <h3>{alert.type}</h3>
                <button
                  className="delete-btn"
                  onClick={() => deleteAlert(alert._id)}
                >
                  Delete
                </button>
              </div>

              <p>
                <b>Location:</b> {alert.location}
              </p>
              <p>
                <b>Severity:</b> {alert.severity}
              </p>

              {alert.plate && (
                <p>
                  <b>Plate:</b> {alert.plate}
                </p>
              )}
              {alert.count && (
                <p>
                  <b>People:</b> {alert.count}
                </p>
              )}

              <p>{alert.description}</p>

              <small>{new Date(alert.time).toLocaleString()}</small>
            </div>
          ))
        )}
      </div>
    </div>
  );
}

export default Dashboard;