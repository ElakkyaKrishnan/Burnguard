import { useEffect, useState } from 'react'
import './wizard.css'

const API = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000'
const FIELDS = [
  ['voltage', 'Test voltage (V)'], ['current', 'Normal current (A)'],
  ['temperature', 'Test temperature (°C)'], ['max_voltage', 'Voltage limit (V)'],
  ['max_temperature', 'Temperature limit (°C)'], ['hours', 'Test length (2 to 24 hours)'],
]
const HEADLINES = {
  pass: 'Pass: no fault found', retest: 'Retest: not sure, test it again',
  reject: 'Reject: do not use this part', fix_setup: 'Stop: fix the setup first',
}
const label = (text) => text.replace('_', ' ')

async function call(path, options) {
  const response = await fetch(API + path, options)
  const data = await response.json()
  if (!response.ok) {
    throw new Error(typeof data.detail === 'string' ? data.detail : 'Check the values you typed.')
  }
  return data
}

function Chart({ readings, signal }) {
  const values = readings.map((r) => r[signal])
  const low = Math.min(...values)
  const high = Math.max(...values)
  const points = values
    .map((v, i) => `${(i / (values.length - 1)) * 300},${95 - ((v - low) / (high - low || 1)) * 90}`)
    .join(' ')
  return (
    <figure>
      <figcaption>{signal}: {low.toFixed(2)} to {high.toFixed(2)}</figcaption>
      <svg viewBox="0 0 300 100" role="img" aria-label={`${signal} over the test`}>
        <polyline points={points} fill="none" stroke="currentColor" />
      </svg>
    </figure>
  )
}

function Choices({ items, value, onPick }) {
  return (
    <div className="wz-grid">
      {Object.entries(items).map(([key, item]) => (
        <button key={key} aria-pressed={value === key} onClick={() => onPick(key)}>{item.name}</button>
      ))}
    </div>
  )
}

export default function Wizard({ mode = 'simulated' }) {
  const [options, setOptions] = useState(null)
  const [step, setStep] = useState(1)
  const [part, setPart] = useState('')
  const [mission, setMission] = useState('')
  const [settings, setSettings] = useState({})
  const [fault, setFault] = useState('surprise')
  const [file, setFile] = useState(null)
  const source = mode
  const [result, setResult] = useState(null)
  const [reveal, setReveal] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    call('/live/options').then(setOptions)
      .catch(() => setError('Cannot reach the API. Start uvicorn, then reload this page.'))
  }, [])

  if (!options) return <main className="wz"><p>{error || 'Loading…'}</p></main>

  function pickPart(key) {
    setPart(key)
    setSettings({ ...options.parts[key], hours: 6 })
  }

  function go(next) {
    setError('')
    setStep(next)
  }

  async function run() {
    setBusy(true)
    setError('')
    const values = { part, mission }
    FIELDS.forEach(([key]) => {
      if (settings[key] !== '') values[key] = Number(settings[key])
    })
    try {
      let request
      if (source === 'csv') {
        const body = new FormData()
        Object.entries(values).forEach(([k, v]) => body.append(k, v))
        body.append('file', file)
        request = call('/live/upload', { method: 'POST', body })
      } else {
        request = call('/live/test', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ ...values, fault }),
        })
      }
      setResult(await request)
      setReveal(false)
      setStep(4)
    } catch (e) {
      setError(e.message)
    }
    setBusy(false)
  }

  return (
    <main className="wz">
      {step === 1 && (
        <>
          <h1>What are you testing?</h1>
          <Choices items={options.parts} value={part} onPick={pickPart} />
          <button className="wz-next" disabled={!part} onClick={() => go(2)}>Next</button>
        </>
      )}
      {step === 2 && (
        <>
          <h1>Where will it be used?</h1>
          <Choices items={options.missions} value={mission} onPick={setMission} />
          <button onClick={() => go(1)}>Back</button>
          <button className="wz-next" disabled={!mission} onClick={() => go(3)}>Next</button>
        </>
      )}
      {step === 3 && (
        <>
          <h1>Your settings</h1>
          <div className="wz-grid">
            {FIELDS.map(([key, text]) => (
              <label key={key}>{text}
                <input type="number" step="any" value={settings[key]}
                  onChange={(e) => setSettings({ ...settings, [key]: e.target.value })} />
              </label>
            ))}
            {source === 'csv' ? (
              <label>CSV file
                <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])} />
              </label>
            ) : (
              <label>Part in the test socket
                <select value={fault} onChange={(e) => setFault(e.target.value)}>
                  {options.faults.map((f) => <option key={f} value={f}>{label(f)}</option>)}
                </select>
              </label>
            )}
          </div>
          <button onClick={() => go(2)}>Back</button>
          <button className="wz-next" disabled={busy || (source === 'csv' && !file)} onClick={run}>
            {busy ? 'Testing…' : 'Run test'}
          </button>
        </>
      )}
      {step === 4 && result && (
        <>
          <h1 className={`wz-${result.verdict}`}>{HEADLINES[result.verdict]}</h1>
          {[...result.problems, ...result.warnings].map((line) => <p key={line}>{line}</p>)}
          {result.readings && (
            <>
              <p>Score {result.final_score.toFixed(2)} (retest from {result.watch}, reject from {result.cutoff})</p>
              <p><b>Why:</b> {result.why}</p>
              <p><b>Suggestion:</b> {result.suggestion}</p>
              {['temperature', 'current', 'voltage'].map((s) => (
                <Chart key={s} signal={s} readings={result.readings} />
              ))}
              {result.true_fault && (reveal
                ? <p>The part in the socket: {label(result.true_fault)}</p>
                : <button onClick={() => setReveal(true)}>Show the truth</button>)}
            </>
          )}
          {result.id && <p><a href={`${API}/live/history/${result.id}/report.pdf`}>Download PDF report</a></p>}
          <button onClick={() => go(3)}>Change settings</button>
          <button className="wz-next" onClick={() => { setResult(null); go(1) }}>New test</button>
        </>
      )}
      {error && <p className="wz-reject" role="alert">{error}</p>}
    </main>
  )
}
