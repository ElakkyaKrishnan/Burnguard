# BurnGuard
 
AI-based anomaly detection for burn-in test data of electronic components.
 
## What it does
 
During burn-in, components run at high temperature and voltage for hours, so that
weak ones fail early on the test bench instead of in the field. BurnGuard reads the
voltage, current and temperature of every component, finds the ones that behave
unusually, and shows them to an engineer with a reason. The engineer makes the
final decision: accept, retest or scrap.
 
The data is simulated (500 components, 12% faulty, with four fault types: drift,
thermal runaway, spikes and intermittent), because real test data is not available.
 
## How it works
 
| Step | Folder | What it does |
|---|---|---|
| 1 | simulator | Makes fake burn-in data, with faults and sensor glitches |
| 2 | preprocessing | Removes single-reading sensor glitches, keeps real faults |
| 3 | features | Turns each component into 19 numbers (slope, noise, outliers...) |
| 4 | models | Isolation Forest and an autoencoder give each component a score |
| 5 | evaluation | Chooses a cut-off and measures precision, recall, F1 and AUC |
| 6 | api | SQLite database and a FastAPI backend |
| 7 | frontend | React dashboard |
| 8 | api/reports.py | CSV and PDF reports |
 
## Results
 
Measured on 250 components that the cut-off never saw (30 of them faulty):
 
| Model | Precision | Recall | F1 | AUC |
|---|---|---|---|---|
| Isolation Forest | 0.968 | 1.000 | 0.984 | 0.998 |
| Autoencoder | 0.882 | 1.000 | 0.938 | 0.995 |
| Both combined | 0.968 | 1.000 | 0.984 | 0.996 |
 
These results are on simulated data with fairly clear faults. Real data would give
lower numbers.
 
## Setup
 
You need Python 3.11 or newer, and Node.js 20.19 or newer for the dashboard.
 
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
 
## Run
 
1. Build everything (about 10 seconds):
 
   ```
   python run_pipeline.py
   ```
 
2. Start the API (the interactive docs are at http://127.0.0.1:8000/docs):
 
   ```
   uvicorn api.main:app --reload
   ```
 
3. In a second terminal, start the dashboard (opens at http://localhost:5173):
 
   ```
   cd frontend
   npm install
   npm run dev
   ```
 
4. Reports: use the Export buttons in the dashboard, or run
   `python -m api.reports` to save `reports/burnguard_report.csv` and `.pdf`.
 
## Folder structure
 
```
burnguard/
├── simulator/        fake data generator
├── preprocessing/    glitch cleaner
├── features/         feature extraction
├── models/           Isolation Forest and autoencoder
├── evaluation/       cut-off, metrics, plots
├── api/              database, queries, FastAPI, reports
├── frontend/         React dashboard
├── data/             generated files (not in Git)
├── reports/          exported reports (not in Git)
└── run_pipeline.py   runs steps 1 to 6 in order
```
 
## Limitations
 
- The data is simulated, so results are better than real data would give.
- The cleaner cannot test the very first and last reading of a signal, because
  they have only one neighbour. A glitch there can slip through.
- The cut-off was chosen on one split of 250 components. It is a good start, not
  a final setting.
 
## Ideas for next steps
 
- An LSTM autoencoder that reads the raw signals instead of the 19 features
- Harder tests: milder faults, more noise, more glitches
- Real burn-in data, and a login for engineers