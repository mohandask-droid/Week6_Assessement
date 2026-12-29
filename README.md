# Week 6 - Customer Refund Agent

## Run
    python -m venv venv
    venv\Scripts\activate          (Linux/Mac: source venv/bin/activate)
    pip install -r requirements.txt
    python run_task1.py            (then run_task2.py, run_task3.py, run_task4.py)
    uvicorn app.main:app --reload  (API docs: http://127.0.0.1:8000/docs)

POST /agent/run needs the header X-User-Id.

## Decisions
- The model is rule-based (app/services/model.py), not a real LLM, so no API key is needed.
- One function, tools.execute, runs all tools, so approval and argument checks cannot be skipped.
- Errors are returned as observations; timeouts get at most 2 retries.
- Refund amount is checked in code against the order, so note text cannot change it.
- Audit log: outputs/audit.jsonl with emails masked; token counts are estimates.

## Limits
- Approval endpoints have no login, and X-User-Id is trusted. Add authentication for real use.
- Guards and router use simple patterns. 9/9 is on these nine sample requests only.
