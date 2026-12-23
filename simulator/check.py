import pandas as pd
import matplotlib.pyplot as plt
 
raw = pd.read_csv("data/raw_readings.csv")
labels = pd.read_csv("data/labels.csv")
 
# pick one healthy component and one example of each fault type
picks = [("healthy", labels[labels.is_faulty == 0].iloc[0].component_id)]
for fault in ["drift", "thermal_runaway", "spikes", "intermittent"]:
    picks.append((fault, labels[labels.fault_type == fault].iloc[0].component_id))
 
signals = ["temperature", "current", "voltage"]
fig, axes = plt.subplots(3, 5, figsize=(18, 8), sharex=True)
 
for col, (title, comp) in enumerate(picks):
    d = raw[raw.component_id == comp]
    for row, signal in enumerate(signals):
        axes[row][col].plot(d.minute, d[signal])
        if row == 0:
            axes[row][col].set_title(f"{title} ({comp})")
        if col == 0:
            axes[row][col].set_ylabel(signal)
 
plt.tight_layout()
plt.show()