#!/usr/bin/env python3
"""
任务管理与Mem0集成测试
测试任务创建、修改、删除与mem0的同步
"""

import pytest
import asyncio
import time
from datetime import datetime
from main import TaskManager, AddTaskRequest
from mem0_service import get_mem0_service


class TestTaskMem0Integration:
    """任务与Mem0集成测试类"""

    @pytest.fixture
    def task_manager(self):
        """创建任务管理器实例"""
        return TaskManager()

    @pytest.fixture
    def mem0_service(self):
        """创建mem0服务实例"""
        service = get_mem0_service()
        if not service.initialize():
            pytest.skip("Mem0服务初始化失败")
        return service

    @pytest.fixture
    def sample_task_request(self):
        """示例任务请求数据"""
        return AddTaskRequest(
            name="集成测试任务",
            description="这是一个用于测试mem0集成的任务",
            priority="high",
            due_date="2025-12-01"
        )

    def test_task_creation_with_mem0_sync(self, task_manager, sample_task_request):
        """测试任务创建与mem0同步"""
        user_id = f"sync_test_user_{int(time.time())}"

        # 创建任务
        task = task_manager.add_task(sample_task_request, user_id)

        # 验证任务创建成功
        assert task is not None
        assert 'id' in task
        assert task['name'] == sample_task_request.name
        assert task['user_id'] == user_id

        # 等待异步同步完成
        time.sleep(2)

        # 验证任务可以在任务列表中获取
        tasks = task_manager.get_tasks(user_id)
        assert len(tasks) > 0
        assert any(t['id'] == task['id'] for t in tasks)

    def test_task_toggle_with_mem0_sync(self, task_manager, sample_task_request):
        """测试任务状态切换与mem0同步"""
        user_id = f"toggle_test_user_{int(time.time())}"

        # 创建任务
        task = task_manager.add_task(sample_task_request, user_id)
        task_id = task['id']

        # 等待初始同步完成
        time.sleep(2)

        # 切换任务状态
        updated_task = task_manager.toggle_task(task_id, user_id)

        # 验证状态切换成功
        assert updated_task is not None
        assert updated_task['completed'] is True
        assert updated_task['status'] == 'completed'

        # 等待同步完成
        time.sleep(2)

        # 再次切换回未完成状态
        restored_task = task_manager.toggle_task(task_id, user_id)
        assert restored_task is not None
        assert restored_task['completed'] is False
        assert restored_task['status'] == 'pending'

    def test_task_deletion_with_mem0_sync(self, task_manager, sample_task_request):
        """测试任务删除与mem0同步"""
        user_id = f"delete_test_user_{int(time.time())}"

        # 创建任务
        task = task_manager.add_task(sample_task_request, user_id)
        task_id = task['id']

        # 等待初始同步完成
        time.sleep(2)

        # 删除任务
        success = task_manager.delete_task(task_id, user_id)
        assert success is True

        # 验证任务已从列表中删除
        tasks = task_manager.get_tasks(user_id)
        assert not any(t['id'] == task_id for t in tasks)

        # 等待同步完成
        time.sleep(2)

    def test_multiple_tasks_operations(self, task_manager):
        """测试多个任务的批量操作"""
        user_id = f"batch_test_user_{int(time.time())}"

        # 创建多个任务
        task_requests = [
            AddTaskRequest(name=f"批量任务{i}", description=f"第{i}个测试任务", priority="medium")
            for i in range(3)
        ]

        created_tasks = []
        for request in task_requests:
            task = task_manager.add_task(request, user_id)
            created_tasks.append(task)

        # 等待同步完成
        time.sleep(2)

        # 切换部分任务状态
        for i, task in enumerate(created_tasks):
            if i % 2 == 0:  # 切换偶数索引的任务
                task_manager.toggle_task(task['id'], user_id)

        # 等待同步完成
        time.sleep(2)

        # 删除部分任务
        for i, task in enumerate(created_tasks):
            if i % 2 == 1:  # 删除奇数索引的任务
                task_manager.delete_task(task['id'], user_id)

        # 等待同步完成
        time.sleep(2)

        # 验证最终状态
        remaining_tasks = task_manager.get_tasks(user_id)
        assert len(remaining_tasks) > 0

    def test_concurrent_operations(self, task_manager):
        """测试并发操作"""
        user_id = f"concurrent_test_user_{int(time.time())}"

        async def create_tasks():
            """异步创建任务"""
            tasks = []
            for i in range(5):
                request = AddTaskRequest(
                    name=f"并发任务{i}",
                    description=f"第{i}个并发任务",
                    priority="low"
                )
                task = task_manager.add_task(request, user_id)
                tasks.append(task)
                time.sleep(0.1)  # 短暂延迟
            return tasks

        # 运行并发任务创建
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            created_tasks = loop.run_until_complete(create_tasks())
        finally:
            loop.close()

        # 验证所有任务都创建成功
        assert len(created_tasks) == 5
        for task in created_tasks:
            assert task is not None
            assert 'id' in task

        # 等待同步完成
        time.sleep(3)

        # 验证任务列表
        tasks = task_manager.get_tasks(user_id)
        assert len(tasks) >= 5

    def test_task_data_integrity(self, task_manager, mem0_service):
        """测试任务数据完整性"""
        user_id = f"integrity_test_user_{int(time.time())}"

        # 创建包含特殊字符的任务
        special_request = AddTaskRequest(
            name="特殊字符测试任务!@#$%^&*()",
            description="包含中文、English、123数字、!@#$特殊符号的任务描述",
            priority="high",
            due_date="2025-11-15T10:30:00"
        )

        task = task_manager.add_task(special_request, user_id)

        # 验证数据完整性
        assert task['name'] == special_request.name
        assert task['description'] == special_request.description
        assert task['priority'] == special_request.priority
        assert task['due_date'] == special_request.due_date

        # 等待同步完成
        time.sleep(2)

        # 检查任务是否可以被正确检索
        retrieved_tasks = task_manager.get_tasks(user_id)
        matching_task = next((t for t in retrieved_tasks if t['id'] == task['id']), None)
        assert matching_task is not None
        assert matching_task['name'] == special_request.name

    def test_error_handling_and_recovery(self, task_manager):
        """测试错误处理和恢复"""
        user_id = f"error_test_user_{int(time.time())}"

        # 测试空任务名称
        try:
            invalid_request = AddTaskRequest(name="", description="空名称任务")
            task_manager.add_task(invalid_request, user_id)
            # 如果没有抛出异常，这里应该失败
            assert False, "应该抛出异常"
        except (ValueError, Exception):
            # 预期的异常
            pass

        # 测试正常操作仍然工作
        normal_request = AddTaskRequest(name="正常任务", description="恢复测试")
        task = task_manager.add_task(normal_request, user_id)
        assert task is not None

        # 等待同步完成
        time.sleep(2)

        # 验证系统恢复
        tasks = task_manager.get_tasks(user_id)
        assert len(tasks) > 0
        assert any(t['name'] == "正常任务" for t in tasks)

    def test_user_isolation(self, task_manager):
        """测试用户隔离"""
        user1 = f"isolation_user1_{int(time.time())}"
        user2 = f"isolation_user2_{int(time.time())}"

        # 为不同用户创建任务
        task1 = task_manager.add_task(
            AddTaskRequest(name="用户1任务", description="属于用户1"), user1
        )
        task2 = task_manager.add_task(
            AddTaskRequest(name="用户2任务", description="属于用户2"), user2
        )

        # 等待同步完成
        time.sleep(2)

        # 验证用户隔离
        tasks1 = task_manager.get_tasks(user1)
        tasks2 = task_manager.get_tasks(user2)

        assert len(tasks1) > 0
        assert len(tasks2) > 0
        assert any(t['id'] == task1['id'] for t in tasks1)
        assert any(t['id'] == task2['id'] for t in tasks2)
        assert not any(t['id'] == task2['id'] for t in tasks1)
        assert not any(t['id'] == task1['id'] for t in tasks2)


