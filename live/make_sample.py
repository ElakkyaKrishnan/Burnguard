from live.profiles import build_profile
from live.simulate import simulate_test
df = simulate_test(build_profile("regulator", "satellite"), "drift", "medium", seed=7)
df.to_csv("data/sample_drift.csv", index=False)
print("Saved data/sample_drift.csv:", len(df), "rows")
