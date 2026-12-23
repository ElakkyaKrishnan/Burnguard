import numpy as np 
import pandas as pd 
 
from simulator import generate 
 
ROOM = 25                                     # room temperature at the start 
FAULTS = { 
    "drift": generate.apply_drift, 
    "thermal_runaway": generate.apply_thermal_runaway, 
    "spikes": generate.apply_spikes, 
    "intermittent": generate.apply_intermittent, 
} 
STRENGTH = {"mild": 0.4, "medium": 0.7, "strong": 1.0} 
 
 
def fault_strength(fault, severity, hours): 
    """How big the fault gets. Slow faults grow more when the test runs longer.""" 
    strength = STRENGTH[severity] 
    if fault in ("drift", "thermal_runaway"): 
        strength *= hours / 6                 # Phase 1 used 6-hour tests 
    return min(strength, 2.0) 
 
 
def to_real_units(v, c, t, profile): 
    """Phase 1 always makes a 5 V, 1 A, 70 C part. Stretch it to the user's part.""" 
    stretch = (profile["temperature"] - ROOM) / (70 - ROOM) 
    return (v / 5.0 * profile["voltage"], 
            c * profile["current"], 
            ROOM + (t - ROOM) * stretch) 
 
 
def simulate_test(profile, fault="none", severity="medium", seed=None): 
    """Make the readings of one part with the user's settings (360 readings).""" 
    if fault != "none" and fault not in FAULTS: 
        raise ValueError(f"fault must be none or one of {list(FAULTS)}") 
    if severity not in STRENGTH: 
        raise ValueError(f"severity must be one of {list(STRENGTH)}") 
 
    generate.rng = np.random.default_rng(seed)      # same seed = same test again 
    signals = generate.make_healthy() 
    if fault != "none": 
        changed = [s.copy() for s in signals] 
        onset = int(generate.rng.integers(72, 216)) 
        FAULTS[fault](*changed, onset) 
        k = fault_strength(fault, severity, profile["hours"]) 
        signals = [s + (f - s) * k for s, f in zip(signals, changed)] 
    generate.add_glitches(*signals) 
 
    v, c, t = to_real_units(*signals, profile) 
    step = profile["hours"] * 60 / len(v)           # minutes between two readings 
    return pd.DataFrame({"minute": (np.arange(len(v)) * step).round(2), 
                         "voltage": v, "current": c, "temperature": t}) 
  
if __name__ == "__main__": 
    from live.profiles import build_profile 
 
    profile = build_profile("mosfet", "car", hours=12) 
    df = simulate_test(profile, "drift", "strong", seed=1) 
    print(df.iloc[[0, 60, 359]].round(2).to_string(index=False))