from fastapi import FastAPI
from app.models.db import init_db
from app.routes.agent_routes import router

init_db()
app = FastAPI(title="Customer Refund Agent")
app.include_router(router)
