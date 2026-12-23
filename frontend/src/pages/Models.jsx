import { getModels } from "../api";
import useFetch from "../useFetch";
 
const NAMES = {
  isolation_forest: "Isolation Forest",
  autoencoder: "Autoencoder",
  final_score: "Both combined",
};
 
export default function Models() {
  const { data, error, loading } = useFetch(() => getModels(), []);
 
  if (error) return <div className="error">{error}</div>;
  if (loading) return <p className="muted">Loading...</p>;
 
  return (
    <div>
      <h2 style={{ marginTop: 0 }}>How well do the models work?</h2>
      <p className="note">
        Measured on 250 components the cut-off never saw (30 of them faulty).
      </p>
 
      <table className="numbers">
        <thead>
          <tr>
            <th>Model</th><th>Cut-off</th><th>Precision</th><th>Recall</th>
            <th>F1</th><th>AUC</th>
          </tr>
        </thead>
        <tbody>
          {data.map((m) => (
            <tr key={m.model}>
              <td><strong>{NAMES[m.model] || m.model}</strong></td>
              <td>{m.threshold}</td>
              <td>{m.precision.toFixed(3)}</td>
              <td>{m.recall.toFixed(3)}</td>
              <td>{m.f1.toFixed(3)}</td>
              <td>{m.auc.toFixed(3)}</td>
            </tr>
          ))}
        </tbody>
      </table>
 
      <h2>In plain words</h2>
      {data.map((m) => (
        <p key={m.model}>
          <strong>{NAMES[m.model] || m.model}:</strong> caught {m.tp} of{" "}
          {m.tp + m.fn} faulty components, with {m.fp} false{" "}
          {m.fp === 1 ? "alarm" : "alarms"}.
        </p>
      ))}
      <p className="note">
        Recall matters most: a missed fault is far worse than a false alarm.
      </p>
    </div>
  );
}