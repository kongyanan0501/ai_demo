"""Chat API 路由"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from openai import AuthenticationError

from backend.services.llm import chat as llm_chat
from backend.services.session import (
    append_message,
    create_session_id,
    get_history,
)

router = APIRouter()


class ChatRequest(BaseModel):
    question: str
    session_id: str | None = None


class ChatResponse(BaseModel):
    answer: str
    session_id: str


@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    """处理用户问题，返回 AI 回答"""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="问题不能为空")

    session_id = request.session_id or create_session_id()
    history = get_history(session_id)

    # 构建消息列表：历史 + 当前问题
    messages = history + [{"role": "user", "content": request.question.strip()}]

    try:
        answer = llm_chat(messages)
    except AuthenticationError:
        raise HTTPException(
            status_code=502,
            detail="API Key 认证失败，请检查 DASHSCOPE_API_KEY 是否正确配置。请在 ~/.zshrc 中添加 export DASHSCOPE_API_KEY=sk-xxx 并重启终端。",
        )
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))

    # 保存到会话历史
    append_message(session_id, "user", request.question.strip())
    append_message(session_id, "assistant", answer)

    return ChatResponse(answer=answer, session_id=session_id)
