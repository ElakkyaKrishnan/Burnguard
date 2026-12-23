import numpy as np
import pandas as pd
 
WARMUP = 30      # ignore the first 30 minutes: the part is still heating up
SIGNALS = ["voltage", "current", "temperature"]
 
 
def signal_features(minutes, values):
    """Describe ONE signal of ONE component with a few numbers."""
    slope = np.polyfit(minutes, values, 1)[0]          # change per minute
    noise = np.std(np.diff(values))                    # minute-to-minute jumps
    median = np.median(values)
    mad = np.median(np.abs(values - median)) + 1e-9    # usual distance from median
    outliers = np.sum(np.abs(values - median) > 6 * mad)
    return {
        "mean": values.mean(),
        "std": values.std(),
        "max": values.max(),
        "slope": slope,
        "noise": noise,
        "outliers": int(outliers),
    }
 
 
def component_features(df):
    """Turn ONE component's readings into a single row of numbers."""
    df = df[df.minute >= WARMUP]
    minutes = df["minute"].values
    row = {"component_id": df["component_id"].iloc[0]}
    for signal in SIGNALS:
        feats = signal_features(minutes, df[signal].values)
        for name, value in feats.items():
            row[f"{signal}_{name}"] = value
    row["corr_current_temp"] = np.corrcoef(df["current"], df["temperature"])[0, 1]
    return row

def extract_all(clean):
    """One row per component."""
    rows = [component_features(group) for _, group in clean.groupby("component_id")]
    return pd.DataFrame(rows)

if __name__ == "__main__":
    clean = pd.read_csv("data/clean_readings.csv")
    features = extract_all(clean)
    features.to_csv("data/features.csv", index=False)
 
    print("Table size:", features.shape)
    show = ["component_id", "temperature_slope", "temperature_noise"]
    print(features[show].head(3))
    print("Saved data/features.csv")