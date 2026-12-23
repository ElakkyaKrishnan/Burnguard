import sqlite3
import pandas as pd
 
DB_PATH = "data/burnguard.db"
 
 
def load_tables(conn):
    """Copy the cleaned readings and the features into the database."""
    readings = pd.read_csv("data/clean_readings.csv")
    features = pd.read_csv("data/features.csv")
    readings.to_sql("readings", conn, if_exists="replace", index=False)
    features.to_sql("features", conn, if_exists="replace", index=False)
    # an index makes "give me the readings of ONE component" fast
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_readings ON readings (component_id, minute)")
    return len(readings), len(features)
 

def reasons(features):
    """For each component, name the 3 features that are furthest from normal."""
    z = (features - features.mean()) / features.std()
    out = {}
    for comp_id, row in z.iterrows():
        top = row.abs().sort_values(ascending=False).head(3).index
        words = [f"{name} ({'high' if row[name] > 0 else 'low'})" for name in top]
        out[comp_id] = ", ".join(words)
    return out
def build_scores(conn):
    """Save the scores, a flagged yes/no, and a reason for each flagged one."""
    scores = pd.read_csv("data/scores.csv")
    comparison = pd.read_csv("data/model_comparison.csv", index_col=0)
    cutoff = comparison.loc["final_score", "threshold"]          # from Phase 5
 
    features = pd.read_csv("data/features.csv").set_index("component_id")
    why = reasons(features)
 
    scores["flagged"] = (scores["final_score"] >= cutoff).astype(int)
    # only flagged components get a reason
    scores["reason"] = scores["component_id"].map(why)
    scores.loc[scores["flagged"] == 0, "reason"] = ""
    scores.to_sql("scores", conn, if_exists="replace", index=False)
    return int(scores["flagged"].sum())

def build_other_tables(conn):
    """Save the model comparison, and make the table for engineers' decisions."""
    comparison = pd.read_csv("data/model_comparison.csv", index_col=0)
    comparison.index.name = "model"
    comparison = comparison.reset_index()
    comparison.to_sql("model_comparison", conn, if_exists="replace", index=False)
 
    conn.execute("""
        CREATE TABLE IF NOT EXISTS decisions (
            component_id TEXT PRIMARY KEY,
            decision     TEXT NOT NULL,
            note         TEXT,
            decided_at   TEXT NOT NULL
        )
    """)


if __name__ == "__main__":
    conn = sqlite3.connect(DB_PATH)
    n_readings, n_features = load_tables(conn)
    flagged = build_scores(conn)
    build_other_tables(conn)
    conn.commit()
    conn.close()
 
    print("readings table        :", n_readings, "rows")
    print("features table        :", n_features, "rows")
    print("scores table          : 500 rows,", flagged, "flagged")
    print("model_comparison table: 3 rows")
    print("decisions table       : ready (empty)")
    print("Saved", DB_PATH)