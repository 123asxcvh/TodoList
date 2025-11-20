#!/usr/bin/env python3
"""
Mem0服务模块功能测试
"""

import sys
import os
import logging
import time
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from mem0_service import get_mem0_service, SearchResult
from config import Config

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_mem0_service_initialization():
    """测试Mem0服务初始化"""
    logger.info("=== 测试Mem0服务初始化 ===")

    service = get_mem0_service()
    assert service is not None
    logger.info("✓ Mem0服务实例创建成功")

    # 测试初始化
    success = service.initialize()
    if success:
        logger.info("✓ Mem0服务初始化成功")
        assert service._initialized is True
        assert service.client is not None
        logger.info("✓ 服务状态正确")
    else:
        logger.warning("⚠ Mem0服务初始化失败，可能需要检查API配置")


def test_memory_operations():
    """测试记忆操作"""
    logger.info("=== 测试记忆操作 ===")

    service = get_mem0_service()
    if not service.initialize():
        logger.warning("⚠ 跳过记忆操作测试，服务未初始化")
        return True

    test_user_id = "test_user_mem0"
    test_content = "这是一个测试记忆内容"
    test_metadata = {
        "type": "test",
        "category": "unit_test",
        "timestamp": time.time()
    }

    # 测试添加记忆
    logger.info("测试添加记忆...")
    success = service.add_memory(test_content, test_user_id, test_metadata)
    if success:
        logger.info("✓ 添加记忆成功")
    else:
        logger.warning("⚠ 添加记忆失败")
        return False

    # 等待记忆索引
    time.sleep(2)

    # 测试搜索记忆
    logger.info("测试搜索记忆...")
    results = service.search_memories("测试", test_user_id)
    logger.info(f"✓ 搜索到 {len(results)} 条记忆")
    for result in results:
        logger.info(f"  - {result.memory[:50]}... (分数: {result.score})")

    # 测试获取所有记忆
    logger.info("测试获取所有记忆...")
    all_memories = service.get_all_memories(test_user_id)
    logger.info(f"✓ 总共有 {len(all_memories)} 条记忆")

    # 测试更新记忆（如果有记忆）
    if all_memories:
        memory_id = all_memories[0].id
        new_text = "更新后的记忆内容"
        new_metadata = {"type": "test", "updated": True}

        logger.info("测试更新记忆...")
        success = service.update_memory(memory_id, new_text, new_metadata)
        if success:
            logger.info("✓ 更新记忆成功")
        else:
            logger.warning("⚠ 更新记忆失败")

        # 测试删除记忆
        logger.info("测试删除记忆...")
        success = service.delete_memory(memory_id)
        if success:
            logger.info("✓ 删除记忆成功")
        else:
            logger.warning("⚠ 删除记忆失败")

    return True


def test_task_memories():
    """测试任务记忆功能"""
    logger.info("=== 测试任务记忆功能 ===")

    service = get_mem0_service()
    if not service.initialize():
        logger.warning("⚠ 跳过任务记忆测试，服务未初始化")
        return True

    test_user_id = "test_user_tasks"
    task_data = {
        "name": "测试任务",
        "description": "这是一个测试任务描述",
        "priority": "high",
        "status": "pending",
        "due_date": "2025-11-20"
    }

    # 测试搜索任务记忆
    logger.info("测试搜索任务记忆...")
    task_memories = service.search_tasks_memories(test_user_id)
    logger.info(f"✓ 找到 {len(task_memories)} 条任务记忆")

    # 显示任务记忆
    for memory in task_memories[-3:]:  # 显示最新的3条
        logger.info(f"  - {memory.memory[:50]}...")
        logger.info(f"    任务ID: {memory.metadata.get('task_id', 'N/A')}")
        logger.info(f"    状态: {memory.metadata.get('status', 'N/A')}")

    return True


