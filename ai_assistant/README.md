# 物业 AI 智能客服（无 RAG 版）

物业平台 AI 智能客服 Web 界面，支持智能问答与多轮对话，直接调用阿里云百炼 Qwen 大模型，不包含 RAG 检索。

## 功能

- 智能问答（物业费、停车、门禁、公告等）
- 多轮对话（轻量会话，内存存储）
- 经典聊天式 Web 界面

## 快速启动

1. 在 `~/.zshrc` 中配置 API Key：
   ```bash
   export DASHSCOPE_API_KEY=sk-xxx
   ```
   保存后执行 `source ~/.zshrc` 或重启终端。

2. 启动服务：
   ```bash
   cd ai_assistant
   pip install -r requirements.txt
   uvicorn backend.main:app --reload --port 8000
   ```

访问 http://localhost:8000 即可使用聊天界面。

## API

### POST /chat

请求：

```json
{
  "question": "物业费怎么交",
  "session_id": "可选，缺省时自动生成"
}
```

响应：

```json
{
  "answer": "物业费可以通过APP缴纳...",
  "session_id": "xxx"
}
```

## 项目结构

```
ai_assistant/
├── backend/           # FastAPI 后端
├── frontend/          # 静态前端
├── requirements.txt
├── .env.example
└── README.md
```
