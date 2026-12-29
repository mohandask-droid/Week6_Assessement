import time
from fastapi import Header, HTTPException
from app.config.settings import RATE_LIMIT, RATE_WINDOW
from app.models.db import query

def rate_limit(x_user_id: str = Header(...)):
    now = time.time()
    used = query("SELECT COUNT(*) n FROM rate_log WHERE user_id=? AND ts>?",
                 (x_user_id, now - RATE_WINDOW))[0][0]["n"]
    if used >= RATE_LIMIT:
        raise HTTPException(429, "Maximum 5 agent runs per hour")
    query("INSERT INTO rate_log VALUES(?,?)", (x_user_id, now))
    return x_user_id
