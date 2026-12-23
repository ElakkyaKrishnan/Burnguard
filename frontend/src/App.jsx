import { useState } from "react";
import Overview from "./pages/Overview";
import Detail from "./pages/Detail";
import Models from "./pages/Models";
import "./App.css";
 
export default function App() {
  const [view, setView] = useState({ page: "overview" });
 
  return (
    <div className="app">
      <header>
        <h1>BurnGuard</h1>
        <nav>
          <button
            className={view.page !== "models" ? "active" : ""}
            onClick={() => setView({ page: "overview" })}
          >
            Components
          </button>
          <button
            className={view.page === "models" ? "active" : ""}
            onClick={() => setView({ page: "models" })}
          >
            Models
          </button>
        </nav>
      </header>
      <main>
        {view.page === "overview" && (
          <Overview onOpen={(id) => setView({ page: "detail", id })} />
        )}
        {view.page === "detail" && (
          <Detail id={view.id} onBack={() => setView({ page: "overview" })} />
        )}
        {view.page === "models" && <Models />}
      </main>
    </div>
  );
}