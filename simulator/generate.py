import numpy as np
import matplotlib.pyplot as plt
import pandas as pd

rng = np.random.default_rng(42)   # random number maker (42 = same result every run)


def make_healthy(n_steps=360):
    """Make the signals of ONE healthy component (360 readings = 6 hours)."""
    t = np.arange(n_steps)                      # 0, 1, 2, ... 359 (minutes)

    # Temperature: warms up from 25 to about 70, then stays steady
    target = 70 + rng.normal(0, 2)              # each part is slightly different
    ramp = 1 - np.exp(-t / 7)                   # smooth curve from 0 up to 1
    temperature = 25 + (target - 25) * ramp + rng.normal(0, 0.5, n_steps)

    # Voltage and current: steady, with tiny random wobble (noise)
    voltage = 5.0 + rng.normal(0, 0.01, n_steps)
    current = 1.0 + rng.normal(0, 0.01, n_steps)

    return voltage, current, temperature

#temperature and voltage drift function(drift)
def apply_drift(voltage, current, temperature, onset):
    """After minute 'onset', temperature creeps up and voltage droops."""
    steps = np.arange(len(temperature) - onset)   # 0, 1, 2... counting from the onset
    temperature[onset:] += steps * 0.08          # +0.08 degrees every minute
    voltage[onset:] -= steps * 0.0006             # -0.0006 volts every minute

def apply_thermal_runaway(voltage, current, temperature, onset):
    """After 'onset', temperature climbs faster and faster, and current follows."""
    steps = np.arange(len(temperature) - onset)
    rise = 3 * (np.exp(0.02 * steps) - 1)   # slow at first, then accelerates
    rise = np.minimum(rise, 45)             # cap it (a real part can't climb forever)
    temperature[onset:] += rise
    current[onset:] *= 1 + 0.004 * rise     # hotter part draws more current

def apply_spikes(voltage, current, temperature, onset):
    """After 'onset', a few short bursts: high current, voltage dip, extra heat."""
    n = len(temperature)
    for _ in range(5):                          # 5 bursts
        start = rng.integers(onset, n - 10)     # random start minute
        end = start + rng.integers(3, 9)        # each burst lasts 3-8 minutes
        current[start:end] *= 1.4
        voltage[start:end] -= 0.25
        temperature[start:end] += 5

def apply_intermittent(voltage, current, temperature, onset):
    """After 'onset', all signals get much noisier."""
    m = len(temperature) - onset
    temperature[onset:] += rng.normal(0, 3, m)
    voltage[onset:] += rng.normal(0, 0.07, m)
    current[onset:] += rng.normal(0, 0.07, m)


def add_glitches(voltage, current, temperature, prob=0.002):
    """Replace a few single readings with nonsense values (sensor glitches).
    Returns a list of (minute, signal name) so we remember where they are."""
    log = []
    signals = {
        "voltage": (voltage, [0.0, 9.0]),
        "current": (current, [0.0, 3.0]),
        "temperature": (temperature, [20.0, 150.0]),
    }
    for name, (values, bad_values) in signals.items():
        hits = np.where(rng.random(len(values)) < prob)[0]   # glitch minutes
        for k in hits:
            values[k] = rng.choice(bad_values)
            log.append((int(k), name))
    return log

def build_all(n_components=500, fault_fraction=0.12, n_steps=360):
    """Build every component. Returns three tables: readings, labels, glitch log."""
    faults = {
        "drift": apply_drift,
        "thermal_runaway": apply_thermal_runaway,
        "spikes": apply_spikes,
        "intermittent": apply_intermittent,
    }
    fault_names = list(faults)
 
    n_faulty = int(n_components * fault_fraction)
    faulty_ids = set(rng.choice(n_components, size=n_faulty, replace=False).tolist())
 
    readings, labels, glitch_rows = [], [], []
 
    for i in range(n_components):
        comp_id = f"C{i + 1:04d}"      # C0001, C0002, ...
        v, c, temp = make_healthy(n_steps)
 
        if i in faulty_ids:
            # random fault type and random start minute
            fault = fault_names[rng.integers(len(fault_names))]
            onset = int(rng.integers(72, 216))
            faults[fault](v, c, temp, onset)
            labels.append((comp_id, 1, fault, onset))
        else:
            labels.append((comp_id, 0, "none", -1))
 
        for minute, signal in add_glitches(v, c, temp):
            glitch_rows.append((comp_id, minute, signal))
 
        readings.append(pd.DataFrame({
            "component_id": comp_id,
            "minute": np.arange(n_steps),
            "voltage": v.round(4),
            "current": c.round(4),
            "temperature": temp.round(3),
        }))
 
    raw = pd.concat(readings, ignore_index=True)
    labels = pd.DataFrame(
        labels, columns=["component_id", "is_faulty", "fault_type", "onset_minute"])
    glitches = pd.DataFrame(glitch_rows, columns=["component_id", "minute", "signal"])
    return raw, labels, glitches

if __name__ == "__main__":
    raw, labels, glitches = build_all()
 
    raw.to_csv("data/raw_readings.csv", index=False)
    labels.to_csv("data/labels.csv", index=False)
    glitches.to_csv("data/glitch_log.csv", index=False)
 
    print("Components :", len(labels))
    print("Readings   :", len(raw))
    print("Faulty     :", labels["is_faulty"].sum())
    print(labels[labels.is_faulty == 1]["fault_type"].value_counts().to_string())
    print("Glitches   :", len(glitches))
    print("Saved 3 files in the data folder")