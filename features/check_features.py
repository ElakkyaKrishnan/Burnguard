import pandas as pd
import matplotlib.pyplot as plt
 
features = pd.read_csv("data/features.csv")
labels = pd.read_csv("data/labels.csv")
df = features.merge(labels, on="component_id")
 
# --- 1. Average of key features for each type of component ---
order = ["none", "drift", "thermal_runaway", "spikes", "intermittent"]
cols = ["temperature_slope", "temperature_noise", "temperature_max",
        "current_outliers", "voltage_noise", "corr_current_temp"]
table = df.groupby("fault_type")[cols].mean().loc[order]
print(table.round(3).T.to_string())
 
# --- 2. Picture: does each fault sit in its own area? ---
colors = {"none": "lightgray", "drift": "tab:blue", "thermal_runaway": "tab:red",
          "spikes": "tab:green", "intermittent": "tab:orange"}
 
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
for kind in order:
    part = df[df.fault_type == kind]
    c = colors[kind]
    ax1.scatter(part.temperature_slope, part.temperature_noise, label=kind, color=c)
    ax2.scatter(part.corr_current_temp, part.temperature_max, color=c)
 
ax1.set_xlabel("temperature_slope (climbing?)")
ax1.set_ylabel("temperature_noise (wobbly?)")
ax2.set_xlabel("corr_current_temp (do current and temperature move together?)")
ax2.set_ylabel("temperature_max (how hot?)")
ax1.legend()
plt.tight_layout()
plt.show()