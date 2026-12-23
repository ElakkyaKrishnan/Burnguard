import io
import threading
import numpy as np
import pandas as pd
from fastapi import APIRouter, File, Form, HTTPException, Query, UploadFile
from pydantic import BaseModel
from live import history
from live.engine import analyse, run_test
from live.profiles import MISSIONS, PARTS, build_profile, check_setup
from live.simulate import FAULTS, STRENGTH
router = APIRouter(prefix="/live", tags=["live test"])
lock = threading.Lock()   # the simulator shares one random generator
SIGNALS = ["voltage", "current", "temperature"]
READINGS = 360            # the models learned from 360 readings
class Settings(BaseModel):
    part: str
    mission: str
    hours: float = 6
    voltage: float | None = None
    current: float | None = None
    temperature: float | None = None
    max_voltage: float | None = None
    max_temperature: float | None = None
class TestRequest(Settings):
    fault: str = "surprise"
    severity: str = "medium"
    seed: int | None = None
def make_profile(settings):
    try:
        return build_profile(**settings)
    except ValueError as error:
        raise HTTPException(400, str(error))
@router.get("/options")
def options():
    """Everything the wizard needs to draw its three steps."""
    return {"parts": PARTS, "missions": MISSIONS,
            "faults": ["surprise", "none", *FAULTS], "severities": list(STRENGTH)}
@router.post("/test")
def test(request: TestRequest):
    data = request.model_dump()
    fault, severity, seed = (data.pop(k) for k in ("fault", "severity", "seed"))
    if fault not in ["surprise", "none", *FAULTS] or severity not in STRENGTH:
        raise HTTPException(400, "unknown fault or severity")
    if seed is not None and seed < 0:
        raise HTTPException(400, "seed must be 0 or more")
    profile = make_profile(data)
    with lock:
        result = run_test(profile, fault, severity, seed)
    if result["verdict"] != "fix_setup":
        result["id"] = history.save("simulated", profile, result)
    return result
def read_csv(raw):
    """Check the user's file and pick 360 evenly spaced rows."""
    try:
        df = pd.read_csv(io.BytesIO(raw))
        df.columns = [c.strip().lower() for c in df.columns]
        df = df[SIGNALS].apply(pd.to_numeric)
    except (ValueError, KeyError):
        raise HTTPException(400, "CSV needs number columns: voltage, current, temperature")
    if len(df) < READINGS or not np.isfinite(df.values).all():
        raise HTTPException(400, f"Need at least {READINGS} rows with no empty cells")
    rows = np.linspace(0, len(df) - 1, READINGS).round().astype(int)
    return df.iloc[rows].reset_index(drop=True)
@router.post("/upload")
def upload(file: UploadFile = File(...), part: str = Form(...),
           mission: str = Form(...), hours: float = Form(6),
           voltage: float | None = Form(None), current: float | None = Form(None),
           temperature: float | None = Form(None),
           max_voltage: float | None = Form(None),
           max_temperature: float | None = Form(None)):
    profile = make_profile(dict(
        part=part, mission=mission, hours=hours, voltage=voltage, current=current,
        temperature=temperature, max_voltage=max_voltage,
        max_temperature=max_temperature))
    problems, warnings = check_setup(profile)
    if problems:
        return {"verdict": "fix_setup", "problems": problems, "warnings": warnings}
    raw = file.file.read(5_000_001)
    if len(raw) > 5_000_000:
        raise HTTPException(400, "File is larger than 5 MB")
    df = read_csv(raw)
    df.insert(0, "minute", (np.arange(READINGS) * hours * 60 / READINGS).round(2))
    result = {**analyse(df, profile), "problems": [], "warnings": warnings,
              "readings": df.round(6).to_dict("records")}
    result["id"] = history.save("csv", profile, result)
    return result
@router.get("/history")
def test_history(limit: int = Query(20, ge=1, le=100)):
    return history.latest(limit)
@router.get("/history/{test_id}")
def test_detail(test_id: int):
    item = history.one(test_id)
    if item is None:
        raise HTTPException(404, "No test with this id")
    return item
