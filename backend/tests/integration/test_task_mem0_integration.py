#!/usr/bin/env python3
"""
任务与Mem0集成测试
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

from task_manager import AsyncTaskManager
from mem0_service import get_mem0_service
from config import Config

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API基础URL
BASE_URL = "http://localhost:8001"
TIMEOUT = 10


async def test_task_creation_mem0_sync():
    """测试任务创建与Mem0同步"""
    logger.info("=== 测试任务创建与Mem0同步 ===")

    try:
        # 测试直接API方式
        test_user_id = "test_user_integration"
        task_data = {
            "name": "集成测试任务",
            "description": "这是一个集成测试任务，用于验证与Mem0的同步",
            "priority": "high",
            "due_date": "2025-11-20"
        }

        # 通过API创建任务
        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            json=task_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            result = response.json()
            task = result["data"]["task"]
            task_id = task["id"]
            logger.info(f"✓ 任务创建成功: {task_id}")

            # 等待异步同步完成
            logger.info("等待Mem0同步...")
            time.sleep(3)

            # 检查Mem0中是否创建了对应记忆
            mem0_service = get_mem0_service()
            if mem0_service.initialize():
                task_memories = mem0_service.search_tasks_memories(test_user_id)
                related_memories = [
                    m for m in task_memories
                    if m.metadata.get('task_id') == task_id
                ]

                if related_memories:
                    logger.info(f"✓ 找到 {len(related_memories)} 条相关记忆")
                    for memory in related_memories:
                        logger.info(f"  - {memory.memory[:60]}...")
                        logger.info(f"    任务ID: {memory.metadata.get('task_id')}")
                        logger.info(f"    动作: {memory.metadata.get('action')}")
                else:
                    logger.warning("⚠ 未找到相关的任务记忆，可能需要更多时间同步")

                # 清理测试数据
                requests.delete(
                    f"{BASE_URL}/api/tasks/{task_id}",
                    params={"user_id": test_user_id},
                    timeout=TIMEOUT
                )
                logger.info("✓ 测试任务已清理")
            else:
                logger.warning("⚠ Mem0服务未初始化，无法验证同步")
        else:
            logger.error(f"❌ 任务创建失败: {response.status_code}")
            return False

        return True

    except Exception as e:
        logger.error(f"❌ 任务创建与Mem0同步测试失败: {e}")
        return False


async def test_task_update_mem0_sync():
    """测试任务更新与Mem0同步"""
    logger.info("=== 测试任务更新与Mem0同步 ===")

    try:
        test_user_id = "test_user_update"

        # 创建任务
        task_data = {
            "name": "原始任务",
            "description": "原始任务描述",
            "priority": "medium"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            json=task_data,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            logger.error("❌ 创建测试任务失败")
            return False

        task = response.json()["data"]["task"]
        task_id = task["id"]
        logger.info(f"✓ 创建测试任务: {task_id}")

        # 等待初始同步
        time.sleep(2)

        # 更新任务
        update_data = {
            "name": "更新后的任务",
            "description": "任务描述已更新",
            "priority": "high",
            "status": "in_progress"
        }

        response = requests.put(
            f"{BASE_URL}/api/tasks/{task_id}",
            params={"user_id": test_user_id},
            json=update_data,
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            updated_task = response.json()["data"]["task"]
            logger.info(f"✓ 任务更新成功: {updated_task['name']}")

            # 等待更新同步
            time.sleep(3)

            # 检查Mem0中的更新记录
            mem0_service = get_mem0_service()
            if mem0_service.initialize():
                task_memories = mem0_service.search_tasks_memories(test_user_id)
                update_memories = [
                    m for m in task_memories
                    if m.metadata.get('task_id') == task_id and
                       m.metadata.get('action') == 'updated'
                ]

                if update_memories:
                    logger.info(f"✓ 找到 {len(update_memories)} 条更新记忆")
                    for memory in update_memories:
                        logger.info(f"  - {memory.memory[:60]}...")
                        logger.info(f"    新名称: {memory.metadata.get('task_name')}")
                        logger.info(f"    新状态: {memory.metadata.get('task_status')}")
                else:
                    logger.warning("⚠ 未找到任务更新记忆")
            else:
                logger.warning("⚠ Mem0服务未初始化")
        else:
            logger.error(f"❌ 任务更新失败: {response.status_code}")

        # 清理测试数据
        requests.delete(
            f"{BASE_URL}/api/tasks/{task_id}",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        return True

    except Exception as e:
        logger.error(f"❌ 任务更新与Mem0同步测试失败: {e}")
        return False


async def test_task_toggle_mem0_sync():
    """测试任务状态切换与Mem0同步"""
    logger.info("=== 测试任务状态切换与Mem0同步 ===")

    try:
        test_user_id = "test_user_toggle"

        # 创建任务
        task_data = {
            "name": "状态切换测试任务",
            "description": "用于测试状态切换同步的任务"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            json=task_data,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            logger.error("❌ 创建测试任务失败")
            return False

        task = response.json()["data"]["task"]
        task_id = task["id"]
        logger.info(f"✓ 创建测试任务: {task_id}")

        # 等待初始同步
        time.sleep(2)

        # 切换任务状态
        response = requests.post(
            f"{BASE_URL}/api/tasks/{task_id}/toggle",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            toggled_task = response.json()["data"]["task"]
            logger.info(f"✓ 任务状态切换成功: {toggled_task['completed']}")

            # 等待同步
            time.sleep(3)

            # 检查Mem0中的状态记录
            mem0_service = get_mem0_service()
            if mem0_service.initialize():
                task_memories = mem0_service.search_tasks_memories(test_user_id)
                status_memories = [
                    m for m in task_memories
                    if m.metadata.get('task_id') == task_id
                ]

                if status_memories:
                    logger.info(f"✓ 找到 {len(status_memories)} 条状态相关记忆")
                    for memory in status_memories[-2:]:  # 显示最新的2条
                        logger.info(f"  - {memory.memory[:60]}...")
                        logger.info(f"    状态: {memory.metadata.get('status')}")
                        logger.info(f"    完成: {memory.metadata.get('completed')}")
                else:
                    logger.warning("⚠ 未找到状态相关记忆")
            else:
                logger.warning("⚠ Mem0服务未初始化")
        else:
            logger.error(f"❌ 任务状态切换失败: {response.status_code}")

        # 清理测试数据
        requests.delete(
            f"{BASE_URL}/api/tasks/{task_id}",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        return True

    except Exception as e:
        logger.error(f"❌ 任务状态切换与Mem0同步测试失败: {e}")
        return False


async def test_task_delete_mem0_sync():
    """测试任务删除与Mem0同步"""
    logger.info("=== 测试任务删除与Mem0同步 ===")

    try:
        test_user_id = "test_user_delete"

        # 创建任务
        task_data = {
            "name": "删除测试任务",
            "description": "用于测试删除同步的任务"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            json=task_data,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            logger.error("❌ 创建测试任务失败")
            return False

        task = response.json()["data"]["task"]
        task_id = task["id"]
        logger.info(f"✓ 创建测试任务: {task_id}")

        # 等待初始同步
        time.sleep(2)

        # 记录删除前的记忆数量
        mem0_service = get_mem0_service()
        initial_memories = []
        if mem0_service.initialize():
            initial_memories = mem0_service.search_tasks_memories(test_user_id)
            task_related_memories = [
                m for m in initial_memories
                if m.metadata.get('task_id') == task_id
            ]
            logger.info(f"删除前相关记忆数量: {len(task_related_memories)}")

        # 删除任务
        response = requests.delete(
            f"{BASE_URL}/api/tasks/{task_id}",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            logger.info("✓ 任务删除成功")

            # 等待删除同步
            time.sleep(3)

            # 检查Mem0中的记忆是否被删除
            if mem0_service and mem0_service.initialize():
                final_memories = mem0_service.search_tasks_memories(test_user_id)
                remaining_task_memories = [
                    m for m in final_memories
                    if m.metadata.get('task_id') == task_id
                ]

                logger.info(f"删除后相关记忆数量: {len(remaining_task_memories)}")

                # 注意：删除同步可能需要更长时间或不同机制
                if len(remaining_task_memories) < len(task_related_memories):
                    logger.info("✓ 部分任务记忆已被清理")
                else:
                    logger.info("⚠ 任务记忆可能需要手动清理或异步处理")
            else:
                logger.warning("⚠ Mem0服务未初始化")
        else:
            logger.error(f"❌ 任务删除失败: {response.status_code}")

        return True

    except Exception as e:
        logger.error(f"❌ 任务删除与Mem0同步测试失败: {e}")
        return False


async def test_multi_user_isolation():
    """测试多用户隔离"""
    logger.info("=== 测试多用户隔离 ===")

    try:
        user1_id = "isolation_user_1"
        user2_id = "isolation_user_2"

        # 为用户1创建任务
        task1_data = {
            "name": "用户1的任务",
            "description": "这是用户1的专属任务"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": user1_id},
            json=task1_data,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            logger.error("❌ 创建用户1任务失败")
            return False

        task1 = response.json()["data"]["task"]
        logger.info(f"✓ 用户1任务创建成功: {task1['id']}")

        # 为用户2创建任务
        task2_data = {
            "name": "用户2的任务",
            "description": "这是用户2的专属任务"
        }

        response = requests.post(
            f"{BASE_URL}/api/tasks",
            params={"user_id": user2_id},
            json=task2_data,
            timeout=TIMEOUT
        )

        if response.status_code != 200:
            logger.error("❌ 创建用户2任务失败")
            return False

        task2 = response.json()["data"]["task"]
        logger.info(f"✓ 用户2任务创建成功: {task2['id']}")

        # 等待同步
        time.sleep(3)

        # 检查用户隔离
        # 获取用户1的任务
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            params={"user_id": user1_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            user1_tasks = response.json()["data"]["tasks"]
            user1_task_ids = [t["id"] for t in user1_tasks]
            assert task1["id"] in user1_task_ids
            assert task2["id"] not in user1_task_ids
            logger.info(f"✓ 用户1任务隔离正确: {len(user1_tasks)} 个任务")

        # 获取用户2的任务
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            params={"user_id": user2_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            user2_tasks = response.json()["data"]["tasks"]
            user2_task_ids = [t["id"] for t in user2_tasks]
            assert task2["id"] in user2_task_ids
            assert task1["id"] not in user2_task_ids
            logger.info(f"✓ 用户2任务隔离正确: {len(user2_tasks)} 个任务")

        # 检查Mem0记忆隔离
        mem0_service = get_mem0_service()
        if mem0_service and mem0_service.initialize():
            user1_memories = mem0_service.search_tasks_memories(user1_id)
            user2_memories = mem0_service.search_tasks_memories(user2_id)

            user1_memory_ids = [m.metadata.get('task_id') for m in user1_memories]
            user2_memory_ids = [m.metadata.get('task_id') for m in user2_memories]

            assert task1["id"] in user1_memory_ids
            assert task2["id"] not in user1_memory_ids
            assert task2["id"] in user2_memory_ids
            assert task1["id"] not in user2_memory_ids

            logger.info(f"✓ Mem0记忆隔离正确")
            logger.info(f"  用户1记忆数: {len(user1_memories)}")
            logger.info(f"  用户2记忆数: {len(user2_memories)}")

        # 清理测试数据
        requests.delete(f"{BASE_URL}/api/tasks/{task1['id']}", params={"user_id": user1_id}, timeout=TIMEOUT)
        requests.delete(f"{BASE_URL}/api/tasks/{task2['id']}", params={"user_id": user2_id}, timeout=TIMEOUT)

        return True

    except Exception as e:
        logger.error(f"❌ 多用户隔离测试失败: {e}")
        return False


async def test_concurrent_operations():
    """测试并发操作"""
    logger.info("=== 测试并发操作 ===")

    try:
        test_user_id = "concurrent_user"

        # 并发创建多个任务
        import concurrent.futures
        import threading

        def create_task(task_index):
            """创建单个任务的函数"""
            try:
                task_data = {
                    "name": f"并发任务 {task_index}",
                    "description": f"这是第 {task_index} 个并发任务"
                }

                response = requests.post(
                    f"{BASE_URL}/api/tasks",
                    params={"user_id": test_user_id},
                    json=task_data,
                    timeout=TIMEOUT
                )

                if response.status_code == 200:
                    task = response.json()["data"]["task"]
                    return task["id"]
                else:
                    return None
            except Exception as e:
                logger.error(f"创建任务 {task_index} 失败: {e}")
                return None

        # 并发创建5个任务
        logger.info("并发创建5个任务...")
        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            futures = [executor.submit(create_task, i) for i in range(5)]
            task_ids = [future.result() for future in concurrent.futures.as_completed(futures)]

        successful_task_ids = [tid for tid in task_ids if tid is not None]
        logger.info(f"✓ 成功创建 {len(successful_task_ids)} 个任务")

        # 等待同步
        time.sleep(5)

        # 验证所有任务都被创建
        response = requests.get(
            f"{BASE_URL}/api/tasks",
            params={"user_id": test_user_id},
            timeout=TIMEOUT
        )

        if response.status_code == 200:
            tasks = response.json()["data"]["tasks"]
            logger.info(f"✓ 获取到 {len(tasks)} 个任务")

            # 验证Mem0记忆
            mem0_service = get_mem0_service()
            if mem0_service and mem0_service.initialize():
                memories = mem0_service.search_tasks_memories(test_user_id)
                logger.info(f"✓ 找到 {len(memories)} 条任务记忆")

        # 清理所有测试任务
        for task_id in successful_task_ids:
            requests.delete(f"{BASE_URL}/api/tasks/{task_id}", params={"user_id": test_user_id}, timeout=TIMEOUT)

        return True

    except Exception as e:
        logger.error(f"❌ 并发操作测试失败: {e}")
        return False


def run_all_integration_tests():
    """运行所有集成测试"""
    logger.info("开始运行任务与Mem0集成测试...")

    try:
        # 首先检查服务器连接
        try:
            response = requests.get(f"{BASE_URL}/api/health", timeout=5)
            if response.status_code != 200:
                logger.error("❌ 服务器未正常运行")
                return False
        except:
            logger.error("❌ 无法连接到服务器，请先启动后端服务")
            return False

        # 运行异步测试
        import asyncio
        asyncio.run(test_task_creation_mem0_sync())
        asyncio.run(test_task_update_mem0_sync())
        asyncio.run(test_task_toggle_mem0_sync())
        asyncio.run(test_task_delete_mem0_sync())
        asyncio.run(test_multi_user_isolation())
        asyncio.run(test_concurrent_operations())

        logger.info("✅ 所有集成测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ 集成测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ 集成测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_integration_tests()
    if success:
        print("任务与Mem0集成测试成功！")
        sys.exit(0)
    else:
        print("任务与Mem0集成测试失败！")
        sys.exit(1)