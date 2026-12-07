from fastapi import APIRouter, Depends, HTTPException

from sql_agent.security.dependencies import get_current_user, require_role
from sql_agent.schemas.schemes import ChatRequest
from sql_agent.services.proto_agent import response   # ← adjust (your agent file)

router = APIRouter(prefix="/sql", tags=["SQL Agent"])


@router.post("/chat")
async def chat(request: ChatRequest, current_user: dict = Depends(require_role("employee", "manager"))):
    result = await response(request.prompt, current_user["user_id"], current_user["access_role"])

    if result.get("error"):
        raise HTTPException(status_code=500, detail=result["error"])

    return result