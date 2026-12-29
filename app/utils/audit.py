import json, re
from datetime import datetime, timezone
from app.config.settings import AUDIT_PATH

EMAIL = re.compile(r"([\w.+-])[\w.+-]*@([\w-]+\.[\w.-]+)")

def mask(value):
    return EMAIL.sub(r"\1***@\2", json.dumps(value))

def log(run_id, step, thought, action, action_input, observation):
    row = dict(run_id=run_id, timestamp=datetime.now(timezone.utc).isoformat(),
               step=step, thought=thought, action=action,
               action_input=action_input, observation=observation)
    row["tokens"] = len(json.dumps(row)) // 4   # estimate: about 4 characters per token
    with open(AUDIT_PATH, "a") as f:
        f.write(mask(row) + "\n")

def trail(run_id):
    rows = [json.loads(l) for l in open(AUDIT_PATH)]
    return [r for r in rows if r["run_id"] == run_id]
