#!/usr/bin/env python3
"""
配置模块功能测试
"""

import sys
import os
import logging
from pathlib import Path

# 添加后端目录到Python路径
backend_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_dir))

from config import Config

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_config_basic():
    """测试基本配置功能"""
    logger.info("=== 测试基本配置功能 ===")

    # 测试应用配置
    assert Config.APP_TITLE == "TaskMaster AI - 智能任务管理系统"
    assert Config.APP_VERSION == "3.0.0"
    assert Config.API_HOST == "0.0.0.0"
    assert Config.API_PORT == 8001
    logger.info("✓ 基本应用配置测试通过")

    # 测试API配置
    assert Config.GEMINI_API_KEY is not None
    assert Config.GEMINI_BASE_URL is not None
    logger.info("✓ API配置测试通过")

    # 测试Mem0配置
    assert Config.MEM0_API_KEY is not None
    assert Config.MEM0_ORG_ID is not None
    assert Config.MEM0_PROJECT_ID is not None
    logger.info("✓ Mem0配置测试通过")

    # 测试LLM配置
    assert Config.LLM_MODEL == "gemini-2.5-flash"
    assert Config.LLM_TEMPERATURE == 0.0
    assert Config.LLM_MAX_TOKENS == 2000
    logger.info("✓ LLM配置测试通过")

    # 测试任务管理配置
    assert Config.TASKS_FILE == "tasks.json"
    assert Config.DEFAULT_USER_ID == "alexwood"
    logger.info("✓ 任务管理配置测试通过")


def test_config_methods():
    """测试配置方法"""
    logger.info("=== 测试配置方法 ===")

    # 测试get_api_key方法
    api_key = Config.get_api_key()
    assert api_key is not None
    assert len(api_key) > 0
    logger.info("✓ get_api_key方法测试通过")

    # 测试get_cors_origins方法
    cors_origins = Config.get_cors_origins()
    assert isinstance(cors_origins, list)
    assert len(cors_origins) > 0
    logger.info("✓ get_cors_origins方法测试通过")

    # 测试get_mem0_config方法
    mem0_config = Config.get_mem0_config()
    assert isinstance(mem0_config, dict)
    assert "vector_store" in mem0_config
    assert "llm" in mem0_config
    assert "embedder" in mem0_config
    logger.info("✓ get_mem0_config方法测试通过")

    # 测试get_mem0_client_config方法
    mem0_client_config = Config.get_mem0_client_config()
    assert isinstance(mem0_client_config, dict)
    assert "api_key" in mem0_client_config
    assert "org_id" in mem0_client_config
    assert "project_id" in mem0_client_config
    logger.info("✓ get_mem0_client_config方法测试通过")


def test_config_validation():
    """测试配置验证"""
    logger.info("=== 测试配置验证 ===")

    # 测试validate方法
    is_valid = Config.validate()
    assert is_valid is True
    logger.info("✓ 配置验证方法测试通过")

    # 测试get_summary方法
    summary = Config.get_summary()
    assert isinstance(summary, dict)
    assert "app_title" in summary
    assert "app_version" in summary
    assert "api_host" in summary
    assert "api_port" in summary
    assert "llm_model" in summary
    assert "has_api_key" in summary
    assert "vector_store" in summary

    # 检查摘要内容
    assert summary["app_title"] == Config.APP_TITLE
    assert summary["app_version"] == Config.APP_VERSION
    assert summary["api_host"] == Config.API_HOST
    assert summary["api_port"] == Config.API_PORT
    assert summary["llm_model"] == Config.LLM_MODEL
    assert summary["has_api_key"] is True
    logger.info("✓ 配置摘要方法测试通过")


def test_mem0_config_structure():
    """测试Mem0配置结构"""
    logger.info("=== 测试Mem0配置结构 ===")

    mem0_config = Config.get_mem0_config()

    # 检查vector_store配置
    vector_store = mem0_config["vector_store"]
    assert vector_store["provider"] == "mem0"
    assert "config" in vector_store
    assert "collection_name" in vector_store["config"]
    logger.info("✓ vector_store配置结构正确")

    # 检查LLM配置
    llm_config = mem0_config["llm"]
    assert llm_config["provider"] == "openai"
    assert "config" in llm_config
    assert "model" in llm_config["config"]
    assert "temperature" in llm_config["config"]
    assert "max_tokens" in llm_config["config"]
    logger.info("✓ LLM配置结构正确")

    # 检查embedder配置
    embedder_config = mem0_config["embedder"]
    assert embedder_config["provider"] == "openai"
    assert "config" in embedder_config
    assert "model" in embedder_config["config"]
    assert "embedding_dims" in embedder_config["config"]
    logger.info("✓ embedder配置结构正确")


def test_default_values():
    """测试默认值"""
    logger.info("=== 测试默认值 ===")

    # 检查默认用户ID
    assert Config.DEFAULT_USER_ID == "alexwood"
    logger.info("✓ 默认用户ID正确")

    # 检查默认任务文件
    assert Config.TASKS_FILE == "tasks.json"
    logger.info("✓ 默认任务文件正确")

    # 检查默认LLM参数
    assert Config.LLM_TEMPERATURE == 0.0
    assert Config.LLM_MAX_TOKENS == 2000
    logger.info("✓ 默认LLM参数正确")


def run_all_tests():
    """运行所有配置测试"""
    logger.info("开始运行配置模块测试...")

    try:
        test_config_basic()
        test_config_methods()
        test_config_validation()
        test_mem0_config_structure()
        test_default_values()

        logger.info("✅ 所有配置测试通过！")
        return True

    except AssertionError as e:
        logger.error(f"❌ 配置测试失败: {e}")
        return False
    except Exception as e:
        logger.error(f"❌ 配置测试出现异常: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("配置模块测试成功！")
        sys.exit(0)
    else:
        print("配置模块测试失败！")
        sys.exit(1)