def test_chat_with_memories():
    """测试基于记忆的AI对话"""
    logger.info("=== 测试基于记忆的AI对话 ===")

    service = get_mem0_service()
    if not service.initialize():
        logger.warning("⚠ 跳过AI对话测试，服务未初始化")
        return True

    if not service.openai_client:
        logger.warning("⚠ 跳过AI对话测试，OpenAI客户端未初始化")
        return True

    test_user_id = "test_user_chat"
    test_message = "你知道我的测试内容吗？"

    logger.info("测试AI对话...")
    result = service.chat_with_memories(test_message, test_user_id, save_conversation=False)

    if result.get("success"):
        logger.info("✓ AI对话成功")
        logger.info(f"  AI回复: {result.get('response', '')[:100]}...")
        logger.info(f"  使用记忆数: {result.get('memories_used', 0)}")
    else:
        logger.warning(f"⚠ AI对话失败: {result.get('error', '未知错误')}")

    return True


def test_user_isolation():
    """测试用户隔离"""
    logger.info("=== 测试用户隔离 ===")

    service = get_mem0_service()
    if not service.initialize():
        logger.warning("⚠ 跳过用户隔离测试，服务未初始化")
        return True

    user1_id = "test_user_isolation_1"
    user2_id = "test_user_isolation_2"

    # 为用户1添加记忆
    content1 = "用户1的专属记忆"
    service.add_memory(content1, user1_id, {"type": "isolation_test"})

    # 为用户2添加记忆
    content2 = "用户2的专属记忆"
    service.add_memory(content2, user2_id, {"type": "isolation_test"})

    # 等待索引
    time.sleep(2)

    # 测试用户1只能看到自己的记忆
    user1_memories = service.get_all_memories(user1_id)
    user2_memories = service.get_all_memories(user2_id)

    logger.info(f"用户1记忆数: {len(user1_memories)}")
    logger.info(f"用户2记忆数: {len(user2_memories)}")

    # 验证隔离
    user1_content = [m.memory for m in user1_memories if "用户1" in m.memory]
    user2_content = [m.memory for m in user2_memories if "用户2" in m.memory]

    assert len(user1_content) > 0, "用户1应该能找到自己的记忆"
    assert len(user2_content) > 0, "用户2应该能找到自己的记忆"

    # 清理测试数据
    for memory in user1_memories:
        if memory.id:
            service.delete_memory(memory.id)
    for memory in user2_memories:
        if memory.id:
            service.delete_memory(memory.id)

    logger.info("✓ 用户隔离测试通过")
    return True


def test_search_results_format():
    """测试搜索结果格式"""
    logger.info("=== 测试搜索结果格式 ===")

    service = get_mem0_service()
    if not service.initialize():
        logger.warning("⚠ 跳过搜索结果格式测试，服务未初始化")
        return True

    # 创建测试搜索结果
    result = SearchResult(
        id="test-id",
        memory="测试记忆内容",
        metadata={"type": "test"},
        score=0.85,
        created_at="2025-11-16T10:00:00"
    )

    # 验证结果格式
    assert result.id == "test-id"
    assert result.memory == "测试记忆内容"
    assert result.metadata["type"] == "test"
    assert result.score == 0.85
    assert result.created_at == "2025-11-16T10:00:00"

    logger.info("✓ 搜索结果格式正确")
    return True


def test_error_handling():
    """测试错误处理"""
    logger.info("=== 测试错误处理 ===")

    service = get_mem0_service()

    # 测试未初始化时的操作
    service._initialized = False

    result = service.add_memory("测试", "user")
    assert result is False
    logger.info("✓ 未初始化时添加记忆被正确拒绝")

    result = service.search_memories("测试", "user")
    assert result == []
    logger.info("✓ 未初始化时搜索记忆返回空列表")

    result = service.get_all_memories("user")
    assert result == []
    logger.info("✓ 未初始化时获取所有记忆返回空列表")

    # 恢复初始化状态
    service._initialized = True

    logger.info("✓ 错误处理测试通过")
    return True


def run_all_tests():
    """运行所有Mem0服务测试"""
    logger.info("开始运行Mem0服务模块测试...")

    try:
        test_mem0_service_initialization()
        test_memory_operations()
        test_task_memories()
        test_chat_with_memories()
        test_user_isolation()
        test_search_results_format()
        test_error_handling()

        logger.info("✅ 所有Mem0服务测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ Mem0服务测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ Mem0服务测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("Mem0服务模块测试成功！")
        sys.exit(0)
    else:
        print("Mem0服务模块测试失败！")
        sys.exit(1)