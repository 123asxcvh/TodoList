#!/usr/bin/env python3
"""
配置模块测试
"""

import pytest
from config import Config


class TestConfig:
    """配置测试类"""

    def test_default_values(self):
        """测试默认配置值"""
        assert Config.APP_TITLE == "TaskMasterAI - 智能任务管理系统"
        assert Config.APP_VERSION == "3.0.0"
        assert Config.API_HOST == "0.0.0.0"
        assert Config.API_PORT == 8001
        assert Config.DEBUG is True

    def test_api_keys_configuration(self):
        """测试API密钥配置"""
        assert len(Config.GEMINI_API_KEYS) > 0
        assert all(isinstance(key, str) for key in Config.GEMINI_API_KEYS)
        assert all(key.startswith("AIzaSy") for key in Config.GEMINI_API_KEYS)

    def test_api_key_rotation(self):
        """测试API密钥轮动"""
        original_index = Config._key_index

        # 测试获取API密钥
        key1 = Config.get_api_key()
        key2 = Config.get_api_key()

        # 验证轮动
        if len(Config.GEMINI_API_KEYS) > 1:
            assert key1 != key2

        # 重置索引
        Config.reset_key_index()
        assert Config._key_index == 0

    def test_mem0_configuration(self):
        """测试mem0配置"""
        assert Config.MEM0_API_KEY is not None
        assert len(Config.MEM0_API_KEY) > 0
        assert Config.MEM0_API_KEY.startswith("m0-")
        assert Config.MEM0_ORG_ID is not None
        assert Config.MEM0_PROJECT_ID is not None

    def test_mem0_client_config(self):
        """测试mem0客户端配置"""
        config = Config.get_mem0_client_config()

        assert "api_key" in config
        assert "org_id" in config
        assert "project_id" in config
        assert config["api_key"] == Config.MEM0_API_KEY
        assert config["org_id"] == Config.MEM0_ORG_ID
        assert config["project_id"] == Config.MEM0_PROJECT_ID

    def test_llm_configuration(self):
        """测试LLM配置"""
        assert Config.LLM_MODEL == "gemini-2.5-flash"
        assert Config.LLM_TEMPERATURE == 0.0
        assert Config.LLM_MAX_TOKENS == 2000
        assert Config.GEMINI_BASE_URL is not None
        assert "gemini" in Config.GEMINI_BASE_URL

    def test_config_validation(self):
        """测试配置验证"""
        assert Config.validate() is True

        # 测试验证方法的存在
        assert hasattr(Config, 'validate')
        assert callable(Config.validate)

    def test_cors_configuration(self):
        """测试CORS配置"""
        origins = Config.get_cors_origins()
        assert isinstance(origins, list)
        assert len(origins) > 0

        # 在DEBUG模式下应该包含localhost地址
        if Config.DEBUG:
            assert any("localhost" in origin for origin in origins)
            assert any("8081" in origin for origin in origins)

    def test_config_summary(self):
        """测试配置摘要"""
        summary = Config.get_summary()

        assert isinstance(summary, dict)
        expected_keys = [
            "app_title", "app_version", "api_host", "api_port",
            "llm_model", "api_key_count", "current_key_index",
            "has_api_keys", "has_mem0_config"
        ]

        for key in expected_keys:
            assert key in summary

        assert summary["app_title"] == Config.APP_TITLE
        assert summary["app_version"] == Config.APP_VERSION
        assert summary["api_key_count"] == len(Config.GEMINI_API_KEYS)
        assert summary["has_api_keys"] is True
        assert summary["has_mem0_config"] is True

    def test_task_management_configuration(self):
        """测试任务管理配置"""
        assert Config.TASKS_FILE == "tasks.json"
        assert Config.DEFAULT_USER_ID == "default_user"
        assert isinstance(Config.TASKS_FILE, str)
        assert isinstance(Config.DEFAULT_USER_ID, str)

    def test_environment_debug_setting(self):
        """测试环境调试设置"""
        # 验证DEBUG设置
        assert isinstance(Config.DEBUG, bool)

        # 在开发环境中DEBUG应该为True
        assert Config.DEBUG is True


class TestConfigIntegration:
    """配置集成测试"""

    def test_config_consistency(self):
        """测试配置一致性"""
        # 验证所有必要的配置项都有值
        assert Config.APP_TITLE
        assert Config.APP_VERSION
        assert Config.API_HOST
        assert Config.API_PORT
        assert len(Config.GEMINI_API_KEYS) > 0
        assert Config.MEM0_API_KEY
        assert Config.LLM_MODEL
        assert Config.GEMINI_BASE_URL

    def test_config_types(self):
        """测试配置类型"""
        assert isinstance(Config.APP_TITLE, str)
        assert isinstance(Config.APP_VERSION, str)
        assert isinstance(Config.API_HOST, str)
        assert isinstance(Config.API_PORT, int)
        assert isinstance(Config.GEMINI_API_KEYS, list)
        assert isinstance(Config.DEBUG, bool)
        assert isinstance(Config.LLM_TEMPERATURE, (int, float))
        assert isinstance(Config.LLM_MAX_TOKENS, int)

    def test_api_key_security(self):
        """测试API密钥安全性"""
        # 验证API密钥不为空
        for key in Config.GEMINI_API_KEYS:
            assert len(key) > 0
            assert not key.isspace()

        # 验证mem0 API密钥
        assert len(Config.MEM0_API_KEY) > 0
        assert not Config.MEM0_API_KEY.isspace()


if __name__ == "__main__":
    # 运行测试
    pytest.main([__file__, "-v"])