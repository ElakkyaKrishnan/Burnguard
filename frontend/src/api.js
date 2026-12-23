const BASE = "http://127.0.0.1:8000";
 
async function request(path, options) {
  const response = await fetch(BASE + path, options);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "Request failed (" + response.status + ")");
  }
  return response.json();
}
 
// Addresses that download a file when opened
export const REPORT_CSV = BASE + "/report.csv";
export const REPORT_PDF = BASE + "/report.pdf";

export const getSummary = () => request("/summary");
 
export const getComponents = (flaggedOnly, limit) =>
  request(`/components?flagged_only=${flaggedOnly}&limit=${limit}`);
 
export const getComponent = (id) => request(`/components/${id}`);
 
export const getReadings = (id) => request(`/components/${id}/readings`);
 
export const getModels = () => request("/models");
 
export const saveDecision = (id, decision, note) =>
  request(`/components/${id}/decision`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision, note }),
  });