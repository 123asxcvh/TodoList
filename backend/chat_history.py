#!/usr/bin/env python3
"""
AI对话历史管理器
"""

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Optional
from config import Config

logger = logging.getLogger(__name__)

class ChatHistoryManager:
    """AI对话历史管理器"""

    def __init__(self):
        self.chat_history_file = "chat_history.json"
        self.chat_histories = self.load_chat_histories()

    def load_chat_histories(self) -> Dict[str, List[Dict]]:
        """加载所有用户的对话历史"""
        if os.path.exists(self.chat_history_file):
            try:
                with open(self.chat_history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"加载对话历史失败: {e}")
                return {}
        return {}

    def save_chat_histories(self) -> None:
        """保存所有用户的对话历史"""
        try:
            with open(self.chat_history_file, 'w', encoding='utf-8') as f:
                json.dump(self.chat_histories, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            logger.error(f"保存对话历史失败: {e}")

    def add_chat_message(self, user_id: str, message: Dict) -> None:
        """添加对话消息"""
        if user_id not in self.chat_histories:
            self.chat_histories[user_id] = []

        # 添加时间戳
        message['timestamp'] = datetime.now().isoformat()
        message['id'] = f"msg-{int(datetime.now().timestamp() * 1000)}-{len(self.chat_histories[user_id])}"

        self.chat_histories[user_id].append(message)
        self.save_chat_histories()

    def get_chat_history(self, user_id: str, limit: int = 50) -> List[Dict]:
        """获取用户对话历史"""
        history = self.chat_histories.get(user_id, [])
        # 返回最近的对话，按时间戳排序
        sorted_history = sorted(history, key=lambda x: x.get('timestamp', ''), reverse=True)
        return sorted_history[:limit]

    def clear_chat_history(self, user_id: str) -> bool:
        """清空用户对话历史"""
        if user_id in self.chat_histories:
            del self.chat_histories[user_id]
            self.save_chat_histories()
            return True
        return False

    def delete_chat_message(self, user_id: str, message_id: str) -> bool:
        """删除特定对话消息"""
        if user_id in self.chat_histories:
            original_length = len(self.chat_histories[user_id])
            self.chat_histories[user_id] = [
                msg for msg in self.chat_histories[user_id]
                if msg.get('id') != message_id
            ]
            if len(self.chat_histories[user_id]) < original_length:
                self.save_chat_histories()
                return True
        return False

    def get_chat_statistics(self, user_id: str) -> Dict:
        """获取对话统计信息"""
        history = self.chat_histories.get(user_id, [])

        user_messages = [msg for msg in history if msg.get('type') == 'user']
        assistant_messages = [msg for msg in history if msg.get('type') == 'assistant']

        return {
            'total_messages': len(history),
            'user_messages': len(user_messages),
            'assistant_messages': len(assistant_messages),
            'last_activity': max([msg.get('timestamp') for msg in history]) if history else None,
            'first_chat': min([msg.get('timestamp') for msg in history]) if history else None
        }