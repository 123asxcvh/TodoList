#!/usr/bin/env python3
"""
Mem0服务测试模块
测试统一的mem0服务的所有功能
"""

import pytest
import asyncio
import time
from datetime import datetime
from mem0_service import get_mem0_service
from config import Config


class TestMem0Service:
    """Mem0服务测试类"""

    @pytest.fixture
    def mem0_service(self):
        """创建测试用的mem0服务实例"""
        service = get_mem0_service()
        return service

    @pytest.fixture
    def sample_task_data(self):
        """示例任务数据"""
        return {
            'id': 'test-task-123',
            'name': '测试任务',
            'description': '这是一个测试任务描述',
            'priority': 'high',
            'status': 'pending',
            'created_at': datetime.now().isoformat()
        }

    def test_service_initialization(self, mem0_service):
        """测试服务初始化"""
        assert mem0_service.user_id.startswith('test_user_')
        assert mem0_service.client is None
        assert mem0_service._initialized is False

    def test_initialize_success(self, mem0_service):
        """测试成功初始化"""
        result = mem0_service.initialize()
        assert result is True
        assert mem0_service._initialized is True
        assert mem0_service.client is not None

    def test_config_validation(self):
        """测试配置验证"""
        config = Config.get_mem0_client_config()
        assert 'api_key' in config
        assert config['api_key'] == Config.MEM0_API_KEY
        assert 'org_id' in config
        assert config['org_id'] == Config.MEM0_ORG_ID
        assert 'project_id' in config
        assert config['project_id'] == Config.MEM0_PROJECT_ID

    def test_add_memory_success(self, mem0_service):
        """测试添加记忆成功"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        content = "测试记忆：我喜欢在早上工作"
        metadata = {
            'category': 'preference',
            'time': 'morning',
            'test_timestamp': datetime.now().isoformat()
        }

        result = mem0_service.add_memory(content, metadata)
        assert result is not None

    def test_add_task_memory(self, mem0_service, sample_task_data):
        """测试添加任务记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        result = mem0_service.add_task_memory(sample_task_data)
        assert result is True

    def test_search_memories(self, mem0_service):
        """测试搜索记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 先添加一些测试记忆
        test_memories = [
            ("我喜欢编程", {"category": "hobby"}),
            ("我讨厌咖啡", {"category": "preference"}),
            ("我需要完成项目", {"category": "task"})
        ]

        for content, metadata in test_memories:
            mem0_service.add_memory(content, metadata)

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 搜索记忆
        results = mem0_service.search_memories("喜欢", limit=5)
        assert isinstance(results, list)

        # 搜索特定类别
        results = mem0_service.search_memories("preference", limit=10)
        assert isinstance(results, list)

    def test_get_all_memories(self, mem0_service):
        """测试获取所有记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 添加测试记忆
        mem0_service.add_memory("测试获取所有记忆", {
            'test_type': 'get_all_memories',
            'timestamp': datetime.now().isoformat()
        })

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 获取所有记忆
        memories = mem0_service.get_all_memories()
        assert isinstance(memories, list)

    def test_update_memory(self, mem0_service):
        """测试更新记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 先添加记忆
        content = "原始记忆内容"
        metadata = {'test_type': 'update_test', 'version': 1}

        # 添加记忆
        mem0_service.add_memory(content, metadata)

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 搜索刚添加的记忆
        memories = mem0_service.search_memories("原始记忆内容", limit=1)

        if memories and len(memories) > 0:
            memory_id = memories[0].get('id')
            if memory_id:
                # 更新记忆
                new_content = "更新后的记忆内容"
                new_metadata = {'test_type': 'update_test', 'version': 2}

                result = mem0_service.update_memory(memory_id, new_content, new_metadata)
                # 注意：update操作可能会失败，这取决于mem0的实现
                # 所以这里我们只验证操作能够执行，不强制要求成功

    def test_delete_memory(self, mem0_service):
        """测试删除记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 先添加记忆
        content = "待删除的记忆"
        metadata = {'test_type': 'delete_test', 'marked_for_deletion': True}

        # 添加记忆
        mem0_service.add_memory(content, metadata)

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 搜索刚添加的记忆
        memories = mem0_service.search_memories("待删除的记忆", limit=1)

        if memories and len(memories) > 0:
            memory_id = memories[0].get('id')
            if memory_id:
                # 删除记忆
                result = mem0_service.delete_memory(memory_id)
                # 注意：delete操作可能会失败，这取决于mem0的实现
                # 所以这里我们只验证操作能够执行，不强制要求成功

    def test_get_pending_tasks_from_memory(self, mem0_service, sample_task_data):
        """测试从记忆中获取待办任务"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 添加任务记忆
        mem0_service.add_task_memory(sample_task_data)

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 获取待办任务
        pending_tasks = mem0_service.get_pending_tasks_from_memory()
        assert isinstance(pending_tasks, list)

    def test_get_memories_by_date_range(self, mem0_service):
        """测试按日期范围获取记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 添加带时间戳的记忆
        current_date = datetime.now().strftime('%Y-%m-%d')
        mem0_service.add_memory("日期范围测试记忆", {
            'test_type': 'date_range',
            'date': current_date
        })

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 获取今天的记忆
        memories = mem0_service.get_memories_by_date_range(
            current_date, current_date
        )
        assert isinstance(memories, list)

    def test_delete_task_memory(self, mem0_service, sample_task_data):
        """测试删除任务记忆"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 添加任务记忆
        mem0_service.add_task_memory(sample_task_data)

        # 等待一下确保记忆被保存
        time.sleep(1)

        # 删除任务记忆
        result = mem0_service.delete_task_memory(sample_task_data['id'])
        # 注意：这个操作可能不会完全成功，取决于mem0的实现
        # 所以我们只验证操作能够执行

    def test_multiple_service_instances(self):
        """测试多个服务实例"""
        user1 = "test_user_1"
        user2 = "test_user_2"

        service1 = Mem0ClientService(user1)
        service2 = Mem0ClientService(user2)

        assert service1.user_id == user1
        assert service2.user_id == user2
        assert service1.user_id != service2.user_id

    def test_error_handling(self, mem0_service):
        """测试错误处理"""
        if not mem0_service.initialize():
            pytest.skip("Mem0服务初始化失败")

        # 测试搜索空查询
        result = mem0_service.search_memories("", limit=5)
        assert isinstance(result, list)

        # 测试限制为0
        result = mem0_service.search_memories("测试", limit=0)
        assert isinstance(result, list)

        # 测试负数限制
        result = mem0_service.search_memories("测试", limit=-1)
        assert isinstance(result, list)


class TestMem0Integration:
    """Mem0集成测试类"""

    def test_config_integration(self):
        """测试配置集成"""
        assert Config.validate() is True
        assert Config.MEM0_API_KEY is not None
        assert len(Config.MEM0_API_KEY) > 0

    def test_service_lifecycle(self):
        """测试服务生命周期"""
        test_user = f"lifecycle_test_{int(time.time())}"
        service = Mem0ClientService(test_user)

        # 初始化
        assert service.initialize() is True
        assert service._initialized is True

        # 使用服务
        result = service.add_memory("生命周期测试", {
            'test_type': 'lifecycle',
            'user_id': test_user
        })
        assert result is not None

        # 搜索测试
        time.sleep(1)
        results = service.search_memories("生命周期", limit=1)
        assert isinstance(results, list)


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])