#!/usr/bin/env python3
"""
AI Chatbot 服务
使用Mem0记忆增强的AI对话功能
"""

import logging
from datetime import datetime
from openai import OpenAI
from config import Config
from mem0_service import get_mem0_service
from typing import Dict

logger = logging.getLogger(__name__)

class AIChatbot:
    """AI聊天机器人服务"""

    def __init__(self):
        """初始化AI聊天机器人"""
        self.client = OpenAI(
            api_key=Config.API_KEY,
            base_url=Config.BASE_URL
        )

    def chat_with_memories(self, message: str, user_id: str = "default_user") -> Dict:
        """与AI对话，并利用记忆增强响应"""
        mem0_service = get_mem0_service()

        # 搜索相关记忆
        search_results = mem0_service.search_memories(message, user_id, limit=5)
        relevant_memories = [memory.memory for memory in search_results]
        memories_str = "\\n".join(f"- {memory}" for memory in relevant_memories) if relevant_memories else "暂无相关记忆"

        # 构建系统提示
        system_prompt = (
            "You are a helpful AI assistant. Answer the question based on the query and user memories. "
            "Be conversational, empathetic, and helpful. "
            "If there are relevant memories, reference them to provide personalized responses. "
            f"User Memories:\\n{memories_str}"
        )

        # 生成AI回复
        response = self.client.chat.completions.create(
            model=Config.LLM_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": message}
            ],
            temperature=Config.LLM_TEMPERATURE
        )
        assistant_response = response.choices[0].message.content

        # 保存对话到记忆
        conversation_messages = [
            {"role": "user", "content": message},
            {"role": "assistant", "content": assistant_response}
        ]

        for msg in conversation_messages:
            mem0_service.add_memory(
                content=f"{msg['role']}: {msg['content']}",
                user_id=user_id,
                metadata={
                    "type": "chat_conversation",
                    "timestamp": datetime.now().isoformat()
                }
            )

        return {
            "success": True,
            "response": assistant_response,
            "memories_used": len(relevant_memories),
            "timestamp": datetime.now().isoformat()
        }