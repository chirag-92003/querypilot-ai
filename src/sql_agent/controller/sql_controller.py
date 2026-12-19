from fastapi import APIRouter, Depends, HTTPException

from sql_agent.services.proto_agent import (
    response,
    resume_response,
)

from sql_agent.schemas.schemes import (
    ChatRequest,
    ApprovalRequest,
)

from sql_agent.security.dependencies import get_current_user

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/message")
async def chat(
    request: ChatRequest,
    current_user=Depends(get_current_user),
):
    prompt = request.prompt.strip()

    if not prompt:
        raise HTTPException(status_code=400, detail="Prompt cannot be empty.")

    print("current_user:" + str(current_user))

    result = await response(
        prompt=prompt,
        user_id=current_user["user_id"],
        access_role=current_user["access_role"],
    )

    return result


@router.post("/approval")
async def handle_approval(
    request: ApprovalRequest,
    current_user=Depends(get_current_user),
):
    result = await resume_response(
        user_id=current_user["user_id"],
        access_role=current_user["access_role"],
        interrupt_id=request.interrupt_id,
        decision=request.decision,
    )

    return result
