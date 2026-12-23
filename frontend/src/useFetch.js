import { useEffect, useState } from "react";
 
// Runs load() when the page opens (and whenever deps change).
// Returns { data, error, loading } so every page can show the right thing.
export default function useFetch(load, deps) {
  const [state, setState] = useState({ data: null, error: null, loading: true });
 
  useEffect(() => {
    let cancelled = false;
    setState((s) => ({ ...s, loading: true, error: null }));
 
    load()
      .then((data) => {
        if (!cancelled) setState({ data, error: null, loading: false });
      })
      .catch((err) => {
        if (!cancelled) setState({ data: null, error: err.message, loading: false });
      });
 
    return () => {
      cancelled = true;
    };
  }, deps);
 
  return state;
}