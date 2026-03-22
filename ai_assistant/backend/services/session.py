"""多轮对话会话管理（内存存储）"""
import uuid
from collections import OrderedDict

from backend.config import MAX_HISTORY_ROUNDS

# session_id -> [{"role": "user"/"assistant", "content": "..."}, ...]
_sessions: OrderedDict[str, list[dict]] = OrderedDict()
_MAX_SESSIONS = 1000


def _trim_sessions():
    """保持会话数量上限，淘汰最老的"""
    while len(_sessions) > _MAX_SESSIONS:
        _sessions.popitem(last=False)


def create_session_id() -> str:
    """生成新的 session_id"""
    return str(uuid.uuid4())


def get_history(session_id: str) -> list[dict]:
    """获取会话历史，保留最近 N 轮"""
    history = _sessions.get(session_id, [])
    # 每轮 = user + assistant，保留最近 MAX_HISTORY_ROUNDS 轮
    max_items = MAX_HISTORY_ROUNDS * 2
    return history[-max_items:] if len(history) > max_items else history


def append_message(session_id: str, role: str, content: str) -> None:
    """追加一条消息到会话历史"""
    if session_id not in _sessions:
        _sessions[session_id] = []
        _trim_sessions()
    _sessions[session_id].append({"role": role, "content": content})
    # 移动为最近访问
    _sessions.move_to_end(session_id)
