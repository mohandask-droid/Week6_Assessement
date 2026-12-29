from fastapi import APIRouter, Depends
from pydantic import BaseModel
from app.controllers import agent_controller as ctl
from app.middelware.rate_limit import rate_limit

router = APIRouter()

class RunRequest(BaseModel):
    message: str

@router.post("/agent/run")
async def run(body: RunRequest, user_id: str = Depends(rate_limit)):
    return await ctl.start_run(body.message, user_id)

@router.get("/pending-actions")
def pending():
    return ctl.list_pending()

@router.post("/pending-actions/{action_id}/approve")
async def approve(action_id: int):
    return await ctl.decide_action(action_id, True)

@router.post("/pending-actions/{action_id}/reject")
async def reject(action_id: int):
    return await ctl.decide_action(action_id, False)
