# Demo script (about 5 minutes)

1. Home: "BurnGuard screens electronic parts for early failure during burn-in."
2. Live test: Voltage regulator, Satellite, A healthy part. Show PASS.
3. Change settings, choose Drift. Show the charts: temperature rises, voltage falls.
4. New test: Sensor module, Satellite. Show STOP: plain rules check limits before any AI.
5. History: open the PDF report of test 3.
6. Dashboard: show a flagged component; "the system suggests, the engineer decides."
7. Close with the limits: simulated data; next step is real readings.

## Likely questions
- Which models? Isolation Forest and an autoencoder; the final score is their average.
- Why two? They judge "unusual" in different ways.
- Where does 0.33 come from? The cut-off chosen in the Phase 5 evaluation.
- How was it checked? 440 new simulated parts: 199 of 200 healthy passed, no faulty part passed.
