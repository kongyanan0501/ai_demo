"""后端配置"""
import os

# 仅从进程环境变量读取（如 ~/.zshrc 中的 export），不读取 .env
DASHSCOPE_API_KEY = (os.getenv("DASHSCOPE_API_KEY") or "").strip()
QWEN_BASE_URL = "https://dashscope.aliyuncs.com/compatible-mode/v1"
QWEN_MODEL = "qwen-plus"

SYSTEM_PROMPT = """你是一个专业物业客服，请回答物业相关问题（物业费、停车、门禁、公告等）。

要求：
1. 仅基于已知信息回答
2. 不得编造
3. 简洁清晰"""

MAX_HISTORY_ROUNDS = 5
