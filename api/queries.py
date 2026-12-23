import sqlite3
from datetime import datetime
 
DB_PATH = "data/burnguard.db"
DECISIONS = ["accept", "retest", "scrap"]
 
 
def query(sql, params=()):
    """Run a SELECT and return the rows as a list of dictionaries."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row            # rows can be read by column name
    try:
        return [dict(row) for row in conn.execute(sql, params).fetchall()]
    finally:
        conn.close()
 
 
def summary():
    """The numbers for the top of the dashboard."""
    total = query("SELECT COUNT(*) AS n FROM scores")[0]["n"]
    flagged = query("SELECT COUNT(*) AS n FROM scores WHERE flagged = 1")[0]["n"]
    reviewed = query("SELECT COUNT(*) AS n FROM decisions")[0]["n"]
    return {"total": total, "flagged": flagged, "passed": total - flagged,
            "reviewed": reviewed}
 
 
def list_components(flagged_only=False, limit=50, offset=0):
    """Components from most to least suspicious, with any engineer decision."""
    where = "WHERE s.flagged = 1" if flagged_only else ""
    sql = f"""
        SELECT s.component_id, s.final_score, s.isolation_forest, s.autoencoder,
               s.rank, s.flagged, s.reason, d.decision
        FROM scores s LEFT JOIN decisions d ON d.component_id = s.component_id
        {where}
        ORDER BY s.rank
        LIMIT ? OFFSET ?
    """
    return query(sql, (limit, offset))
 
 
def get_component(component_id):
    """Everything about ONE component. Returns None if it does not exist."""
    rows = query(
        """SELECT s.*, d.decision, d.note, d.decided_at
           FROM scores s LEFT JOIN decisions d ON d.component_id = s.component_id
           WHERE s.component_id = ?""", (component_id,))
    if not rows:
        return None
    component = rows[0]
    component["features"] = query(
        "SELECT * FROM features WHERE component_id = ?", (component_id,))[0]
    return component
 
 
def get_readings(component_id):
    """The voltage, current and temperature of one component over time."""
    return query(
        """SELECT minute, voltage, current, temperature FROM readings
           WHERE component_id = ? ORDER BY minute""", (component_id,))
 
 
def get_models():
    """The model comparison table from Phase 5."""
    return query("SELECT * FROM model_comparison")
 
def report_rows():
    """Every flagged component, most suspicious first, with any engineer decision."""
    return query(
        """SELECT s.rank, s.component_id, s.final_score, s.isolation_forest,
                  s.autoencoder, s.reason, d.decision, d.note, d.decided_at
           FROM scores s LEFT JOIN decisions d ON d.component_id = s.component_id
           WHERE s.flagged = 1
           ORDER BY s.rank""")
 
def save_decision(component_id, decision, note=""):
    """Save the engineer's decision (accept, retest or scrap) for a component."""
    if decision not in DECISIONS:
        raise ValueError(f"decision must be one of {DECISIONS}")
    if not query("SELECT 1 FROM scores WHERE component_id = ?", (component_id,)):
        raise ValueError("unknown component")
 
    when = datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT OR REPLACE INTO decisions VALUES (?, ?, ?, ?)",
        (component_id, decision, note, when))
    conn.commit()
    conn.close()
    return {"component_id": component_id, "decision": decision, "note": note,
            "decided_at": when}
 
 
if __name__ == "__main__":
    print(summary())
    for row in list_components(flagged_only=True, limit=3):
        print(row["rank"], row["component_id"], row["final_score"])
    one = get_component("C0313")
    hottest = round(one["features"]["temperature_max"], 1)
    print(one["component_id"], "temperature_max:", hottest)
    print("C0313 readings:", len(get_readings("C0313")))
    print("models:", [m["model"] for m in get_models()])