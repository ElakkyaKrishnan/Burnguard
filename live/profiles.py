import math 
 
# Step 1 of the wizard: what are you testing? 
# Typical round numbers to start from. Check your part's datasheet for real limits. 
PARTS = { 
    "regulator": {"name": "Voltage regulator", "voltage": 5.0, "current": 1.0, 
                  "temperature": 70, "max_voltage": 6.0, "max_temperature": 125}, 
    "microcontroller": {"name": "Microcontroller", "voltage": 3.3, "current": 0.05, 
                        "temperature": 60, "max_voltage": 3.6, "max_temperature": 85}, 
    "mosfet": {"name": "Power MOSFET", "voltage": 12.0, "current": 3.0, 
               "temperature": 95, "max_voltage": 30.0, "max_temperature": 150}, 
    "opamp": {"name": "Op-amp", "voltage": 15.0, "current": 0.01, 
              "temperature": 55, "max_voltage": 18.0, "max_temperature": 85}, 
    "converter": {"name": "DC-DC converter", "voltage": 12.0, "current": 2.0, 
                  "temperature": 80, "max_voltage": 14.0, "max_temperature": 125}, 
    "sensor": {"name": "Sensor module", "voltage": 5.0, "current": 0.02, 
               "temperature": 45, "max_voltage": 5.5, "max_temperature": 70}, 
} 
 
# Step 2: where will the part be used? 
# needs_temperature: the heat the part must survive there 
# watch: a score from here up to the cut-off means "test it again" 
MISSIONS = { 
    "satellite": {"name": "Satellite", "needs_temperature": 125, "watch": 0.15}, 
    "aircraft": {"name": "Aircraft", "needs_temperature": 125, "watch": 0.18}, 
    "car": {"name": "Car", "needs_temperature": 125, "watch": 0.22}, 
    "factory": {"name": "Factory machine", "needs_temperature": 85, "watch": 0.26}, 
    "home": {"name": "Home gadget", "needs_temperature": 70, "watch": 0.30}, 
} 
 
NUMBERS = ["voltage", "current", "temperature", "max_voltage", "max_temperature"] 
 
 
def build_profile(part, mission, hours=6, **changes): 
    """Join the three wizard steps into one profile. Bad input raises ValueError.""" 
    if part not in PARTS: 
        raise ValueError(f"part must be one of {list(PARTS)}") 
    if mission not in MISSIONS: 
        raise ValueError(f"mission must be one of {list(MISSIONS)}") 
 
    profile = {"part": part, "mission": mission, "hours": float(hours), 
               **PARTS[part]} 
    for key, value in changes.items(): 
        if key not in NUMBERS:  
            raise ValueError(f"unknown setting: {key}") 
        if value is not None:                    # None = keep the typical number 
            profile[key] = float(value) 
 
    if not all(math.isfinite(profile[key]) for key in NUMBERS): 
        raise ValueError("every setting must be a real number") 
    if not 2 <= profile["hours"] <= 24: 
        raise ValueError("hours must be from 2 to 24") 
    if profile["voltage"] <= 0 or profile["current"] <= 0: 
        raise ValueError("voltage and current must be above 0") 
    if profile["temperature"] < 35: 
        raise ValueError("temperature must be 35 or more (the room is at 25)") 
    return profile 
 
 
def check_setup(profile): 
    """Compare the settings with the limits, BEFORE any test runs. 
    Returns (problems, warnings). A problem means: do not start this test.""" 
    mission = MISSIONS[profile["mission"]] 
    problems, warnings = [], [] 
 
    if profile["voltage"] > profile["max_voltage"]: 
        problems.append(f"{profile['voltage']:g} V is above this part's limit of " 
                        f"{profile['max_voltage']:g} V. Lower the voltage.") 
    if profile["temperature"] > profile["max_temperature"]: 
        problems.append(f"{profile['temperature']:g} C is above this part's limit of " 
                        f"{profile['max_temperature']:g} C. Lower the temperature.") 
    if profile["max_temperature"] < mission["needs_temperature"]: 
        problems.append(f"{mission['name']} use needs a part rated for " 
                        f"{mission['needs_temperature']} C. This one stops at " 
                        f"{profile['max_temperature']:g} C. Pick a higher grade.") 
 
    room = profile["max_temperature"] - profile["temperature"] 
    if 0 <= room < 10: 
        warnings.append(f"Only {room:g} C of room below the temperature limit.") 
    return problems, warnings 
 
 
if __name__ == "__main__": 
    good = build_profile("regulator", "satellite") 
    print(good["name"], good["voltage"], "V ->", check_setup(good)) 
    hot = build_profile("regulator", "car", temperature=140) 
    print(check_setup(hot)[0][0]) 
    weak = build_profile("sensor", "satellite") 
    print(check_setup(weak)[0][0])