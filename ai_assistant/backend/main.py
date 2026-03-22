"""FastAPI 入口"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from backend.api.chat import router as chat_router
from backend.config import DASHSCOPE_API_KEY

app = FastAPI(title="物业 AI 智能客服")


@app.on_event("startup")
def _log_config():
    status = "已配置" if DASHSCOPE_API_KEY else "未配置"
    print(f"[物业 AI 客服] DASHSCOPE_API_KEY: {status}")

app.include_router(chat_router, prefix="/chat", tags=["chat"])

# 挂载前端静态目录
frontend_path = Path(__file__).resolve().parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/", StaticFiles(directory=str(frontend_path), html=True), name="frontend")
