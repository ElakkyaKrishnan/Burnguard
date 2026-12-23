import { useState } from "react";
import { getComponent, getReadings, saveDecision } from "../api";
import useFetch from "../useFetch";
import LineChart from "../components/LineChart";
 
const SIGNALS = ["voltage", "current", "temperature"];
const STATS = ["mean", "std", "max", "slope", "noise", "outliers"];
 
function ScoreCard({ label, value }) {
  return (
    <div className="card">
      <div className="label">{label}</div>
      <div className="value">{value.toFixed(2)}</div>
    </div>
  );
}
 
function show(value) {
  const n = Number(value);
  if (Number.isInteger(n)) return String(n);
  return Math.abs(n) < 0.1 ? n.toFixed(4) : n.toFixed(2);
}
 
export default function Detail({ id, onBack }) {
  const [version, setVersion] = useState(0);      // changes after saving, to reload
  const [note, setNote] = useState("");
  const [message, setMessage] = useState("");
 
  const component = useFetch(() => getComponent(id), [id, version]);
  const readings = useFetch(() => getReadings(id), [id]);
 
  async function decide(decision) {
    try {
      await saveDecision(id, decision, note);
      setMessage(`Saved: ${decision}`);
      setVersion((v) => v + 1);
    } catch (err) {
      setMessage(`Could not save: ${err.message}`);
    }
  }
 
  if (component.error) return <div className="error">{component.error}</div>;
  if (!component.data) return <p className="muted">Loading...</p>;
 
  const c = component.data;
  const f = c.features;
 
  return (
    <div>
      <button className="back" onClick={onBack}>← Back to the list</button>
 
      <div className="title-row">
        <h2>{c.component_id}</h2>
        <span className={`badge ${c.flagged ? "red" : "green"}`}>
          {c.flagged ? "Flagged" : "OK"}
        </span>
        <span className="muted">rank {c.rank} of 500</span>
      </div>
 
      <div className="cards three" style={{ marginTop: 16 }}>
        <ScoreCard label="Final score" value={c.final_score} />
        <ScoreCard label="Isolation Forest" value={c.isolation_forest} />
        <ScoreCard label="Autoencoder" value={c.autoencoder} />
      </div>
 
      <div className={`reason-box ${c.flagged ? "" : "ok"}`}>
        {c.flagged
          ? <span><strong>Why it was flagged:</strong> {c.reason}</span>
          : <span>This component looks normal. No reason to flag it.</span>}
      </div>
 
      <div className="decision">
        <strong>Engineer's decision</strong>{" "}
        {c.decision
          ? <span className={`tag ${c.decision}`}>{c.decision}</span>
          : <span className="muted">not reviewed yet</span>}
        <div className="buttons">
          <button className="accept" onClick={() => decide("accept")}>Accept</button>
          <button className="retest" onClick={() => decide("retest")}>Retest</button>
          <button className="scrap" onClick={() => decide("scrap")}>Scrap</button>
        </div>
        <input
          placeholder="Add a note (optional)"
          value={note}
          onChange={(e) => setNote(e.target.value)}
        />
        {message && <div className="message">{message}</div>}
      </div>
 
      <h2>Readings during burn-in</h2>
      {readings.data && (
        <div className="charts">
          <LineChart title="Temperature (°C)" color="#e53935"
            points={readings.data.map((r) => ({ x: r.minute, y: r.temperature }))} />
          <LineChart title="Current (A)" color="#1e88e5"
            points={readings.data.map((r) => ({ x: r.minute, y: r.current }))} />
          <LineChart title="Voltage (V)" color="#43a047"
            points={readings.data.map((r) => ({ x: r.minute, y: r.voltage }))} />
        </div>
      )}
 
      <h2>The numbers the models looked at</h2>
      <table className="features numbers">
        <thead>
          <tr><th></th>{SIGNALS.map((s) => <th key={s}>{s}</th>)}</tr>
        </thead>
        <tbody>
          {STATS.map((stat) => (
            <tr key={stat}>
              <td>{stat}</td>
              {SIGNALS.map((s) => <td key={s}>{show(f[`${s}_${stat}`])}</td>)}
            </tr>
          ))}
          <tr>
            <td>current / temperature link</td>
            <td colSpan="3">{show(f.corr_current_temp)}</td>
          </tr>
        </tbody>
      </table>
      <p className="note">
        Warm-up (the first 30 minutes) is not counted in these numbers.
      </p>
    </div>
  );
}