import { useEffect, useState } from 'react'
import App from './App.jsx'
import Wizard from './Wizard.jsx'
import History from './History.jsx'
import './theme.css'

const MODULES = {
  test: ['Live test', 'Simulation', 'Put a virtual part in the socket and get a verdict.'],
  csv: ['CSV test', 'Your readings', 'Upload voltage, current and temperature readings.'],
  history: ['History', 'Records', 'See every test you have run.'],
  dash: ['Dashboard', 'Engineer review', 'Check the flagged components and decide.'],
}
const read = () => window.location.hash.slice(1)

export default function Root() {
  const [page, setPage] = useState(read)
  useEffect(() => {
    const change = () => setPage(read())
    window.addEventListener('hashchange', change)
    return () => window.removeEventListener('hashchange', change)
  }, [])

  const home = !MODULES[page]
  return (
    <>
      <header className="mx-head">
        <a className="mx-logo" href="#home">BurnGuard</a>
        <nav>
          {Object.entries(MODULES).map(([key, [name]]) => (
            <a key={key} href={`#${key}`} aria-current={page === key ? 'page' : undefined}>{name}</a>
          ))}
        </nav>
      </header>
      {home ? (
        <main>
          <section className="mx-hero">
            <iframe src="/medusa.html" title="Robot jellyfish that opens and reassembles" />
            <div className="mx-copy">
              <p className="mx-kicker">Burn-in test simulator / early failure screening</p>
              <h1>Prevent the flame before it spreads<em>/</em></h1>
              <ul>
                <li>Be aware. Be prepared. Be safe.</li>
                <li>Think before you run. Protect before you fail.</li>
              </ul>
              <a className="mx-start" href="#test">Start a test</a>
            </div>
          </section>
          <section className="mx-cards">
            {Object.entries(MODULES).map(([key, [name, type, text]], i) => (
              <a key={key} href={`#${key}`}>
                <h2>{name}<span>0{i + 1}</span></h2>
                <small>{type}</small>
                <p>{text}</p>
              </a>
            ))}
          </section>
        </main>
      ) : (
        <>
          <iframe className="mx-float" src="/medusa.html?float" title="" aria-hidden="true" tabIndex="-1" />
          <div className="mx-page">
            <p className="mx-kicker">{MODULES[page][1]}</p>
            {page === 'test' && <Wizard key="test" />}
            {page === 'csv' && <Wizard key="csv" mode="csv" />}
            {page === 'history' && <History />}
            {page === 'dash' && <App />}
          </div>
        </>
      )}
    </>
  )
}
