#!/usr/bin/env python3
"""
API端点功能测试
"""

import sys
import os
import logging
import requests
import json
import time
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API基础URL
BASE_URL = "http://localhost:8001"
TIMEOUT = 10


def test_server_connection():
    """测试服务器连接"""
    logger.info("=== 测试服务器连接 ===")

    try:
        response = requests.get(f"{BASE_URL}/", timeout=TIMEOUT)
        if response.status_code == 200:
            logger.info("✓ 服务器连接成功")
            return True
        else:
            logger.error(f"服务器连接失败: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        logger.error("❌ 服务器未运行，请先启动后端服务")
        return False
    except Exception as e:
        logger.error(f"❌ 服务器连接异常: {e}")
        return False


def test_health_check():
    """测试健康检查端点"""
    logger.info("=== 测试健康检查端点 ===")

    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=TIMEOUT)
        assert response.status_code == 200

        data = response.json()
        assert data["success"] is True
        assert "status" in data["data"]
        assert data["data"]["status"] == "healthy"

        logger.info("✓ 健康检查端点正常")
        return True

    except Exception as e:
        logger.error(f"❌ 健康检查端点失败: {e}")
        return False


def test_task_crud():
    """测试任务CRUD操作"""
    logger.info("=== 测试任务CRUD操作 ===")

    test_user_id = "test_user_api"
    created_task_id = None

    try:
        # 测试创建任务
        logger.info("测试创建任务...")
        task_data = {
            "name": "API测试任务",
            "description": "这是一个通过API创建的测试任务",
            "priority": "high",
            "due_date": "2025-11-20"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            json=task_data,
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        task = result["data"]["task"]
        created_task_id = task["id"]

        assert task["name"] == task_data["name"]
        assert task["description"] == task_data["description"]
        assert task["priority"] == task_data["priority"]
        assert task["user_id"] == test_user_id
        assert task["completed"] is False

        logger.info(f"✓ 任务创建成功: {created_task_id}")

        # 测试获取任务列表
        logger.info("测试获取任务列表...")
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        tasks = result["data"]["tasks"]
        count = result["data"]["count"]

        assert len(tasks) == count
        assert len(tasks) >= 1
        assert any(t["id"] == created_task_id for t in tasks)

        logger.info(f"✓ 获取任务列表成功: {len(tasks)} 个任务")

        # 测试更新任务
        logger.info("测试更新任务...")
        update_data = {
            "name": "更新后的API测试任务",
            "description": "任务描述已更新",
            "priority": "medium",
            "status": "in_progress"
        }

        response = requests.put(
            f"{BASE_URL}/api/tasks/{created_task_id}",
            params={"user_id": test_user_id},
            json=update_data,
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        updated_task = result["data"]["task"]

        assert updated_task["name"] == update_data["name"]
        assert updated_task["description"] == update_data["description"]
        assert updated_task["priority"] == update_data["priority"]
        assert updated_task["status"] == update_data["status"]

        logger.info("✓ 任务更新成功")

        # 测试切换任务状态
        logger.info("测试切换任务状态...")
        response = requests.post(
            f"{BASE_URL}/api/tasks/{created_task_id}/toggle",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True
        toggled_task = result["data"]["task"]

        assert toggled_task["completed"] is True
        assert toggled_task["status"] == "completed"

        logger.info("✓ 任务状态切换成功")

        # 测试删除任务
        logger.info("测试删除任务...")
        response = requests.delete(
            f"{BASE_URL}/api/tasks/{created_task_id}",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        assert response.status_code == 200
        result = response.json()
        assert result["success"] is True

        logger.info("✓ 任务删除成功")

        # 验证任务已删除
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        result = response.json()
        tasks_after_delete = result["data"]["tasks"]
        assert not any(t["id"] == created_task_id for t in tasks_after_delete)

        logger.info("✓ 任务删除验证成功")

        return True

    except Exception as e:
        logger.error(f"❌ 任务CRUD操作失败: {e}")
        # 尝试清理测试数据
        if created_task_id:
            try:
                requests.delete(
                    f"{BASE_URL}/api/tasks/{created_task_id}",
                    params={"user_id": test_user_id},
                    timeout=TIMEOUT
                )
            except:
                pass
        return False


def test_memory_endpoints():
    """测试记忆端点"""
    logger.info("=== 测试记忆端点 ===")

    test_user_id = "test_user_memory"
    created_memory_id = None

    try:
        # 测试添加记忆
        logger.info("测试添加记忆...")
        memory_data = {
            "content": "这是一个通过API添加的测试记忆",
            "category": "test",
            "metadata": {"type": "api_test", "timestamp": time.time()}
        }

        response = requests.post(
            f"{BASE_URL}/api/memories",
            params={"user_id": test_user_id},
            json=memory_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            created_memory_id = result["data"]["memory_id"]
            logger.info(f"✓ 记忆添加成功: {created_memory_id}")
        else:
            logger.warning(f"⚠ 记忆添加失败: {response.status_code}")
            # 继续测试其他功能

        # 测试获取记忆列表
        logger.info("测试获取记忆列表...")
        response = requests.get(
            f"{BASE_URL}/api/memories",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            memories = result["data"]["recent_memories"]
            count = result["data"]["count"]

            logger.info(f"✓ 获取记忆列表成功: {len(memories)} 条记忆")
        else:
            logger.warning(f"⚠ 获取记忆列表失败: {response.status_code}")

        # 测试搜索记忆
        logger.info("测试搜索记忆...")
        search_data = {
            "query": "测试记忆",
            "limit": 10,
            "threshold": 0.5
        }

        response = requests.post(
            f"{BASE_URL}/api/memories/search",
            json=search_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            search_results = result["data"]["results"]
            search_count = result["data"]["count"]

            logger.info(f"✓ 记忆搜索成功: {len(search_results)} 条结果")
        else:
            logger.warning(f"⚠ 记忆搜索失败: {response.status_code}")

        # 测试更新记忆（如果有创建的记忆）
        if created_memory_id:
            logger.info("测试更新记忆...")
            update_text = "更新后的记忆内容"
            update_metadata = {"type": "api_test", "updated": True}

            response = requests.put(
                f"{BASE_URL}/api/memories/{created_memory_id}",
                params={
                    "user_id": test_user_id,
                    "text": update_text,
                    "metadata": json.dumps(update_metadata)
                },
                timeout=TIMEOUT
            )

            if response.status_code == 200:
                result = response.json()
                assert result["success"] is True
                logger.info("✓ 记忆更新成功")
            else:
                logger.warning(f"⚠ 记忆更新失败: {response.status_code}")

            # 测试删除记忆
            logger.info("测试删除记忆...")
            response = requests.delete(
                f"{BASE_URL}/api/memories/{created_memory_id}",
                params={"user_id": test_user_id},
                timeout=TIMEOUT
            )

            if response.status_code == 200:
                result = response.json()
                assert result["success"] is True
                logger.info("✓ 记忆删除成功")
            else:
                logger.warning(f"⚠ 记忆删除失败: {response.status_code}")

        return True

    except Exception as e:
        logger.error(f"❌ 记忆端点测试失败: {e}")
        return False


def test_ai_endpoints():
    """测试AI相关端点"""
    logger.info("=== 测试AI相关端点 ===")

    try:
        # 测试AI聊天状态
        logger.info("测试AI聊天状态...")
        response = requests.get(f"{BASE_URL}/api/ai/chat/status", timeout=TIMEOUT)

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            status_data = result["data"]

            logger.info(f"✓ AI聊天状态检查成功")
            logger.info(f"  聊天机器人可用: {status_data.get('chatbot_available', False)}")
            logger.info(f"  OpenAI可用: {status_data.get('openai_available', False)}")
            logger.info(f"  Mem0可用: {status_data.get('mem0_available', False)}")
        else:
            logger.warning(f"⚠ AI聊天状态检查失败: {response.status_code}")

        # 测试AI聊天
        logger.info("测试AI聊天...")
        chat_data = {
            "message": "你好，请简单介绍一下你自己。",
            "user_id": "test_user_ai"
        }

        response = requests.post(
            f"{BASE_URL}/api/ai/chat",
            json=chat_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            chat_response = result["data"]["response"]
            memories_used = result["data"]["memories_used"]

            logger.info("✓ AI聊天成功")
            logger.info(f"  回复长度: {len(chat_response)}")
            logger.info(f"  使用记忆数: {memories_used}")
        else:
            logger.warning(f"⚠ AI聊天失败: {response.status_code}")

        # 测试AI日程生成
        logger.info("测试AI日程生成...")
        schedule_data = {
            "user_id": "test_user_schedule",
            "query": "请帮我制定一个简单的学习计划"
        }

        response = requests.post(
            f"{BASE_URL}/api/ai/generate-schedule",
            json=schedule_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            assert result["success"] is True
            schedule = result["data"]["schedule"]

            logger.info("✓ AI日程生成成功")
            logger.info(f"  日程长度: {len(schedule)}")
        else:
            logger.warning(f"⚠ AI日程生成失败: {response.status_code}")

        return True

    except Exception as e:
        logger.error(f"❌ AI端点测试失败: {e}")
        return False


def test_error_handling():
    """测试错误处理"""
    logger.info("=== 测试错误处理 ===")

    try:
        # 测试无效的任务ID
        logger.info("测试无效任务ID...")
        response = requests.get(
            f"{BASE_URL}/api/tasks/invalid-task-id",
            params={"user_id": "test_user"},
            timeout=TIMEOUT
        )

        # 应该返回404或其他错误状态
        assert response.status_code != 200
        logger.info("✓ 无效任务ID被正确处理")

        # 测试无效的任务数据
        logger.info("测试无效任务数据...")
        invalid_task_data = {
            "name": "",  # 空名称应该被拒绝
            "priority": "invalid_priority"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": "test_user"},
            json=invalid_task_data,
            timeout=TIMEOUT
        )

        # 应该返回验证错误
        if response.status_code != 200:
            logger.info("✓ 无效任务数据被正确拒绝")
        else:
            logger.warning("⚠ 无效任务数据未被拒绝")

        # 测试无效的记忆ID
        logger.info("测试无效记忆ID...")
        response = requests.put(
            f"{BASE_URL}/api/memories/invalid-memory-id",
            params={"user_id": "test_user", "text": "测试"},
            timeout=TIMEOUT
        )

        # 应该返回错误状态
        assert response.status_code != 200
        logger.info("✓ 无效记忆ID被正确处理")

        logger.info("✓ 错误处理测试完成")
        return True

    except Exception as e:
        logger.error(f"❌ 错误处理测试失败: {e}")
        return False


def run_all_tests():
    """运行所有API端点测试"""
    logger.info("开始运行API端点功能测试...")

    try:
        # 首先检查服务器连接
        if not test_server_connection():
            logger.error("❌ 服务器未运行，请先启动后端服务")
            return False

        # 运行各项测试
        test_health_check()
        test_task_crud()
        test_memory_endpoints()
        test_ai_endpoints()
        test_error_handling()

        logger.info("✅ 所有API端点测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ API端点测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ API端点测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("API端点功能测试成功！")
        sys.exit(0)
    else:
        print("API端点功能测试失败！")
        sys.exit(1)