
import { useCallback, useEffect, useState } from "react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function getArray(data, possibleKeys = []) {
  if (Array.isArray(data)) return data;

  for (const key of possibleKeys) {
    if (Array.isArray(data?.[key])) return data[key];
  }

  return [];
}

function getLabel(item, keys) {
  for (const key of keys) {
    if (item?.[key] !== undefined && item?.[key] !== null) {
      return String(item[key]);
    }
  }
  return "Unknown";
}

function getCount(item) {
  return Number(
    item?.count ??
    item?.total ??
    item?.total_count ??
    item?.vehicle_count ??
    item?.total_vehicles ??
    item?.value ??
    0
  );
}

function formatDate(value) {
  if (!value) return "—";

  const date = new Date(value);

  return Number.isNaN(date.getTime())
    ? "Invalid date"
    : date.toLocaleString("en-IN", {
        day: "2-digit",
        month: "2-digit",
        year: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit",
        hour12: true,
      });
}

function App() {
  const [summary, setSummary] = useState(null);
  const [colors, setColors] = useState([]);
  const [types, setTypes] = useState([]);
  const [recent, setRecent] = useState([]);

  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [error, setError] = useState("");
  const [lastUpdated, setLastUpdated] = useState(null);

  const [search, setSearch] = useState("");
  const [directionFilter, setDirectionFilter] = useState("All");

  const loadDashboard = useCallback(async (manual = false) => {
    if (manual) setRefreshing(true);

    try {
      setError("");

      const endpoints = [
        `${API}/api/summary`,
        `${API}/api/colors`,
        `${API}/api/types`,
        `${API}/api/recent`,
      ];

      const responses = await Promise.all(
        endpoints.map((url) => fetch(url, { cache: "no-store" }))
      );

      const failed = responses.find((response) => !response.ok);

      if (failed) {
        throw new Error(`Backend request failed: HTTP ${failed.status}`);
      }

      const [summaryData, colorsData, typesData, recentData] =
        await Promise.all(responses.map((response) => response.json()));

      setSummary(summaryData);
      setColors(getArray(colorsData, ["colors", "data", "results"]));
      setTypes(getArray(typesData, ["types", "data", "results"]));
      setRecent(getArray(recentData, ["recent", "data", "results"]));
      setLastUpdated(new Date());
    } catch (err) {
      setError(
        `${err.message}. Make sure FastAPI is running on port 8000.`
      );
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();

    const interval = setInterval(() => loadDashboard(), 5000);

    return () => clearInterval(interval);
  }, [loadDashboard]);

  const total = Number(summary?.total_vehicles ?? 0);
  const downward = Number(summary?.downward_count ?? 0);
  const upward = Number(summary?.upward_count ?? 0);

  const colorStyles = {
    Blue: "#3b82f6",
    Purple: "#a855f7",
    Gray: "#9ca3af",
    Grey: "#9ca3af",
    Black: "#374151",
    White: "#e5e7eb",
    Red: "#ef4444",
    Green: "#22c55e",
    Yellow: "#eab308",
    Orange: "#f97316",
    Silver: "#94a3b8",
    Brown: "#92400e",
  };

  const colorRows = colors.map((item) => ({
    label: getLabel(item, ["vehicle_color", "color", "name", "label"]),
    count: getCount(item),
  }));

  const typeRows = types.map((item) => ({
    label: getLabel(item, ["vehicle_type", "type", "name", "label"]),
    count: getCount(item),
  }));

  const maxColor = Math.max(1, ...colorRows.map((item) => item.count));
  const maxType = Math.max(1, ...typeRows.map((item) => item.count));

  const filteredRecords = recent.filter((item) => {
    const searchableText = [
      item.event_id,
      item.vehicle_id,
      item.vehicle_type,
      item.vehicle_color,
      item.direction,
    ]
      .join(" ")
      .toLowerCase();

    const matchesSearch = searchableText.includes(search.toLowerCase());

    const matchesDirection =
      directionFilter === "All" ||
      item.direction?.toLowerCase() === directionFilter.toLowerCase();

    return matchesSearch && matchesDirection;
  });

  // Read the actual timestamp field returned by the FastAPI backend.
  const getRecordDate = (item) =>
    item.event_timestamp ??
    item.timestamp ??
    item.created_at ??
    item.detected_at ??
    item.event_time;

  return (
    <div className="dashboard">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">VA</div>
          <div>
            <h1>Vehicle Analytics</h1>
            <p>Vehicle Detection and Monitoring System</p>
          </div>
        </div>

        <div className="header-actions">
          <div className="system-status">
            <span className="status-dot" />
            Analytics Dashboard
          </div>

          <button
            className="refresh-btn"
            onClick={() => loadDashboard(true)}
            disabled={refreshing}
          >
            {refreshing ? "Refreshing..." : "↻ Refresh Data"}
          </button>
        </div>
      </header>

      <main>
        {error && (
          <div className="error-message">
            <span>{error}</span>
            <button onClick={() => loadDashboard(true)}>Retry</button>
          </div>
        )}

        <section className="welcome-section">
          <div>
            <p className="eyebrow">OVERVIEW</p>
            <h2>Vehicle Analytics Dashboard</h2>
            <p className="welcome-description">
              Monitor detected vehicles, traffic direction, vehicle types,
              and colour distribution.
            </p>
          </div>

          <div className="update-time">
            <span className="status-dot" />
            {lastUpdated
              ? `Last updated: ${lastUpdated.toLocaleTimeString()}`
              : "Waiting for data..."}
          </div>
        </section>

        <section className="stats-grid">
          <article className="stat-card blue-card">
            <div className="stat-top">
              <span>Total Vehicles</span>
              <span className="stat-icon">▣</span>
            </div>
            <h2>{loading ? "..." : total.toLocaleString()}</h2>
            <p>Total vehicles detected</p>
          </article>

          <article className="stat-card green-card">
            <div className="stat-top">
              <span>Downward Traffic</span>
              <span className="stat-icon">↓</span>
            </div>
            <h2>{loading ? "..." : downward.toLocaleString()}</h2>
            <p>Vehicles moving downward</p>
          </article>

          <article className="stat-card purple-card">
            <div className="stat-top">
              <span>Upward Traffic</span>
              <span className="stat-icon">↑</span>
            </div>
            <h2>{loading ? "..." : upward.toLocaleString()}</h2>
            <p>Vehicles moving upward</p>
          </article>

          <article className="stat-card orange-card">
            <div className="stat-top">
              <span>Vehicle Categories</span>
              <span className="stat-icon">◇</span>
            </div>
            <h2>{loading ? "..." : typeRows.length}</h2>
            <p>Different vehicle types detected</p>
          </article>
        </section>

        <section className="charts-grid">
          <article className="panel chart-panel">
            <div className="panel-heading">
              <div>
                <h3>Vehicle Type Distribution</h3>
                <p>Breakdown by detected vehicle category</p>
              </div>
              <span className="chart-heading-icon">▥</span>
            </div>

            {loading ? (
              <div className="loading">Loading vehicle types...</div>
            ) : typeRows.length === 0 ? (
              <div className="empty">No vehicle type data available.</div>
            ) : (
              <div className="chart-list">
                {typeRows.map((item, index) => (
                  <div className="bar-item" key={`${item.label}-${index}`}>
                    <div className="bar-label">
                      <span>{item.label}</span>
                      <strong>{item.count}</strong>
                    </div>
                    <div className="bar-background">
                      <div
                        className="bar-fill type-fill"
                        style={{
                          width: `${(item.count / maxType) * 100}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </article>

          <article className="panel chart-panel">
            <div className="panel-heading">
              <div>
                <h3>Vehicle Colour Distribution</h3>
                <p>Breakdown by detected vehicle colour</p>
              </div>
              <span className="chart-heading-icon">◉</span>
            </div>

            {loading ? (
              <div className="loading">Loading vehicle colours...</div>
            ) : colorRows.length === 0 ? (
              <div className="empty">No vehicle colour data available.</div>
            ) : (
              <div className="chart-list">
                {colorRows.map((item, index) => (
                  <div className="bar-item" key={`${item.label}-${index}`}>
                    <div className="bar-label">
                      <span className="colour-label">
                        <span
                          className="color-dot"
                          style={{
                            background:
                              colorStyles[item.label] ?? "#64748b",
                          }}
                        />
                        {item.label}
                      </span>
                      <strong>{item.count}</strong>
                    </div>
                    <div className="bar-background">
                      <div
                        className="bar-fill"
                        style={{
                          width: `${(item.count / maxColor) * 100}%`,
                          background:
                            colorStyles[item.label] ?? "#64748b",
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            )}
          </article>
        </section>

        <section className="panel recent-panel">
          <div className="panel-heading records-heading">
            <div>
              <h3>Recent Vehicle Detections</h3>
              <p>View and search the latest detection records</p>
            </div>
            <span className="record-count">
              {filteredRecords.length} Records
            </span>
          </div>

          <div className="table-filters">
            <input
              type="text"
              placeholder="Search vehicle, type, colour or ID..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />

            <select
              value={directionFilter}
              onChange={(event) => setDirectionFilter(event.target.value)}
            >
              <option value="All">All Directions</option>
              <option value="Downward">Downward</option>
              <option value="Upward">Upward</option>
            </select>

            {(search || directionFilter !== "All") && (
              <button
                className="clear-btn"
                onClick={() => {
                  setSearch("");
                  setDirectionFilter("All");
                }}
              >
                Clear Filters
              </button>
            )}
          </div>

          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Event ID</th>
                  <th>Vehicle ID</th>
                  <th>Vehicle Type</th>
                  <th>Colour</th>
                  <th>Direction</th>
                  <th>Date &amp; Time</th>
                </tr>
              </thead>

              <tbody>
                {loading ? (
                  <tr>
                    <td colSpan="6" className="empty">
                      Loading detection records...
                    </td>
                  </tr>
                ) : filteredRecords.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="empty">
                      No matching vehicle records found.
                    </td>
                  </tr>
                ) : (
                  filteredRecords.map((item, index) => (
                    <tr
                      key={item.event_id ?? `${item.vehicle_id}-${index}`}
                    >
                      <td>#{item.event_id ?? "—"}</td>
                      <td>{item.vehicle_id ?? "—"}</td>
                      <td>{item.vehicle_type ?? "—"}</td>
                      <td>
                        <span className="table-colour">
                          <span
                            className="color-dot"
                            style={{
                              background:
                                colorStyles[item.vehicle_color] ?? "#64748b",
                            }}
                          />
                          {item.vehicle_color ?? "—"}
                        </span>
                      </td>
                      <td>
                        <span
                          className={`direction ${
                            item.direction?.toLowerCase() === "upward"
                              ? "upward"
                              : "downward"
                          }`}
                        >
                          {item.direction ?? "—"}
                        </span>
                      </td>
                      <td>{formatDate(getRecordDate(item))}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </main>

      <footer>
        <h3>Vehicle Analytics System</h3>
        <p>Automated vehicle detection and traffic analytics</p>
        <span>
          Powered by Python, FastAPI, YOLO, OpenCV, React and PostgreSQL
        </span>
      </footer>
    </div>
  );
}

export default App;