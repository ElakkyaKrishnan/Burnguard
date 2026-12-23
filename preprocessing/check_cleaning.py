import pandas as pd
import matplotlib.pyplot as plt
 
raw = pd.read_csv("data/raw_readings.csv")
clean = pd.read_csv("data/clean_readings.csv")
labels = pd.read_csv("data/labels.csv")
true = pd.read_csv("data/glitch_log.csv")       # the real glitches (answer sheet)
found = pd.read_csv("data/glitches_found.csv")  # what our cleaner found
 
# --- 1. How good was the cleaner? ---
key = ["component_id", "minute", "signal"]
both = true.merge(found, on=key)                 # found AND real
print("Real glitches      :", len(true))
print("Found by cleaner   :", len(found))
print("Correctly found    :", len(both))
print("Recall (real ones found)  :", round(len(both) / len(true) * 100, 1), "%")
print("Precision (found were real):", round(len(both) / len(found) * 100, 1), "%")
 
# --- 2. Did we wrongly remove any real fault readings? ---
wrong = found.merge(true, on=key, how="left", indicator=True)
wrong = wrong[wrong["_merge"] == "left_only"]
print("Wrongly flagged readings:", len(wrong))
 
# --- 3. Picture: a spikes component, before and after ---
spikes_ids = labels[labels.fault_type == "spikes"].component_id
hit = true[(true.signal == "temperature") & (true.component_id.isin(spikes_ids))]
comp = hit.iloc[0].component_id
before = raw[raw.component_id == comp]
after = clean[clean.component_id == comp]
 
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4), sharey=False)
ax1.plot(before.minute, before.temperature)
ax1.set_title(f"{comp} before cleaning")
ax2.plot(after.minute, after.temperature)
ax2.set_title(f"{comp} after cleaning")
for ax in (ax1, ax2):
    ax.set_xlabel("minutes")
    ax.set_ylabel("temperature")
plt.tight_layout()
plt.show()