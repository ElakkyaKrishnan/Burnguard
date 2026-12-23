import { useState } from "react";
import { getSummary, getComponents } from "../api";
import useFetch from "../useFetch";
import { REPORT_CSV, REPORT_PDF } from "../api";

function Card({ label, value, color }) {
  return (
    <div className={`card ${color || ""}`}>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
    </div>
  );
}
 
export default function Overview({ onOpen }) {
  const [flaggedOnly, setFlaggedOnly] = useState(true);
  const [limit, setLimit] = useState(25);
 
  const summary = useFetch(() => getSummary(), []);
  const list = useFetch(
    () => getComponents(flaggedOnly, limit),
    [flaggedOnly, limit]
  );
 
  const error = summary.error || list.error;
  if (error) {
    return (
      <div className="error">
        Cannot reach the API: {error}. Is the server running?
      </div>
    );
  }
 
  const s = summary.data;
  const rows = list.data || [];
 
  return (
    <div>
      {s && (
        <div className="cards">
          <Card label="Components tested" value={s.total} />
          <Card label="Flagged as suspicious" value={s.flagged} color="red" />
          <Card label="Passed" value={s.passed} color="green" />
          <Card label="Reviewed by an engineer" value={s.reviewed} />
        </div>
      )}
 
      <div className="toolbar">
        <h2 style={{ margin: 0 }}>Components, most suspicious first</h2>
        <label>
          <input
            type="checkbox"
            checked={flaggedOnly}
            onChange={(e) => { setFlaggedOnly(e.target.checked); setLimit(25); }}
          />{" "}
          Flagged only
        </label>
        <div className="export">
          <a className="button" href={REPORT_CSV}>Export CSV</a>
          <a className="button" href={REPORT_PDF}>Export PDF</a>
        </div>
      </div>
 
      <table>
        <thead>
          <tr>
            <th>Rank</th><th>Component</th><th>Score</th><th>Status</th>
            <th>Why it was flagged</th><th>Decision</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr
              key={row.component_id}
              className="row"
              onClick={() => onOpen(row.component_id)}
            >
              <td>{row.rank}</td>
              <td><strong>{row.component_id}</strong></td>
              <td>
                <span className="bar">
                  <div
                    className={`fill ${row.flagged ? "red" : "green"}`}
                    style={{ width: `${row.final_score * 100}%` }}
                  />
                </span>
                <span className="score-text">{row.final_score.toFixed(2)}</span>
              </td>
              <td>
                <span className={`badge ${row.flagged ? "red" : "green"}`}>
                  {row.flagged ? "Flagged" : "OK"}
                </span>
              </td>
              <td className="reason">{row.reason}</td>
              <td>
                {row.decision
                  ? <span className={`tag ${row.decision}`}>{row.decision}</span>
                  : <span className="muted">not reviewed</span>}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
 
      {rows.length === limit && (
        <button className="more" onClick={() => setLimit(limit + 25)}>
          Show 25 more
        </button>
      )}
    </div>
  );
}