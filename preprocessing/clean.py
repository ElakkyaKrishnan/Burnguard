import numpy as np
import pandas as pd
# A reading is a glitch if it jumps at least this far away from BOTH neighbours
THRESHOLDS = {"voltage": 1.0, "current": 0.7, "temperature": 15.0}
 
 
def find_glitches(values, threshold):
    """Return the positions of single-reading glitches.
    A glitch jumps far above (or far below) BOTH of its neighbours."""
    v = np.asarray(values, dtype=float)
    up = (v[1:-1] - v[:-2] > threshold) & (v[1:-1] - v[2:] > threshold)
    down = (v[:-2] - v[1:-1] > threshold) & (v[2:] - v[1:-1] > threshold)
    return np.where(up | down)[0] + 1      # +1 because we skipped the first reading
 
def repair(values, positions):
    """Replace each glitch with the average of its two neighbours."""
    fixed = np.array(values, dtype=float)
    for k in positions:
        fixed[k] = (fixed[k - 1] + fixed[k + 1]) / 2
    return fixed
 
def clean_component(df):
    """Clean the three signals of ONE component. Returns (clean table, glitches)."""
    df = df.sort_values("minute").copy()
    found = []
    for signal, threshold in THRESHOLDS.items():
        positions = find_glitches(df[signal].values, threshold)
        for k in positions:
            minute = int(df["minute"].iloc[k])
            found.append((df["component_id"].iloc[0], minute, signal))
        df[signal] = repair(df[signal].values, positions)
    return df, found


def clean_all(raw):
    """Clean every component. Returns (clean readings, glitches found)."""
    cleaned, found = [], []
    for comp_id, group in raw.groupby("component_id"):
        df, f = clean_component(group)
        cleaned.append(df)
        found.extend(f)
    clean = pd.concat(cleaned, ignore_index=True)
    found = pd.DataFrame(found, columns=["component_id", "minute", "signal"])
    return clean, found

if __name__ == "__main__":
    raw = pd.read_csv("data/raw_readings.csv")
    clean, found = clean_all(raw)
 
    clean.to_csv("data/clean_readings.csv", index=False)
    found.to_csv("data/glitches_found.csv", index=False)
 
    print("Components cleaned:", clean["component_id"].nunique())
    print("Glitches found    :", len(found))
    print(found["signal"].value_counts().to_string())
    print("Saved 2 files in the data folder")