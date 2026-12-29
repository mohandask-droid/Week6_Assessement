import json, sqlite3
from app.config.settings import DB_PATH, ROOT

def query(sql, args=()):
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    with con:
        cur = con.execute(sql, args)
        rows, last, count = [dict(r) for r in cur.fetchall()], cur.lastrowid, cur.rowcount
    con.close()
    return rows, last, count

def init_db(reset=False):
    if reset and DB_PATH.exists():
        DB_PATH.unlink()
    con = sqlite3.connect(DB_PATH)
    con.executescript((ROOT / "sql" / "schema.sql").read_text())
    con.close()

def save_run(state):
    query("INSERT OR REPLACE INTO runs VALUES(?,?,?)",
          (state["run_id"], state["user_id"], json.dumps(state)))

def load_run(run_id):
    return json.loads(query("SELECT state FROM runs WHERE run_id=?", (run_id,))[0][0]["state"])
