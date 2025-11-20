#!/usr/bin/env python3
"""
任务管理器功能测试
"""

import sys
import os
import logging
import asyncio
import json
import tempfile
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from task_manager import AsyncTaskManager, Task
from config import Config

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_async_task_manager():
    """测试异步任务管理器"""
    logger.info("=== 测试异步任务管理器 ===")

    # 创建临时任务文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    try:
        manager = AsyncTaskManager(temp_file)
        test_user_id = "test_user_async"

        # 测试添加任务
        logger.info("测试添加任务...")
        task = await manager.add_task(
            name="测试任务",
            description="这是一个测试任务",
            priority="high",
            user_id=test_user_id
        )

        assert isinstance(task, Task)
        assert task.name == "测试任务"
        assert task.description == "这是一个测试任务"
        assert task.priority == "high"
        assert task.user_id == test_user_id
        assert task.completed is False
        assert task.status == "pending"
        logger.info(f"✓ 任务创建成功: {task.id}")

        # 测试获取任务
        logger.info("测试获取任务...")
        tasks = await manager.get_tasks(test_user_id)
        assert len(tasks) == 1
        assert tasks[0].id == task.id
        logger.info(f"✓ 获取任务成功: {len(tasks)} 个任务")

        # 测试根据ID获取任务
        logger.info("测试根据ID获取任务...")
        found_task = await manager.get_task_by_id(task.id, test_user_id)
        assert found_task is not None
        assert found_task.id == task.id
        logger.info(f"✓ 根据ID获取任务成功: {found_task.name}")

        # 测试切换任务状态
        logger.info("测试切换任务状态...")
        toggled_task = await manager.toggle_task(task.id, test_user_id)
        assert toggled_task is not None
        assert toggled_task.completed is True
        assert toggled_task.status == "completed"
        logger.info(f"✓ 任务状态切换成功: {toggled_task.status}")

        # 测试更新任务
        logger.info("测试更新任务...")
        updated_task = await manager.update_task(
            task.id,
            test_user_id,
            name="更新后的任务",
            description="更新后的描述",
            priority="medium"
        )
        assert updated_task is not None
        assert updated_task.name == "更新后的任务"
        assert updated_task.description == "更新后的描述"
        assert updated_task.priority == "medium"
        logger.info(f"✓ 任务更新成功: {updated_task.name}")

        # 测试搜索任务
        logger.info("测试搜索任务...")
        search_results = await manager.search_tasks("更新", test_user_id)
        assert len(search_results) == 1
        assert search_results[0].id == task.id
        logger.info(f"✓ 任务搜索成功: {len(search_results)} 个结果")

        # 测试获取统计信息
        logger.info("测试获取统计信息...")
        stats = await manager.get_task_statistics(test_user_id)
        assert isinstance(stats, dict)
        assert "total" in stats
        assert "completed" in stats
        assert "pending" in stats
        assert stats["total"] == 1
        logger.info(f"✓ 统计信息: {stats}")

        # 测试删除任务
        logger.info("测试删除任务...")
        deleted = await manager.delete_task(task.id, test_user_id)
        assert deleted is True

        # 验证任务已删除
        tasks_after_delete = await manager.get_tasks(test_user_id)
        assert len(tasks_after_delete) == 0
        logger.info("✓ 任务删除成功")

        return True

    finally:
        # 清理临时文件
        try:
            os.unlink(temp_file)
        except:
            pass


def test_sync_task_manager():
    """测试同步任务管理器"""
    logger.info("=== 测试同步任务管理器 ===")

    from task_manager import TaskManager

    # 创建临时任务文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    try:
        manager = TaskManager()
        manager.async_manager.tasks_file = temp_file
        test_user_id = "test_user_sync"

        # 测试添加任务
        logger.info("测试添加任务...")
        from pydantic import BaseModel

        class TaskRequest(BaseModel):
            name: str = "测试任务"
            description: str = "这是一个测试任务"
            priority: str = "high"
            due_date: str = None

        request = TaskRequest()
        task_dict = manager.add_task(request, test_user_id)

        assert isinstance(task_dict, dict)
        assert task_dict["name"] == "测试任务"
        assert task_dict["user_id"] == test_user_id
        logger.info(f"✓ 同步添加任务成功: {task_dict['id']}")

        # 测试获取任务
        logger.info("测试获取任务...")
        tasks = manager.get_tasks(test_user_id)
        assert len(tasks) == 1
        assert tasks[0]["id"] == task_dict["id"]
        logger.info(f"✓ 同步获取任务成功: {len(tasks)} 个任务")

        # 测试切换任务状态
        logger.info("测试切换任务状态...")
        task_id = task_dict["id"]
        toggled_task = manager.toggle_task(task_id, test_user_id)
        assert toggled_task is not None
        assert toggled_task["completed"] is True
        logger.info(f"✓ 同步任务状态切换成功: {toggled_task['status']}")

        # 测试更新任务
        logger.info("测试更新任务...")
        updated_task = manager.update_task(task_id, test_user_id, name="更新后的任务")
        assert updated_task is not None
        assert updated_task["name"] == "更新后的任务"
        logger.info(f"✓ 同步任务更新成功: {updated_task['name']}")

        # 测试删除任务
        logger.info("测试删除任务...")
        deleted = manager.delete_task(task_id, test_user_id)
        assert deleted is True
        logger.info("✓ 同步任务删除成功")

        return True

    finally:
        # 清理临时文件
        try:
            os.unlink(temp_file)
        except:
            pass


