import json
import sqlite3
from contextlib import closing
DB_PATH = "data/burnguard.db"
def connect():
    """Open the database. The table is made the first time it is needed."""
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS live_tests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT DEFAULT (datetime('now', 'localtime')),
        source TEXT, part TEXT, mission TEXT, hours REAL,
        verdict TEXT, score REAL, pattern TEXT, details TEXT)""")
    return con
def save(source, profile, result):
    """Keep one finished test and return its id."""
    details = json.dumps({**result, "profile": profile})
    with closing(connect()) as con, con:
        cur = con.execute(
            "INSERT INTO live_tests (source, part, mission, hours, verdict,"
            " score, pattern, details) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (source, profile["part"], profile["mission"], profile["hours"],
             result["verdict"], result["final_score"], result["pattern"], details))
        return cur.lastrowid
def latest(limit=20):
    with closing(connect()) as con:
        rows = con.execute(
            "SELECT id, created_at, source, part, mission, hours, verdict, score,"
            " pattern FROM live_tests ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(r) for r in rows]
def one(test_id):
    with closing(connect()) as con:
        row = con.execute("SELECT * FROM live_tests WHERE id = ?",
                          (test_id,)).fetchone()
    if row is None:
        return None
    item = dict(row)
    return {**item, **json.loads(item.pop("details"))}