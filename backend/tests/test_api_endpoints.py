#!/usr/bin/env python3
"""
API端点测试
测试FastAPI应用的所有端点
"""

import pytest
import json
import time
from fastapi.testclient import TestClient
from main import app


class TestAPIEndpoints:
    """API端点测试类"""

    @pytest.fixture
    def client(self):
        """创建测试客户端"""
        return TestClient(app)

    @pytest.fixture
    def sample_task_data(self):
        """示例任务数据"""
        return {
            "name": "API测试任务",
            "description": "这是一个通过API测试创建的任务",
            "priority": "high",
            "due_date": "2025-12-01"
        }

    def test_root_endpoint(self, client):
        """测试根端点"""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert "data" in data
        assert "message" in data["data"]
        assert "TaskMaster AI Backend is running" in data["data"]["message"]

    def test_health_endpoint(self, client):
        """测试健康检查端点"""
        response = client.get("/api/health")
        assert response.status_code == 200

        data = response.json()
        assert "data" in data
        assert "status" in data["data"]
        assert data["data"]["status"] == "healthy"
        assert "mem0_available" in data["data"]
        assert "tasks_count" in data["data"]

    def test_create_task_endpoint(self, client, sample_task_data):
        """测试创建任务端点"""
        # 测试创建任务
        response = client.post("/api/tasks?user_id=api_test_user", json=sample_task_data)
        assert response.status_code == 200

        data = response.json()
        assert "data" in data
        assert "task" in data["data"]
        assert "message" in data
        assert data["message"] == "任务创建成功"

        task = data["data"]["task"]
        assert task["name"] == sample_task_data["name"]
        assert task["description"] == sample_task_data["description"]
        assert task["priority"] == sample_task_data["priority"]
        assert task["user_id"] == "api_test_user"
        assert "id" in task

    def test_get_tasks_endpoint(self, client):
        """测试获取任务列表端点"""
        # 先创建一些任务
        tasks_to_create = [
            {"name": f"任务{i}", "description": f"第{i}个任务", "priority": "medium"}
            for i in range(3)
        ]

        created_task_ids = []
        for task_data in tasks_to_create:
            response = client.post("/api/tasks?user_id=api_test_user", json=task_data)
            if response.status_code == 200:
                task_id = response.json()["data"]["task"]["id"]
                created_task_ids.append(task_id)

        # 等待任务创建和同步
        time.sleep(1)

        # 获取任务列表
        response = client.get("/api/tasks?user_id=api_test_user")
        assert response.status_code == 200

        data = response.json()
        assert "data" in data
        assert "tasks" in data["data"]
        assert "count" in data["data"]

        tasks = data["data"]["tasks"]
        assert isinstance(tasks, list)
        assert len(tasks) >= len(tasks_to_create)

        # 验证创建的任务都在列表中
        task_ids_in_list = [task["id"] for task in tasks]
        for task_id in created_task_ids:
            assert task_id in task_ids_in_list

    def test_toggle_task_endpoint(self, client, sample_task_data):
        """测试切换任务状态端点"""
        # 先创建任务
        create_response = client.post("/api/tasks?user_id=api_test_user", json=sample_task_data)
        assert create_response.status_code == 200

        task_id = create_response.json()["data"]["task"]["id"]

        # 等待任务创建和同步
        time.sleep(1)

        # 切换任务状态
        toggle_response = client.post(f"/api/tasks/{task_id}/toggle?user_id=api_test_user")
        assert toggle_response.status_code == 200

        data = toggle_response.json()
        assert "data" in data
        assert "task" in data["data"]
        assert "message" in data
        assert data["message"] == "任务状态已更新"

        updated_task = data["data"]["task"]
        assert updated_task["id"] == task_id
        assert updated_task["completed"] is True
        assert updated_task["status"] == "completed"

        # 再次切换回来
        toggle_back_response = client.post(f"/api/tasks/{task_id}/toggle?user_id=api_test_user")
        assert toggle_back_response.status_code == 200

        toggled_back_task = toggle_back_response.json()["data"]["task"]
        assert toggled_back_task["completed"] is False
        assert toggled_back_task["status"] == "pending"

    def test_delete_task_endpoint(self, client, sample_task_data):
        """测试删除任务端点"""
        # 先创建任务
        create_response = client.post("/api/tasks?user_id=api_test_user", json=sample_task_data)
        assert create_response.status_code == 200

        task_id = create_response.json()["data"]["task"]["id"]

        # 等待任务创建和同步
        time.sleep(1)

        # 删除任务
        delete_response = client.delete(f"/api/tasks/{task_id}?user_id=api_test_user")
        assert delete_response.status_code == 200

        data = delete_response.json()
        assert "message" in data
        assert data["message"] == "任务删除成功"

        # 验证任务已被删除
        get_tasks_response = client.get("/api/tasks?user_id=api_test_user")
        tasks = get_tasks_response.json()["data"]["tasks"]
        task_ids = [task["id"] for task in tasks]
        assert task_id not in task_ids

    def test_toggle_nonexistent_task(self, client):
        """测试切换不存在的任务"""
        fake_task_id = "nonexistent-task-id"
        response = client.post(f"/api/tasks/{fake_task_id}/toggle?user_id=api_test_user")
        assert response.status_code == 404

        data = response.json()
        assert "detail" in data
        assert data["detail"] == "任务未找到"

    def test_delete_nonexistent_task(self, client):
        """测试删除不存在的任务"""
        fake_task_id = "nonexistent-task-id"
        response = client.delete(f"/api/tasks/{fake_task_id}?user_id=api_test_user")
        assert response.status_code == 404

        data = response.json()
        assert "detail" in data
        assert data["detail"] == "任务未找到"

    def test_create_task_validation(self, client):
        """测试任务创建验证"""
        # 测试空任务名称
        invalid_task = {
            "name": "",
            "description": "空名称任务",
            "priority": "medium"
        }

        response = client.post("/api/tasks?user_id=api_test_user", json=invalid_task)
        # 应该返回验证错误
        assert response.status_code == 422

        # 测试无效的优先级
        invalid_priority_task = {
            "name": "无效优先级任务",
            "description": "这个任务优先级无效",
            "priority": "invalid_priority"
        }

        response = client.post("/api/tasks?user_id=api_test_user", json=invalid_priority_task)
        assert response.status_code == 422

    def test_ai_generate_schedule_endpoint(self, client):
        """测试AI生成日程端点"""
        schedule_request = {
            "user_id": "api_test_user",
            "query": "工作习惯和偏好"
        }

        response = client.post("/api/ai/generate-schedule", json=schedule_request)
        assert response.status_code == 200

        data = response.json()
        assert "data" in data
        assert "insights" in data["data"]
        assert "markdown_schedule" in data["data"]
        assert "message" in data
        assert data["message"] == "AI日程生成成功"

        # 验证返回的日程内容
        schedule_content = data["data"]["markdown_schedule"]
        assert isinstance(schedule_content, str)
        # 如果有待办任务，应该包含日程内容
        if schedule_content and schedule_content.strip():
            assert len(schedule_content) > 0

    def test_user_isolation_api(self, client, sample_task_data):
        """测试API级别的用户隔离"""
        user1 = "api_user1"
        user2 = "api_user2"

        # 为用户1创建任务
        response1 = client.post(f"/api/tasks?user_id={user1}", json=sample_task_data)
        assert response1.status_code == 200
        task1_id = response1.json()["data"]["task"]["id"]

        # 为用户2创建任务
        response2 = client.post(f"/api/tasks?user_id={user2}", json=sample_task_data)
        assert response2.status_code == 200
        task2_id = response2.json()["data"]["task"]["id"]

        # 等待任务创建和同步
        time.sleep(1)

        # 获取用户1的任务
        user1_tasks_response = client.get(f"/api/tasks?user_id={user1}")
        user1_tasks = user1_tasks_response.json()["data"]["tasks"]
        user1_task_ids = [task["id"] for task in user1_tasks]

        # 获取用户2的任务
        user2_tasks_response = client.get(f"/api/tasks?user_id={user2}")
        user2_tasks = user2_tasks_response.json()["data"]["tasks"]
        user2_task_ids = [task["id"] for task in user2_tasks]

        # 验证用户隔离
        assert task1_id in user1_task_ids
        assert task2_id in user2_task_ids
        assert task1_id not in user2_task_ids
        assert task2_id not in user1_task_ids

    def test_cors_headers(self, client):
        """测试CORS头部"""
        response = client.options("/api/health")
        # 检查是否有CORS相关的头部
        # 注意：具体头部可能因中间件配置而异

        # 测试预检请求
        headers = {
            "Origin": "http://localhost:8081",
            "Access-Control-Request-Method": "GET",
            "Access-Control-Request-Headers": "Content-Type",
        }
        response = client.options("/api/health", headers=headers)
        # 应该允许CORS预检请求
        assert response.status_code in [200, 204]

    def test_error_handling(self, client):
        """测试错误处理"""
        # 测试无效的JSON
        response = client.post(
            "/api/tasks?user_id=api_test_user",
            data="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 422

        # 测试缺失的必需字段
        incomplete_task = {
            "description": "没有名称的任务"
        }
        response = client.post("/api/tasks?user_id=api_test_user", json=incomplete_task)
        assert response.status_code == 422

    def test_concurrent_requests(self, client):
        """测试并发请求"""
        import threading
        import queue

        results = queue.Queue()

        def create_task(task_name):
            task_data = {
                "name": task_name,
                "description": f"并发测试任务: {task_name}",
                "priority": "low"
            }
            response = client.post("/api/tasks?user_id=concurrent_test_user", json=task_data)
            results.put((task_name, response.status_code))

        # 创建多个并发请求
        threads = []
        task_names = [f"并发任务{i}" for i in range(5)]

        for task_name in task_names:
            thread = threading.Thread(target=create_task, args=(task_name,))
            threads.append(thread)
            thread.start()

        # 等待所有线程完成
        for thread in threads:
            thread.join()

        # 检查结果
        success_count = 0
        while not results.empty():
            task_name, status_code = results.get()
            if status_code == 200:
                success_count += 1

        # 至少应该有一半的请求成功
        assert success_count >= len(task_names) // 2

    def test_large_task_description(self, client):
        """测试大任务描述"""
        large_description = "这是一个很长的任务描述。" * 100  # 重复100次

        task_data = {
            "name": "大描述任务",
            "description": large_description,
            "priority": "medium"
        }

        response = client.post("/api/tasks?user_id=api_test_user", json=task_data)
        # 根据pydantic配置，这可能成功或失败
        if response.status_code == 200:
            # 如果成功，验证描述被正确保存
            task = response.json()["data"]["task"]
            assert len(task["description"]) == len(large_description)
        else:
            # 如果失败，应该是验证错误
            assert response.status_code == 422


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])