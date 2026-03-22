"""百炼 Qwen LLM 调用服务"""
from openai import OpenAI

from backend.config import (
    DASHSCOPE_API_KEY,
    QWEN_BASE_URL,
    QWEN_MODEL,
    SYSTEM_PROMPT,
)


def get_client() -> OpenAI:
    """获取百炼 API 客户端"""
    if not DASHSCOPE_API_KEY:
        raise ValueError("请设置环境变量 DASHSCOPE_API_KEY")
    return OpenAI(
        api_key=DASHSCOPE_API_KEY,
        base_url=QWEN_BASE_URL,
    )


def chat(messages: list[dict], system_content: str | None = None) -> str:
    """
    调用百炼 Qwen 对话 API

    :param messages: [{"role": "user"/"assistant", "content": "..."}, ...]
    :param system_content: 系统提示词，缺省使用配置中的物业客服 prompt
    :return: AI 回复内容
    """
    client = get_client()
    api_messages = []
    sys_content = system_content or SYSTEM_PROMPT
    api_messages.append({"role": "system", "content": sys_content})
    for m in messages:
        api_messages.append({"role": m["role"], "content": m["content"]})

    response = client.chat.completions.create(
        model=QWEN_MODEL,
        messages=api_messages,
        stream=False,
    )
    content = response.choices[0].message.content if response.choices else ""
    return content or "(无回复内容)"
