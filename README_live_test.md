# Live testing (Phases 9 to 13)

## Run
    python run_pipeline.py
    uvicorn api.main:app --reload          (terminal 1, venv active)
    cd frontend; node make_medusa.mjs; npm run dev    (terminal 2)

Open http://localhost:5173

## Pages
- Live test: simulate a part and get PASS, RETEST, REJECT or STOP
- CSV test: columns voltage, current, temperature; at least 360 rows
- History: saved tests, each with a PDF report
- Dashboard: engineer review of the 500 components

## Limits
- Readings and faults are simulated; real parts would give more mistakes
- Part type changes the setup check, not the AI score
- 2 to 24 hour tests are for demonstration, not qualification
