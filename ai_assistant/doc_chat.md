# 物业平台 AI 智能客服系统技术架构文档（仅智能问答版）

---

## 一、项目概述

### 1.1 项目目标

构建一个仅支持**物业知识问答**的 AI 智能客服系统，实现：

* 自动回答物业相关问题（物业费、停车、门禁、公告等）
* 基于知识库的精准回答（RAG架构）
* 支持多轮对话（轻量上下文）
* 可快速上线的 MVP 系统

---

### 1.2 系统边界

| 功能    | 是否支持 |
| ----- | ---- |
| 智能问答  | ✅    |
| 知识库检索 | ✅    |
| 多轮对话  | ✅    |
| 工单系统  | ❌    |
| 表单提交  | ❌    |
| 文件上传  | ❌    |

---

## 二、总体技术架构

### 2.1 架构图

```id="arch1"
[客户端]
 Web 
        ↓
[Nginx / API Gateway]
        ↓
[FastAPI服务]
        ↓
[RAG问答引擎]
   ↓            ↓
[向量检索]   [Prompt构建]
   ↓            ↓
[向量数据库]   ↓
        ↓
[阿里云百炼大模型]
        ↓
     返回结果
```

---

### 2.2 技术分层

| 层级  | 组件                     | 说明        |
| --- | ---------------------- | --------- |
| 接入层 | Nginx                  | 反向代理 / 限流 |
| 应用层 | FastAPI                | 核心服务      |
| 核心层 | RAG引擎                  | 问答逻辑      |
| 模型层 | 百炼Qwen                 | 文本生成      |
| 数据层 | MySQL / Milvus / Redis | 存储        |

---

## 三、核心技术架构（RAG）

### 3.1 RAG流程

```id="rag_flow"
用户问题
   ↓
Embedding向量化
   ↓
向量检索（TopK）
   ↓
拼接上下文
   ↓
构造Prompt
   ↓
调用百炼大模型
   ↓
生成回答
```

---

### 3.2 为什么必须使用RAG

* 避免大模型“幻觉”
* 提高答案准确率
* 支持企业私有知识

---

## 四、核心模块设计

---

### 4.1 API服务层（FastAPI）

#### 功能：

* 接收用户问题
* 调用RAG服务
* 返回结果

#### 接口定义：

```http
POST /chat
```

请求：

```json
{
  "question": "物业费怎么交",
  "session_id": "123"
}
```

响应：

```json
{
  "answer": "物业费可以通过APP缴纳"
}
```

---

### 4.2 RAG服务模块

#### 核心职责：

* 向量检索
* Prompt构建
* 调用LLM

#### 核心函数：

```python
answer(question, session_id)
```

---

### 4.3 Embedding模块

#### 使用模型：

* text-embedding-v1（百炼）

#### 输入输出：

| 输入 | 输出              |
| -- | --------------- |
| 文本 | 向量（list<float>） |

---

### 4.4 向量检索模块

#### 技术选型：

* Milvus（推荐）
* Elasticsearch（可选）

#### 检索策略：

| 参数    | 值   |
| ----- | --- |
| TopK  | 3~5 |
| 相似度阈值 | 0.7 |

---

### 4.5 Prompt工程模块

#### Prompt模板：

```text
你是一个专业物业客服，请基于以下内容回答：

{context}

用户问题：
{question}

要求：
1. 仅基于已知信息回答
2. 不得编造
3. 简洁清晰
```

---

### 4.6 多轮对话模块（轻量）

#### 实现方式：

* 使用 Redis 存储上下文
* 保留最近 3~5 轮对话

#### 数据结构：

```json
{
  "session_id": "xxx",
  "history": [
    {"q": "...", "a": "..."}
  ]
}
```

---

## 五、数据设计

---

### 5.1 MySQL（FAQ表）

```sql
CREATE TABLE faq (
    id INT PRIMARY KEY AUTO_INCREMENT,
    question VARCHAR(255),
    answer TEXT,
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### 5.2 向量数据库结构（Milvus）

| 字段        | 类型           |
| --------- | ------------ |
| id        | INT          |
| embedding | FLOAT_VECTOR |
| text      | TEXT         |

---

### 5.3 Redis（会话缓存）

| Key          | Value |
| ------------ | ----- |
| session:{id} | 对话历史  |

---

## 六、核心流程详解

---

### 6.1 问答完整流程

```id="flow1"
1. 用户输入问题
2. FastAPI接收请求
3. 生成Embedding
4. 向量数据库检索TopK
5. 拼接上下文
6. 构造Prompt
7. 调用百炼大模型
8. 返回答案
```

---

### 6.2 时序图

```id="seq1"
User → API → RAG → Embedding → VectorDB
VectorDB → RAG → Prompt → LLM
LLM → RAG → API → User
```

---

## 七、关键代码实现

---

### 7.1 FastAPI入口

```python
from fastapi import FastAPI
from app.api.chat import router

app = FastAPI()
app.include_router(router, prefix="/chat")
```

---

### 7.2 RAG核心

```python
def answer(question):
    emb = embed(question)
    docs = search_vector(emb, top_k=3)
    context = "\n".join(docs)
    prompt = build_prompt(context, question)
    return call_llm(prompt)
```

---

### 7.3 百炼调用

```python
import os
from openai import OpenAI

client = OpenAI(
    # 若没有配置环境变量，请用百炼API Key将下行替换为：api_key="sk-xxx"
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    # 模型列表：https://help.aliyun.com/zh/model-studio/getting-started/models
    model="qwen-plus",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你是谁？"},
    ]
)
print(completion.model_dump_json())
```

---

## 八、部署架构

---

### 8.1 部署结构

```id="deploy1"
Nginx
 ↓
FastAPI
 ↓
Redis
 ↓
MySQL
 ↓
Milvus
 ↓
阿里云百炼API
```

---

### 8.2 部署方式

| 阶段  | 方案                  |
| --- | ------------------- |
| MVP | 单机部署                |
| 生产  | Docker + Kubernetes |

---

## 九、性能优化

---

### 9.1 缓存

* Redis缓存热点问题
* embedding缓存

---

### 9.2 检索优化

* TopK控制
* 文本分块（chunk size=300）

---

### 9.3 Prompt优化

* 控制上下文长度
* 去重

---

## 十、安全设计

---

* API Key保护
* 限流（防刷）
* 敏感词过滤
* 日志审计

---

## 十一、可扩展能力

---

* 多语言支持
* 语音问答（ASR/TTS）
* 知识库自动更新
* 用户画像

---

## 十二、总结

本系统采用：

* Python（FastAPI）
* 阿里云百炼（Qwen）
* RAG架构（核心）

实现：

✅ 高准确率问答
✅ 低复杂度系统
✅ 可快速上线

适合作为物业 AI 客服 MVP 和商业系统基础。

---
