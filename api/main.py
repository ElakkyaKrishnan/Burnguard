from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel
from api.live_routes import router as live_router
from api.live_report import router as report_router
from api import queries, reports
 
app = FastAPI(title="BurnGuard API")
app.include_router(live_router)
app.include_router(report_router)
# Let the React dashboard (which runs on another port) call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_methods=["*"],
    allow_headers=["*"],
)
 
 
class Decision(BaseModel):
    decision: str          # accept, retest or scrap
    note: str = ""
 
 
@app.get("/summary")
def get_summary():
    return queries.summary()
 
 
@app.get("/components")
def get_components(flagged_only: bool = False, limit: int = 50, offset: int = 0):
    return queries.list_components(flagged_only, limit, offset)
 
 
@app.get("/components/{component_id}")
def get_component(component_id: str):
    component = queries.get_component(component_id)
    if component is None:
        raise HTTPException(status_code=404, detail="Component not found")
    return component
 
 
@app.get("/components/{component_id}/readings")
def get_readings(component_id: str):
    readings = queries.get_readings(component_id)
    if not readings:
        raise HTTPException(status_code=404, detail="Component not found")
    return readings
 
 
@app.get("/models")
def get_models():
    return queries.get_models()
 
 
@app.post("/components/{component_id}/decision")
def post_decision(component_id: str, body: Decision):
    try:
        return queries.save_decision(component_id, body.decision, body.note)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

@app.get("/report.csv")
def report_csv():
    return Response(
        content=reports.make_csv(),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=burnguard_report.csv"},
    )
 
 
@app.get("/report.pdf")
def report_pdf():
    return Response(
        content=reports.make_pdf(),
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=burnguard_report.pdf"},
    )