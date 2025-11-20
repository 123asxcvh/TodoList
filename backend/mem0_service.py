#!/usr/bin/env python3
"""
统一的 Mem0 服务
"""

import logging
from typing import Dict, List, Any
from datetime import datetime
from dataclasses import dataclass
from mem0 import MemoryClient
from openai import OpenAI
from config import Config
import httpx

logger = logging.getLogger(__name__)

@dataclass
class SearchResult:
    """搜索结果"""
    id: str = ""
    memory: str = ""
    metadata: Dict[str, Any] = None
    score: float = 0.0
    created_at: str = ""

    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class Mem0Service:
    """Mem0 服务类"""

    def __init__(self):
        config = Config.get_mem0_client_config()
        self.client = MemoryClient(
            api_key=config["api_key"],
            org_id=config["org_id"],
            project_id=config["project_id"]
        )
        self.openai_client = OpenAI(
            api_key=Config.API_KEY,
            base_url=Config.BASE_URL
        )

    def add_memory(self, content: str, user_id: str = "alexwood",
                   metadata: Dict[str, Any] = None) -> bool:
        """添加记忆"""
        self.client.add(
            messages=[{"role": "user", "content": content}],
            user_id=user_id,
            metadata=metadata or {}
        )
        return True

    def _make_api_request(self, method: str, url: str, params=None, json=None) -> List[SearchResult]:
        """统一的API请求方法"""
        headers = {
            "Authorization": f"Token {Config.MEM0_API_KEY}",
            "Content-Type": "application/json"
        }

        response = httpx.request(method, url, headers=headers, params=params, json=json, timeout=30)

        if response.status_code != 200:
            return []

        try:
            data = response.json()
            results = data if isinstance(data, list) else data.get("results", [])

            return [
                SearchResult(
                    id=item.get('id', ''),
                    memory=item.get('memory', ''),
                    metadata=item.get('metadata', {}),
                    score=item.get('score', 0.0),
                    created_at=item.get('created_at', '')
                )
                for item in results if isinstance(item, dict)
            ]
        except:
            return []

    def search_memories(self, query: str, user_id: str = "alexwood",
                        limit: int = 10, memory_type: str = None) -> List[SearchResult]:
        """搜索记忆"""
        search_data = {"query": query, "user_id": user_id, "limit": limit}
        if memory_type:
            search_data["filters"] = {"metadata": {"type": memory_type}}

        return self._make_api_request("POST", "https://api.mem0.ai/v1/memories/search/", json=search_data)

    def get_all_memories(self, user_id: str = "alexwood") -> List[SearchResult]:
        """获取所有记忆"""
        return self._make_api_request("GET", "https://api.mem0.ai/v1/memories/", params={"user_id": user_id})

    def update_memory(self, memory_id: str, text: str, metadata: Dict[str, Any] = None) -> bool:
        """更新记忆"""
        self.client.update(memory_id=memory_id, text=text, metadata=metadata or {})
        return True

    def delete_memory(self, memory_id: str) -> bool:
        """删除记忆"""
        try:
            self.client.delete(memory_id=memory_id)
            return True
        except Exception as e:
            logger.error(f"删除记忆失败: {e}")
            return False

    def search_tasks_memories(self, user_id: str = "alexwood") -> List[SearchResult]:
        """搜索任务相关的记忆"""
        return self.get_all_memories(user_id)

    def _make_ai_call(self, message: str, memories_str: str) -> str:
        """执行AI调用的内部方法"""
        response = self.openai_client.chat.completions.create(
            model=Config.LLM_MODEL,
            messages=[
                {"role": "system", "content": f"你是一个有帮助的AI助手。基于查询和记忆来回答问题。\n\n用户记忆:\n{memories_str}"},
                {"role": "user", "content": message}
            ],
            temperature=Config.LLM_TEMPERATURE
        )

        return response.choices[0].message.content

    def chat_with_memories(self, message: str, user_id: str = "alexwood", save_conversation: bool = True) -> Dict[str, Any]:
        """基于记忆的AI对话"""
        try:
            relevant_memories = self.search_memories(message, user_id, limit=5)
            memories_str = "\n".join(f"- {memory.memory}" for memory in relevant_memories)

            # 直接调用AI
            assistant_response = self._make_ai_call(message, memories_str)

            if save_conversation:
                self.client.add(
                    messages=[
                        {"role": "user", "content": message},
                        {"role": "assistant", "content": assistant_response}
                    ],
                    user_id=user_id,
                    version="v2",
                    metadata={"type": "conversation"}
                )

            return {
                "success": True,
                "response": assistant_response,
                "memories_used": len(relevant_memories),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"AI对话失败: {e}")
            # 提供fallback响应
            fallback_response = "## 🤖 AI助手暂时不可用\n\n**问题**: AI服务暂时过载或不可用\n\n**建议**:\n• 请稍后重试\n• 检查网络连接\n• 或继续使用其他功能\n\n📝 **您可以继续使用**:\n✅ 任务管理\n✅ 日记记录\n✅ 记忆搜索\n\nAI服务恢复后，您将获得完整的智能建议功能。"

            return {
                "success": False,
                "response": fallback_response,
                "memories_used": 0,
                "timestamp": datetime.now().isoformat(),
                "error": str(e)
            }

    

# 全局服务实例
mem0_service = Mem0Service()


def get_mem0_service() -> Mem0Service:
    """获取 Mem0 服务实例"""
    return mem0_service