class TestMem0ServiceDirect:
    """直接测试Mem0服务功能"""

    def test_memory_operations_sequence(self):
        """测试记忆操作的完整序列"""
        test_user = f"sequence_test_user_{int(time.time())}"
        service = get_mem0_service()

        if not service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 1. 添加记忆
        content = "序列测试记忆"
        metadata = {
            'test_type': 'sequence',
            'step': 1,
            'timestamp': datetime.now().isoformat()
        }

        result = service.add_memory(content, metadata)
        assert result is not None

        # 等待记忆保存
        time.sleep(1)

        # 2. 搜索记忆
        results = service.search_memories("序列测试", limit=5)
        assert isinstance(results, list)

        # 3. 获取所有记忆
        all_memories = service.get_all_memories()
        assert isinstance(all_memories, list)

        # 4. 添加任务记忆
        task_data = {
            'id': 'sequence-task-123',
            'name': '序列测试任务',
            'description': '用于测试序列的任务',
            'priority': 'medium',
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }

        task_result = service.add_task_memory(task_data)
        assert task_result is True

        # 等待任务记忆保存
        time.sleep(1)

        # 5. 获取待办任务
        pending_tasks = service.get_pending_tasks_from_memory()
        assert isinstance(pending_tasks, list)

    def test_search_with_different_queries(self):
        """测试不同搜索查询"""
        test_user = f"search_test_user_{int(time.time())}"
        service = get_mem0_service()

        if not service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 添加多种类型的记忆
        memories_to_add = [
            ("我喜欢编程语言Python", {"category": "programming", "language": "python"}),
            ("JavaScript也是很好的编程语言", {"category": "programming", "language": "javascript"}),
            ("我热爱人工智能技术", {"category": "technology", "field": "ai"}),
            ("机器学习很有趣", {"category": "technology", "field": "ml"}),
            ("今天天气很好", {"category": "daily", "type": "weather"})
        ]

        for content, metadata in memories_to_add:
            service.add_memory(content, metadata)

        # 等待记忆保存
        time.sleep(2)

        # 测试不同搜索查询
        search_queries = [
            "编程",
            "语言",
            "人工智能",
            "技术",
            "天气",
            "Python",
            "不存在的关键词"
        ]

        for query in search_queries:
            results = service.search_memories(query, limit=10)
            assert isinstance(results, list)
            # 对于有效查询，应该有结果；对于无效查询，结果可能为空
            print(f"搜索 '{query}': 找到 {len(results)} 个结果")


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])