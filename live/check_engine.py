import pandas as pd 
from live.engine import find_pattern, run_test, score 
from live.profiles import build_profile 
from live.simulate import FAULTS, STRENGTH 
# --- 1. Do the saved models give the same scores as Phase 4? --- 
features = pd.read_csv("data/features.csv") 
old = pd.read_csv("data/scores.csv")["final_score"] 
new = [score(row)["final_score"] for row in features.to_dict("records")] 
print("Biggest difference from Phase 4:", round((old - new).abs().max(), 4)) 
 
# --- 2. Is the fault named correctly on the 60 faulty parts of Phase 1? --- 
labels = pd.read_csv("data/labels.csv") 
rows = features[labels["is_faulty"] == 1].to_dict("records") 
truth = labels[labels["is_faulty"] == 1]["fault_type"] 
right = sum(find_pattern(row) == t for row, t in zip(rows, truth)) 
print(f"Fault named correctly: {right} of {len(rows)}") 
 
# --- 3. New parts that the models have never seen --- 
profile = build_profile("regulator", "satellite") 
tests = [("none", "medium", seed) for seed in range(1000, 1200)] 
tests += [(f, s, seed) for f in FAULTS for s in STRENGTH for seed in range(1000, 1020)] 
 
results = [] 
for fault, severity, seed in tests: 
    verdict = run_test(profile, fault, severity, seed)["verdict"] 
    name = "healthy" if fault == "none" else f"{fault} ({severity})" 
    results.append({"part": name, "verdict": verdict}) 
 
table = pd.DataFrame(results) 
counts = pd.crosstab(table["part"], table["verdict"]) 
print("\nVERDICTS ON NEW PARTS (satellite)") 
print(counts.reindex(columns=["pass", "retest", "reject"], fill_value=0).to_string()) 