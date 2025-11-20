#!/usr/bin/env python3
"""
日记管理器 - 处理日记的本地文件存储
"""

import json
import logging
from datetime import datetime
from typing import List, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)

class DiaryEntry:
    """日记条目"""
    def __init__(self, content: str, mood: str, tags: List[str],
                 created_at: str = None, id: str = None):
        self.id = id or f"diary_{int(datetime.now().timestamp() * 1000)}"
        self.content = content
        self.mood = mood
        self.tags = tags
        self.created_at = created_at or datetime.now().isoformat()
        self.date = datetime.fromisoformat(self.created_at).strftime('%Y-%m-%d')

class DiaryManager:
    """日记管理器"""

    def __init__(self, diary_file: str = "diary.json"):
        self.diary_file = Path(diary_file)
        self.diaries: List[Dict[str, Any]] = []
        self.load_diaries()

    def load_diaries(self) -> None:
        """加载日记"""
        try:
            if self.diary_file.exists():
                with open(self.diary_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.diaries = data.get('diaries', [])
                logger.info(f"成功加载 {len(self.diaries)} 条日记")
            else:
                self.diaries = []
                logger.info("日记文件不存在，创建新的日记列表")
        except Exception as e:
            logger.error(f"加载日记失败: {e}")
            self.diaries = []

    def save_diaries(self) -> None:
        """保存日记"""
        try:
            data = {
                'diaries': self.diaries,
                'last_updated': datetime.now().isoformat(),
                'total_count': len(self.diaries)
            }

            # 确保目录存在
            self.diary_file.parent.mkdir(exist_ok=True)

            with open(self.diary_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            logger.info(f"成功保存 {len(self.diaries)} 条日记到 {self.diary_file}")
        except Exception as e:
            logger.error(f"保存日记失败: {e}")
            raise e

    def add_diary(self, content: str, mood: str = "neutral",
                   tags: List[str] = None) -> Dict[str, Any]:
        """添加日记"""
        try:
            entry = DiaryEntry(content, mood, tags or [])
            diary_dict = {
                'id': entry.id,
                'content': entry.content,
                'mood': entry.mood,
                'tags': entry.tags,
                'created_at': entry.created_at,
                'date': entry.date
            }

            self.diaries.append(diary_dict)
            self.save_diaries()

            logger.info(f"成功添加日记: {entry.id}")
            return {
                'success': True,
                'diary': diary_dict,
                'message': '日记添加成功'
            }
        except Exception as e:
            logger.error(f"添加日记失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '添加日记失败'
            }

    def get_diaries(self, limit: int = 50, date_filter: str = None) -> List[Dict[str, Any]]:
        """获取日记列表"""
        try:
            diaries = self.diaries.copy()

            # 按日期过滤
            if date_filter:
                diaries = [d for d in diaries if d.get('date') == date_filter]

            # 按创建时间倒序排列
            diaries.sort(key=lambda x: x.get('created_at', ''), reverse=True)

            # 限制数量
            if limit > 0:
                diaries = diaries[:limit]

            return diaries
        except Exception as e:
            logger.error(f"获取日记列表失败: {e}")
            return []

    def delete_diary(self, diary_id: str) -> Dict[str, Any]:
        """删除日记"""
        try:
            original_count = len(self.diaries)
            self.diaries = [d for d in self.diaries if d.get('id') != diary_id]

            if len(self.diaries) < original_count:
                self.save_diaries()
                logger.info(f"成功删除日记: {diary_id}")
                return {
                    'success': True,
                    'message': '日记删除成功'
                }
            else:
                return {
                    'success': False,
                    'message': '日记不存在'
                }
        except Exception as e:
            logger.error(f"删除日记失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '删除日记失败'
            }

    def get_diary_by_id(self, diary_id: str) -> Dict[str, Any]:
        """根据ID获取日记"""
        try:
            for diary in self.diaries:
                if diary.get('id') == diary_id:
                    return {
                        'success': True,
                        'diary': diary
                    }
            return {
                'success': False,
                'message': '日记不存在'
            }
        except Exception as e:
            logger.error(f"获取日记失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '获取日记失败'
            }

    def update_diary(self, diary_id: str, content: str = None,
                     mood: str = None, tags: List[str] = None) -> Dict[str, Any]:
        """更新日记"""
        try:
            for i, diary in enumerate(self.diaries):
                if diary.get('id') == diary_id:
                    if content is not None:
                        diary['content'] = content
                    if mood is not None:
                        diary['mood'] = mood
                    if tags is not None:
                        diary['tags'] = tags

                    diary['updated_at'] = datetime.now().isoformat()
                    self.diaries[i] = diary
                    self.save_diaries()

                    logger.info(f"成功更新日记: {diary_id}")
                    return {
                        'success': True,
                        'diary': diary,
                        'message': '日记更新成功'
                    }

            return {
                'success': False,
                'message': '日记不存在'
            }
        except Exception as e:
            logger.error(f"更新日记失败: {e}")
            return {
                'success': False,
                'error': str(e),
                'message': '更新日记失败'
            }

    def get_diary_statistics(self) -> Dict[str, Any]:
        """获取日记统计信息"""
        try:
            total_count = len(self.diaries)
            mood_counts = {}
            recent_count = 0

            # 统计心情分布
            for diary in self.diaries:
                mood = diary.get('mood', 'unknown')
                mood_counts[mood] = mood_counts.get(mood, 0) + 1

                # 统计最近7天的日记
                try:
                    diary_date = datetime.fromisoformat(diary.get('created_at', ''))
                    if (datetime.now() - diary_date).days <= 7:
                        recent_count += 1
                except:
                    pass

            return {
                'total_count': total_count,
                'mood_distribution': mood_counts,
                'recent_7_days': recent_count,
                'last_updated': max([d.get('created_at', '') for d in self.diaries]) if self.diaries else None
            }
        except Exception as e:
            logger.error(f"获取日记统计失败: {e}")
            return {
                'total_count': 0,
                'mood_distribution': {},
                'recent_7_days': 0
            }

# 全局日记管理器实例
diary_manager = DiaryManager()

def get_diary_manager() -> DiaryManager:
    """获取日记管理器实例"""
    return diary_manager