#!/usr/bin/env python3
"""
工具函数模块
提供通用的工具函数和响应格式化
"""

import logging
from typing import Dict, Any, Optional
from datetime import datetime
from fastapi import HTTPException

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def success_response(data: Any = None, message: str = "操作成功") -> Dict[str, Any]:
    """统一成功响应格式"""
    response = {
        "success": True,
        "message": message,
        "timestamp": datetime.now().isoformat(),
    }
    if data is not None:
        response["data"] = data
    return response


def error_response(message: str, error_code: int = 500, details: Optional[Dict] = None) -> Dict[str, Any]:
    """统一错误响应格式"""
    response = {
        "success": False,
        "message": message,
        "error_code": error_code,
        "timestamp": datetime.now().isoformat(),
    }
    if details:
        response["details"] = details
    return response


def handle_service_error(e: Exception, service_name: str = "服务") -> HTTPException:
    """统一处理服务错误"""
    error_msg = str(e)
    logger.error(f"{service_name}错误: {error_msg}", exc_info=True)
    
    # 根据错误类型返回不同的状态码
    if "未初始化" in error_msg or "不可用" in error_msg:
        status_code = 503
    elif "未找到" in error_msg or "不存在" in error_msg:
        status_code = 404
    elif "权限" in error_msg or "认证" in error_msg:
        status_code = 401
    else:
        status_code = 500
    
    return HTTPException(
        status_code=status_code,
        detail=error_response(
            message=f"{service_name}错误: {error_msg}",
            error_code=status_code
        )
    )


def validate_user_id(user_id: str) -> bool:
    """验证用户ID格式"""
    if not user_id or not isinstance(user_id, str):
        return False
    if not user_id.strip():  # 检查是否为空或只包含空白字符
        return False
    if len(user_id) > 100:  # 限制长度
        return False
    # 检查是否包含不允许的字符
    import re
    if re.search(r'[^a-zA-Z0-9_-]', user_id):
        return False
    return True


def sanitize_user_id(user_id: str) -> str:
    """清理用户ID，移除不安全字符"""
    # 移除特殊字符，只保留字母、数字、下划线和连字符
    import re
    sanitized = re.sub(r'[^a-zA-Z0-9_-]', '', user_id)

    # 如果结果为空，返回默认值
    if not sanitized:
        return "default_user"

    return sanitized[:100]  # 限制长度


def format_task(task: Dict[str, Any]) -> Dict[str, Any]:
    """格式化任务数据"""
    return {
        "id": task.get("id"),
        "name": task.get("name"),
        "description": task.get("description", ""),
        "priority": task.get("priority", "medium"),
        "due_date": task.get("due_date"),
        "list_name": task.get("list_name", "收集箱"),
        "completed": task.get("completed", False),
        "status": task.get("status", "pending"),
        "created_at": task.get("created_at"),
        "updated_at": task.get("updated_at"),
        "user_id": task.get("user_id"),
    }


def format_memory(memory: Dict[str, Any]) -> Dict[str, Any]:
    """格式化记忆数据"""
    return {
        "id": memory.get("id"),
        "memory": memory.get("memory", ""),
        "score": memory.get("score"),
        "metadata": memory.get("metadata", {}),
        "created_at": memory.get("created_at"),
    }


def generate_task_id() -> str:
    """生成任务ID"""
    import time
    timestamp = int(time.time() * 1000)
    return f"task-{timestamp}"


def get_current_time() -> str:
    """获取当前时间ISO格式"""
    return datetime.now().isoformat()


def safe_json_dumps(data: Any) -> str:
    """安全的JSON序列化"""
    import json
    try:
        return json.dumps(data, ensure_ascii=False, default=str)
    except (TypeError, ValueError) as e:
        logger.error(f"JSON序列化失败: {e}")
        return "{}"


def parse_date(date_str: str) -> datetime:
    """解析日期字符串"""
    if not date_str:
        raise ValueError("日期字符串不能为空")

    # 尝试不同的日期格式
    date_formats = [
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M:%S.%f",
        "%Y-%m-%dT%H:%M:%SZ",
        "%Y-%m-%d %H:%M",
    ]

    for fmt in date_formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue

    raise ValueError(f"无法解析日期格式: {date_str}")


def validate_priority(priority: str) -> bool:
    """验证优先级"""
    valid_priorities = ["low", "medium", "high"]
    return priority in valid_priorities


def validate_status(status: str) -> bool:
    """验证状态"""
    valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
    return status in valid_statuses

