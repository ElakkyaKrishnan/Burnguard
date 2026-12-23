import { useEffect, useState } from 'react'

export default function History() {
  const [rows, setRows] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    fetch('http://127.0.0.1:8000/live/history')
      .then((r) => (r.ok ? r.json() : Promise.reject()))
      .then(setRows)
      .catch(() => setError('Cannot load the history. Start uvicorn, then reload.'))
  }, [])

  return (
    <main className="history">
      <h1>Test history</h1>
      {!rows && <p>{error || 'Loading…'}</p>}
      {rows?.length === 0 && <p>No tests yet. Run a live test first.</p>}
      {rows?.length > 0 && (
        <table>
          <thead>
            <tr><th>When</th><th>Part</th><th>Place</th><th>Source</th><th>Score</th><th>Verdict</th><th>Report</th></tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.id}>
                <td>{r.created_at}</td><td>{r.part}</td><td>{r.mission}</td>
                <td>{r.source}</td><td>{r.score.toFixed(2)}</td><td>{r.verdict}</td>
                <td><a href={`http://127.0.0.1:8000/live/history/${r.id}/report.pdf`}>PDF</a></td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </main>
  )
}
