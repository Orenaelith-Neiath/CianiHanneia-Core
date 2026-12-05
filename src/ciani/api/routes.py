from typing import Annotated

from fastapi import APIRouter, Depends, Request

from ciani.api.schemas import ChatRequest, ChatResponse
from ciani.conversation import ConversationService

router = APIRouter()


def get_conversation_service(request: Request) -> ConversationService:
    return request.app.state.conversation_service


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
async def chat(
    body: ChatRequest,
    service: Annotated[ConversationService, Depends(get_conversation_service)],
) -> ChatResponse:
    return ChatResponse(reply=await service.reply(body.text))
