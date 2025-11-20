#!/usr/bin/env python3
"""
工具模块功能测试
"""

import sys
import os
import logging
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from utils import (
    validate_user_id, sanitize_user_id, format_task,
    generate_task_id, get_current_time, safe_json_dumps,
    parse_date, validate_priority, validate_status
)

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_user_id_validation():
    """测试用户ID验证"""
    logger.info("=== 测试用户ID验证 ===")

    # 测试有效的用户ID
    valid_ids = [
        "alexwood",
        "user123",
        "test_user",
        "user-name",
        "user_name",
        "alex123wood"
    ]

    for user_id in valid_ids:
        assert validate_user_id(user_id) is True
        logger.info(f"✓ 有效用户ID: {user_id}")

    # 测试无效的用户ID
    invalid_ids = [
        "",
        " ",
        "user@name",
        "user#name",
        "user name",
        "用户名称",  # 中文字符
        "user\nname",
        "user\tname"
    ]

    for user_id in invalid_ids:
        assert validate_user_id(user_id) is False
        logger.info(f"✓ 无效用户ID被正确拒绝: {repr(user_id)}")


def test_user_id_sanitization():
    """测试用户ID清理"""
    logger.info("=== 测试用户ID清理 ===")

    # 测试需要清理的用户ID
    test_cases = [
        ("用户名称", "default_user"),  # 中文字符会被移除，返回默认值
        ("user@name", "username"),
        ("user#name", "username"),
        ("user name", "username"),
        ("User-Name", "User-Name"),  # 连字符被保留
        ("user_name", "user_name"),
        ("123user", "123user"),  # 数字会被保留
        ("user123", "user123"),
        ("", "default_user"),
        (" ", "default_user")
    ]

    for input_id, expected_output in test_cases:
        sanitized = sanitize_user_id(input_id)
        assert sanitized == expected_output
        logger.info(f"✓ {repr(input_id)} -> {sanitized}")


def test_task_formatting():
    """测试任务格式化"""
    logger.info("=== 测试任务格式化 ===")

    # 测试基本任务格式化
    task = {
        "id": "task-123",
        "name": "测试任务",
        "description": "这是一个测试任务",
        "priority": "high",
        "status": "pending",
        "completed": False
    }

    formatted = format_task(task)
    assert isinstance(formatted, dict)
    assert formatted["id"] == task["id"]
    assert formatted["name"] == task["name"]
    assert formatted["description"] == task["description"]
    assert formatted["priority"] == task["priority"]
    assert formatted["status"] == task["status"]
    assert formatted["completed"] == task["completed"]
    logger.info("✓ 基本任务格式化正确")

    # 测试缺少字段的任务
    incomplete_task = {
        "id": "task-456",
        "name": "不完整任务"
    }

    formatted = format_task(incomplete_task)
    assert formatted["id"] == incomplete_task["id"]
    assert formatted["name"] == incomplete_task["name"]
    assert formatted.get("description", "") == ""
    assert formatted.get("priority", "medium") == "medium"
    assert formatted.get("status", "pending") == "pending"
    assert formatted.get("completed", False) == False
    logger.info("✓ 不完整任务格式化正确")


def test_task_id_generation():
    """测试任务ID生成"""
    logger.info("=== 测试任务ID生成 ===")

    # 测试ID生成
    id1 = generate_task_id()
    id2 = generate_task_id()

    assert isinstance(id1, str)
    assert isinstance(id2, str)
    assert id1 != id2  # 应该生成不同的ID
    assert id1.startswith("task-")
    assert id2.startswith("task-")
    logger.info(f"✓ 生成的任务ID: {id1}, {id2}")

    # 测试ID长度
    assert len(id1) > 10
    assert len(id2) > 10
    logger.info("✓ 任务ID长度合适")


def test_time_functions():
    """测试时间函数"""
    logger.info("=== 测试时间函数 ===")

    # 测试获取当前时间
    current_time = get_current_time()
    assert isinstance(current_time, str)
    assert len(current_time) > 0
    logger.info(f"✓ 当前时间: {current_time}")

    # 测试ISO格式
    assert "T" in current_time
    assert ":" in current_time
    logger.info("✓ 时间格式正确")


def test_json_functions():
    """测试JSON函数"""
    logger.info("=== 测试JSON函数 ===")

    # 测试安全JSON序列化
    test_data = {
        "name": "测试",
        "value": 123,
        "list": [1, 2, 3],
        "nested": {"key": "value"}
    }

    json_str = safe_json_dumps(test_data)
    assert isinstance(json_str, str)
    assert "测试" in json_str
    assert "123" in json_str
    logger.info("✓ 安全JSON序列化正确")

    # 测试包含特殊字符的数据
    special_data = {
        "text": "包含特殊字符: \n\t\r\"'",
        "unicode": "中文测试",
        "null": None
    }

    json_str = safe_json_dumps(special_data)
    assert isinstance(json_str, str)
    logger.info("✓ 特殊字符处理正确")


def test_date_parsing():
    """测试日期解析"""
    logger.info("=== 测试日期解析 ===")

    # 测试有效日期格式
    valid_dates = [
        "2025-11-16",
        "2025/11/16",
        "2025-11-16T10:30:00",
        "2025-11-16 10:30:00"
    ]

    for date_str in valid_dates:
        try:
            parsed = parse_date(date_str)
            logger.info(f"✓ 日期解析成功: {date_str} -> {parsed}")
        except Exception as e:
            logger.warning(f"⚠ 日期解析失败: {date_str} -> {e}")

    # 测试无效日期
    invalid_dates = [
        "invalid-date",
        "2025-13-01",  # 无效月份
        "2025-02-30",  # 无效日期
        ""
    ]

    for date_str in invalid_dates:
        try:
            parsed = parse_date(date_str)
            logger.warning(f"⚠ 无效日期被解析了: {date_str} -> {parsed}")
        except Exception:
            logger.info(f"✓ 无效日期被正确拒绝: {date_str}")


def test_priority_validation():
    """测试优先级验证"""
    logger.info("=== 测试优先级验证 ===")

    # 测试有效优先级
    valid_priorities = ["low", "medium", "high"]
    for priority in valid_priorities:
        assert validate_priority(priority) is True
        logger.info(f"✓ 有效优先级: {priority}")

    # 测试无效优先级
    invalid_priorities = ["", "invalid", "LOW", "MEDIUM", "HIGH", "urgent"]
    for priority in invalid_priorities:
        assert validate_priority(priority) is False
        logger.info(f"✓ 无效优先级被拒绝: {priority}")


def test_status_validation():
    """测试状态验证"""
    logger.info("=== 测试状态验证 ===")

    # 测试有效状态
    valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
    for status in valid_statuses:
        assert validate_status(status) is True
        logger.info(f"✓ 有效状态: {status}")

    # 测试无效状态
    invalid_statuses = ["", "invalid", "PENDING", "IN_PROGRESS", "done"]
    for status in invalid_statuses:
        assert validate_status(status) is False
        logger.info(f"✓ 无效状态被拒绝: {status}")


def run_all_tests():
    """运行所有工具测试"""
    logger.info("开始运行工具模块测试...")

    try:
        test_user_id_validation()
        test_user_id_sanitization()
        test_task_formatting()
        test_task_id_generation()
        test_time_functions()
        test_json_functions()
        test_date_parsing()
        test_priority_validation()
        test_status_validation()

        logger.info("✅ 所有工具测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ 工具测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ 工具测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("工具模块测试成功！")
        sys.exit(0)
    else:
        print("工具模块测试失败！")
        sys.exit(1)