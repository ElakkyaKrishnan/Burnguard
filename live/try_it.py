import sys 
 
import matplotlib.pyplot as plt 
 
from live.engine import run_test 
from live.profiles import MISSIONS, PARTS, build_profile 
 
HEADLINES = { 
    "pass": "PASS - no fault found", 
    "retest": "RETEST - not sure, test it again", 
    "reject": "REJECT - do not use this part", 
    "fix_setup": "STOP - fix the setup first", 
} 
 
 
def choose(question, options): 
    """Show a numbered list and return the key the user picked.""" 
    print(f"\n{question}") 
    keys = list(options) 
    for i, key in enumerate(keys, start=1): 
        print(f"  {i}. {options[key]}") 
    while True: 
        answer = input("Number: ").strip() 
        if answer.isdigit() and 1 <= int(answer) <= len(keys): 
            return keys[int(answer) - 1] 
        print(f"Please type a number from 1 to {len(keys)}") 
 
 
def ask_number(question, usual): 
    """Ask for a number. Pressing Enter keeps the usual one.""" 
    while True: 
        answer = input(f"{question} [{usual:g}]: ").strip() 
        if answer == "": 
            return usual 
        try: 
            return float(answer) 
        except ValueError: 
            print("Please type a number, or press Enter") 
 
 
def show_chart(result, name): 
    """Draw the three signals of the test.""" 
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.2)) 
    minutes = [r["minute"] for r in result["readings"]] 
    for ax, signal, color in zip(axes, ["temperature", "current", "voltage"], 
                                 ["#e53935", "#1e88e5", "#43a047"]): 
        ax.plot(minutes, [r[signal] for r in result["readings"]], color=color, lw=1) 
        ax.set_title(signal) 
        ax.set_xlabel("minutes") 
    fig.suptitle(f"{name}: {HEADLINES[result['verdict']]}") 
    fig.tight_layout() 
    plt.show() 
 
 
if __name__ == "__main__": 
    part = choose("Step 1. What are you testing?", 
                  {k: p["name"] for k, p in PARTS.items()}) 
    mission = choose("Step 2. Where will it be used?", 
                     {k: m["name"] for k, m in MISSIONS.items()}) 
 
    usual = PARTS[part] 
    print("\nStep 3. Your settings (press Enter to keep the usual number)") 
    settings = { 
        "voltage": ask_number("Test voltage (V)", usual["voltage"]), 
        "current": ask_number("Normal current (A)", usual["current"]), 
        "temperature": ask_number("Test temperature (C)", usual["temperature"]), 
        "max_voltage": ask_number("Voltage limit (V)", usual["max_voltage"]), 
        "max_temperature": ask_number("Temperature limit (C)", 
                                      usual["max_temperature"]), 
        "hours": ask_number("Test length (2 to 24 hours)", 6), 
    } 
    fault = choose("Which part goes in the test socket?", { 
        "surprise": "Surprise me", "none": "A healthy part", "drift": "Drift", 
        "thermal_runaway": "Thermal runaway", "spikes": "Spikes", 
        "intermittent": "Intermittent"}) 
 
    try: 
        profile = build_profile(part, mission, **settings) 
    except ValueError as error: 
        sys.exit(f"\nCannot run: {error}") 
    result = run_test(profile, fault) 
 
    print("\n=== " + HEADLINES[result["verdict"]] + " ===") 
    for line in result["problems"] + result["warnings"]: 
        print("-", line) 
    if result["verdict"] != "fix_setup": 
        print(f"Score     : {result['final_score']:.2f} (retest from " 
              f"{result['watch']}, reject from {result['cutoff']})") 
        print("Why       :", result["why"]) 
        print("Suggestion:", result["suggestion"]) 
        print(f"The truth : {result['true_fault']} (seed {result['seed']})") 
        show_chart(result, profile["name"])