def test_task_data_model():
    """测试任务数据模型"""
    logger.info("=== 测试任务数据模型 ===")

    # 创建任务实例
    task = Task(
        id="task-123",
        name="测试任务",
        description="任务描述",
        priority="high",
        status="pending",
        completed=False,
        user_id="test_user",
        created_at="2025-11-16T10:00:00",
        updated_at="2025-11-16T10:00:00"
    )

    # 测试转换为字典
    task_dict = task.to_dict()
    assert isinstance(task_dict, dict)
    assert task_dict["id"] == "task-123"
    assert task_dict["name"] == "测试任务"
    assert task_dict["completed"] is False
    logger.info("✓ 任务转字典功能正常")

    # 测试从字典创建任务
    new_task = Task.from_dict(task_dict)
    assert new_task.id == task.id
    assert new_task.name == task.name
    assert new_task.completed == task.completed
    logger.info("✓ 从字典创建任务功能正常")

    # 测试数据类属性
    assert hasattr(task, '__post_init__') == False  # 确保没有初始化后处理
    logger.info("✓ 任务数据模型测试通过")


def test_task_validation():
    """测试任务验证"""
    logger.info("=== 测试任务验证 ===")

    # 测试有效任务数据
    valid_tasks = [
        {
            "name": "有效任务",
            "description": "这是一个有效的任务",
            "priority": "low",
            "status": "pending"
        },
        {
            "name": "另一个有效任务",
            "priority": "medium",
            "status": "in_progress"
        }
    ]

    for task_data in valid_tasks:
        task = Task.from_dict({
            "id": "test-id",
            "created_at": "2025-11-16T10:00:00",
            "updated_at": "2025-11-16T10:00:00",
            "user_id": "test_user",
            "completed": False,
            **task_data
        })
        logger.info(f"✓ 有效任务数据: {task.name}")

    # 测试默认值
    task_with_defaults = Task(
        id="test-id",
        name="默认任务",
        created_at="2025-11-16T10:00:00",
        updated_at="2025-11-16T10:00:00",
        user_id="test_user"
    )

    assert task_with_defaults.description == ""
    assert task_with_defaults.priority == "medium"
    assert task_with_defaults.status == "pending"
    assert task_with_defaults.completed is False
    logger.info("✓ 默认值设置正确")

    return True


def test_task_persistence():
    """测试任务持久化"""
    logger.info("=== 测试任务持久化 ===")

    # 创建临时任务文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    try:
        manager1 = AsyncTaskManager(temp_file)
        test_user_id = "test_user_persistence"

        # 添加任务
        task = await manager1.add_task(
            name="持久化测试任务",
            description="测试任务持久化功能",
            user_id=test_user_id
        )

        logger.info(f"✓ 任务已保存: {task.id}")

        # 创建新的管理器实例
        manager2 = AsyncTaskManager(temp_file)

        # 加载任务
        loaded_tasks = await manager2.get_tasks(test_user_id)
        assert len(loaded_tasks) == 1
        assert loaded_tasks[0].id == task.id
        assert loaded_tasks[0].name == "持久化测试任务"
        logger.info("✓ 任务持久化加载成功")

        return True

    finally:
        # 清理临时文件
        try:
            os.unlink(temp_file)
        except:
            pass


async def test_task_filters():
    """测试任务过滤"""
    logger.info("=== 测试任务过滤 ===")

    # 创建临时任务文件
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        temp_file = f.name

    try:
        manager = AsyncTaskManager(temp_file)
        test_user_id = "test_user_filters"

        # 添加多个任务
        tasks_data = [
            {"name": "高优先级任务", "priority": "high", "status": "pending"},
            {"name": "中优先级任务", "priority": "medium", "status": "in_progress"},
            {"name": "低优先级任务", "priority": "low", "status": "completed"},
            {"name": "另一个高优先级任务", "priority": "high", "status": "completed"}
        ]

        for task_data in tasks_data:
            await manager.add_task(user_id=test_user_id, **task_data)

        # 测试按优先级过滤
        high_priority_tasks = await manager.get_tasks(test_user_id, priority="high")
        assert len(high_priority_tasks) == 2
        logger.info(f"✓ 高优先级任务过滤: {len(high_priority_tasks)} 个")

        # 测试按状态过滤
        completed_tasks = await manager.get_tasks(test_user_id, status="completed")
        assert len(completed_tasks) == 2
        logger.info(f"✓ 已完成任务过滤: {len(completed_tasks)} 个")

        # 测试组合过滤
        high_completed_tasks = await manager.get_tasks(
            test_user_id,
            priority="high",
            status="completed"
        )
        assert len(high_completed_tasks) == 1
        logger.info(f"✓ 组合过滤: {len(high_completed_tasks)} 个")

        # 测试限制数量
        limited_tasks = await manager.get_tasks(test_user_id, limit=2)
        assert len(limited_tasks) == 2
        logger.info(f"✓ 数量限制: {len(limited_tasks)} 个")

        return True

    finally:
        # 清理临时文件
        try:
            os.unlink(temp_file)
        except:
            pass


def run_all_tests():
    """运行所有任务管理器测试"""
    logger.info("开始运行任务管理器模块测试...")

    try:
        # 运行异步测试
        logger.info("运行异步测试...")
        asyncio.run(test_async_task_manager())
        asyncio.run(test_task_persistence())
        asyncio.run(test_task_filters())

        # 运行同步测试
        logger.info("运行同步测试...")
        test_sync_task_manager()
        test_task_data_model()
        test_task_validation()

        logger.info("✅ 所有任务管理器测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ 任务管理器测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ 任务管理器测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("任务管理器模块测试成功！")
        sys.exit(0)
    else:
        print("任务管理器模块测试失败！")
        sys.exit(1)