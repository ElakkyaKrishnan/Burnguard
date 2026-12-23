import joblib 
import numpy as np 
import pandas as pd 
 
from features.extract import component_features 
from live.profiles import MISSIONS, build_profile, check_setup 
from live.simulate import FAULTS, ROOM, STRENGTH, simulate_test 
from preprocessing.clean import THRESHOLDS, clean_component 
 
MODEL_PATH = "models/saved/live_models.joblib" 
_pack = None 
 
 
def load_models(): 
    """Read the saved models once, then keep them in memory.""" 
    global _pack 
    if _pack is None: 
        _pack = joblib.load(MODEL_PATH) 
    return _pack 
 
 
def to_model_units(df, profile): 
    """Shrink or stretch the user's part back to the 5 V, 1 A, 70 C the models know.""" 
    stretch = (70 - ROOM) / (profile["temperature"] - ROOM) 
    return pd.DataFrame({ 
        "component_id": "LIVE",
        "minute": np.arange(len(df)), 
        "voltage": df["voltage"].values / profile["voltage"] * 5.0, 
        "current": df["current"].values / profile["current"], 
        "temperature": ROOM + (df["temperature"].values - ROOM) * stretch, 
    })
 
def fix_last_reading(df): 
    """Phase 2 cannot test the last reading. Here we compare it with the two before.""" 
    df = df.copy() 
    for signal, threshold in THRESHOLDS.items(): 
        v = df[signal].values.copy() 
        if abs(v[-1] - v[-2]) > threshold and abs(v[-2] - v[-3]) < threshold: 
            v[-1] = v[-2] 
            df[signal] = v 
    return df
def squeeze(value, limits): 
    """Put a raw score on the same 0 to 1 scale as Phase 4.""" 
    low, top = limits 
    return float(np.clip((value - low) / (top - low), 0, 1)) 
 
 
def score(features): 
    """Ask both models about one row of 19 numbers.""" 
    pack = load_models() 
    X = pd.DataFrame([features])[pack["columns"]] 
 
    forest = squeeze(-pack["forest"].score_samples(X)[0], pack["forest_limits"]) 
    Xs = pack["scaler"].transform(X) 
    error = ((Xs - pack["autoencoder"].predict(Xs)) ** 2).mean() 
    auto = squeeze(error, pack["auto_limits"]) 
    return {"isolation_forest": round(forest, 4), "autoencoder": round(auto, 4), 
            "final_score": round((forest + auto) / 2, 4)}
PATTERNS = { 
    "none": ("No known fault pattern.", 
             "Look at the charts, then test the part again."), 
    "drift": ("Temperature creeps up while voltage droops (drift).", 
              "Run a longer test. If the slope is still there, do not use the part."), 
    "thermal_runaway": ("Heat and current push each other up (thermal runaway).", 
                        "Stop the test. Check the heat sink, then replace the part."), 
    "spikes": ("Short bursts of high current (spikes).", 
               "Check the power supply and connectors, then test again."), 
    "intermittent": ("The signals turned noisy part-way (intermittent).", 
                     "Look for a loose contact or cracked solder joint, then retest."), 
} 
 
 
def find_pattern(features): 
    """Name the fault that the numbers look like. z = steps away from normal.""" 
    pack = load_models() 
    row = pd.Series(features)[pack["columns"]].astype(float) 
    z = (row - pack["normal_mean"]) / pack["normal_std"] 
 
    if z["voltage_noise"] > 4 and features["corr_current_temp"] > 0.5: 
        return "spikes" 
    if z["voltage_noise"] > 4 and z["current_noise"] > 4: 
        return "intermittent" 
    if z["temperature_slope"] > 4 and z["current_slope"] > 4: 
        return "thermal_runaway" 
    if z["temperature_slope"] > 4 or z["voltage_slope"] < -4: 
        return "drift" 
    return "none"
def analyse(df, profile): 
    """Readings in, answer out. Uses the same cleaning and features as Phases 2-3.""" 
    cleaned, glitches = clean_component(to_model_units(df, profile)) 
    features = component_features(fix_last_reading(cleaned)) 
    scores = score(features) 
    pattern = find_pattern(features) 
 
    cutoff = load_models()["cutoff"] 
    watch = MISSIONS[profile["mission"]]["watch"] 
    if scores["final_score"] >= cutoff: 
        verdict = "reject" 
    elif scores["final_score"] >= watch: 
        verdict = "retest" 
    else: 
        verdict = "pass" 
 
    why, suggestion = PATTERNS[pattern] 
    if verdict == "pass" and pattern == "none": 
        why, suggestion = "All signals look normal.", "No action needed. Keep the test record." 
    elif verdict == "pass": 
        why = "Passed, but with a small sign: " + why 
 
    return {"verdict": verdict, **scores, "cutoff": cutoff, "watch": watch, 
            "pattern": pattern, "why": why, "suggestion": suggestion, 
            "glitches_removed": len(glitches)} 
def run_test(profile, fault="surprise", severity="medium", seed=None): 
    """The whole live test: check the setup, make the readings, ask the models.""" 
    problems, warnings = check_setup(profile) 
    if problems: 
        return {"verdict": "fix_setup", "problems": problems, "warnings": warnings} 
 
    if seed is None: 
        seed = int(np.random.default_rng().integers(1_000_000)) 
    if fault == "surprise":                        # half healthy, half faulty 
        dice = np.random.default_rng(seed) 
        fault = str(dice.choice(["none"] * 4 + list(FAULTS))) 
        severity = str(dice.choice(list(STRENGTH))) 
 
    df = simulate_test(profile, fault, severity, seed) 
    return {**analyse(df, profile), "problems": [], "warnings": warnings, 
            "seed": seed, "true_fault": fault, "true_severity": severity, 
            "readings": df.round(6).to_dict("records")} 
 
 
if __name__ == "__main__": 
    regulator = build_profile("regulator", "satellite") 
    for fault in ["none", *FAULTS]: 
        r = run_test(regulator, fault, "medium", seed=7) 
        print(f"{fault:16s} {r['final_score']:.2f}  {r['verdict']:7s} {r['pattern']}") 