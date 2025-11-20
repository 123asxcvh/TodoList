#!/usr/bin/env python3
"""
任务管理器测试
"""

import pytest
import asyncio
import tempfile
import os
from unittest.mock import AsyncMock, patch
from task_manager import Task, AsyncTaskManager, TaskManager


class TestAsyncTaskManager:
    """异步任务管理器测试类"""

    @pytest.fixture
    async def task_manager(self):
        """创建测试用的任务管理器"""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
            f.write('[]')
            temp_file = f.name

        manager = AsyncTaskManager(tasks_file=temp_file)
        try:
            yield manager
        finally:
            os.unlink(temp_file)

    @pytest.mark.asyncio
    async def test_add_task(self, task_manager):
        """测试添加任务"""
        task = await task_manager.add_task(
            name="测试任务",
            description="测试描述",
            priority="high",
            user_id="test_user"
        )

        assert task.id.startswith("task-")
        assert task.name == "测试任务"
        assert task.description == "测试描述"
        assert task.priority == "high"
        assert task.user_id == "test_user"
        assert task.completed is False

    @pytest.mark.asyncio
    async def test_get_tasks(self, task_manager):
        """测试获取任务"""
        # 添加测试任务
        await task_manager.add_task("任务1", user_id="user1")
        await task_manager.add_task("任务2", user_id="user1")
        await task_manager.add_task("任务3", user_id="user2")

        # 获取user1的任务
        user1_tasks = await task_manager.get_tasks("user1")
        assert len(user1_tasks) == 2
        assert all(task.user_id == "user1" for task in user1_tasks)

        # 获取user2的任务
        user2_tasks = await task_manager.get_tasks("user2")
        assert len(user2_tasks) == 1

    @pytest.mark.asyncio
    async def test_toggle_task(self, task_manager):
        """测试切换任务状态"""
        # 添加任务
        task = await task_manager.add_task("测试任务", user_id="test_user")
        assert task.completed is False

        # 切换任务状态
        updated_task = await task_manager.toggle_task(task.id, "test_user")
        assert updated_task is not None
        assert updated_task.completed is True
        assert updated_task.status == "completed"
        assert updated_task.completed_at is not None

        # 再次切换
        updated_task = await task_manager.toggle_task(task.id, "test_user")
        assert updated_task.completed is False
        assert updated_task.status == "pending"
        assert updated_task.completed_at is None

    @pytest.mark.asyncio
    async def test_update_task(self, task_manager):
        """测试更新任务"""
        # 添加任务
        task = await task_manager.add_task("原始任务", user_id="test_user")

        # 更新任务
        updated_task = await task_manager.update_task(
            task.id,
            user_id="test_user",
            name="更新后的任务",
            description="更新后的描述",
            priority="low"
        )

        assert updated_task is not None
        assert updated_task.name == "更新后的任务"
        assert updated_task.description == "更新后的描述"
        assert updated_task.priority == "low"

    @pytest.mark.asyncio
    async def test_delete_task(self, task_manager):
        """测试删除任务"""
        # 添加任务
        task = await task_manager.add_task("待删除任务", user_id="test_user")
        assert len(await task_manager.get_tasks("test_user")) == 1

        # 删除任务
        success = await task_manager.delete_task(task.id, "test_user")
        assert success is True
        assert len(await task_manager.get_tasks("test_user")) == 0

    @pytest.mark.asyncio
    async def test_search_tasks(self, task_manager):
        """测试搜索任务"""
        # 添加测试任务
        await task_manager.add_task("Python编程", "学习Python语言", user_id="test_user")
        await task_manager.add_task("JavaScript编程", "学习JS框架", user_id="test_user")
        await task_manager.add_task("数据库设计", user_id="test_user")

        # 搜索"编程"
        results = await task_manager.search_tasks("编程", "test_user")
        assert len(results) == 2

        # 搜索"数据库"
        results = await task_manager.search_tasks("数据库", "test_user")
        assert len(results) == 1

    @pytest.mark.asyncio
    async def test_get_statistics(self, task_manager):
        """测试获取统计信息"""
        # 添加不同优先级的任务
        await task_manager.add_task("高优先级任务", priority="high", user_id="test_user")
        await task_manager.add_task("中优先级任务", priority="medium", user_id="test_user")
        await task_manager.add_task("低优先级任务", priority="low", user_id="test_user")

        stats = await task_manager.get_task_statistics("test_user")
        assert stats["total"] == 3
        assert stats["high_priority"] == 1
        assert stats["medium_priority"] == 1
        assert stats["low_priority"] == 1

    @pytest.mark.asyncio
    async def test_invalid_user_id(self, task_manager):
        """测试无效用户ID处理"""
        invalid_user_id = "user<script>alert('xss')</script>"

        # 应该被清理
        task = await task_manager.add_task("测试任务", user_id=invalid_user_id)
        assert "<script>" not in task.user_id

    @pytest.mark.asyncio
    async def test_concurrent_operations(self, task_manager):
        """测试并发操作"""
        # 并发添加任务
        tasks = []
        for i in range(10):
            task = task_manager.add_task(f"任务{i}", user_id="concurrent_user")
            tasks.append(task)

        results = await asyncio.gather(*tasks)
        assert len(results) == 10

        # 验证所有任务都被正确保存
        all_tasks = await task_manager.get_tasks("concurrent_user")
        assert len(all_tasks) == 10


class TestTaskManager:
    """同步任务管理器测试类"""

    @pytest.fixture
    def sync_task_manager(self):
        """创建同步任务管理器"""
        return TaskManager()

    def test_sync_add_task(self, sync_task_manager):
        """测试同步添加任务"""
        from pydantic import BaseModel

        class MockRequest(BaseModel):
            name: str
            description: str = ""
            priority: str = "medium"

        request = MockRequest(
            name="同步测试任务",
            description="测试描述",
            priority="high"
        )

        result = sync_task_manager.add_task(request, "test_user")
        assert isinstance(result, dict)
        assert result["name"] == "同步测试任务"
        assert result["priority"] == "high"

    def test_sync_get_tasks(self, sync_task_manager):
        """测试同步获取任务"""
        # 模拟返回空任务列表
        with patch.object(sync_task_manager.async_manager, 'get_tasks', return_value=[]):
            result = sync_task_manager.get_tasks("test_user")
            assert isinstance(result, list)


class TestTaskModel:
    """任务数据模型测试"""

    def test_task_creation(self):
        """测试任务创建"""
        task = Task(
            id="task-1",
            name="测试任务",
            created_at="2023-01-01T00:00:00",
            updated_at="2023-01-01T00:00:00"
        )

        assert task.id == "task-1"
        assert task.name == "测试任务"
        assert task.description == ""
        assert task.priority == "medium"
        assert task.completed is False

    def test_task_to_dict(self):
        """测试任务转字典"""
        task = Task(
            id="task-1",
            name="测试任务",
            created_at="2023-01-01T00:00:00",
            updated_at="2023-01-01T00:00:00"
        )

        task_dict = task.to_dict()
        assert isinstance(task_dict, dict)
        assert task_dict["id"] == "task-1"
        assert task_dict["name"] == "测试任务"

    def test_task_from_dict(self):
        """测试从字典创建任务"""
        task_data = {
            "id": "task-1",
            "name": "测试任务",
            "description": "测试描述",
            "priority": "high",
            "created_at": "2023-01-01T00:00:00",
            "updated_at": "2023-01-01T00:00:00"
        }

        task = Task.from_dict(task_data)
        assert task.id == "task-1"
        assert task.name == "测试任务"
        assert task.description == "测试描述"
        assert task.priority == "high"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])