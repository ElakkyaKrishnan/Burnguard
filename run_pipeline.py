import os
import subprocess
import sys
import time
 
STEPS = [
    ("Phase 1: simulate the data", "simulator/generate.py"),
    ("Phase 2: clean the glitches", "preprocessing/clean.py"),
    ("Phase 3: extract the features", "features/extract.py"),
    ("Phase 4: run the models", "models/run_models.py"),
    ("Phase 5: evaluate the models", "evaluation/evaluate.py"),
    ("Phase 6: build the database", "api/build_database.py"),
    ("Phase 9: save the models for live tests", "models/save_models.py"), 

]
 
os.makedirs("data", exist_ok=True)       # the scripts save their files here
 
for title, script in STEPS:
    print(f"\n=== {title} ({script}) ===")
    started = time.time()
    result = subprocess.run([sys.executable, script])
    if result.returncode != 0:
        print(f"\nStopped: {script} failed. Fix it, then run this again.")
        sys.exit(1)
    print(f"--- done in {time.time() - started:.1f} seconds")
 
print("\nAll steps finished.")
print("Next: start the API (uvicorn api.main:app --reload)")
print("and the dashboard (npm run dev, inside the frontend folder).")