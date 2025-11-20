#!/usr/bin/env python3
"""
测试总结和运行脚本
"""

import sys
import subprocess
import logging
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 测试文件列表
TEST_FILES = [
    ("配置模块", "tests/functional/test_config_module.py"),
    ("工具模块", "tests/functional/test_utils_module.py"),
    ("Mem0服务", "tests/functional/test_mem0_service.py"),
    ("任务管理器", "tests/functional/test_task_manager.py"),
    ("AI聊天机器人", "tests/functional/test_ai_chatbot.py"),
    ("API端点", "tests/functional/test_api_endpoints.py"),
]

def run_test(test_name, test_file):
    """运行单个测试"""
    logger.info(f"开始运行 {test_name} 测试...")

    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
            timeout=300
        )

        success = result.returncode == 0
        if success:
            logger.info(f"✅ {test_name} 测试通过")
        else:
            logger.error(f"❌ {test_name} 测试失败")
            if result.stderr:
                logger.error(f"错误信息: {result.stderr[-500:]}")  # 只显示最后500字符

        return success
    except subprocess.TimeoutExpired:
        logger.error(f"❌ {test_name} 测试超时")
        return False
    except Exception as e:
        logger.error(f"❌ {test_name} 测试运行异常: {e}")
        return False

def main():
    """主函数"""
    logger.info("开始运行测试总结...")

    results = []
    total = len(TEST_FILES)
    passed = 0
    failed = 0

    for test_name, test_file in TEST_FILES:
        success = run_test(test_name, test_file)
        results.append((test_name, success))

        if success:
            passed += 1
        else:
            failed += 1

    # 打印总结
    logger.info("=" * 60)
    logger.info("测试总结")
    logger.info("=" * 60)
    logger.info(f"总测试数: {total}")
    logger.info(f"通过: {passed}")
    logger.info(f"失败: {failed}")
    logger.info(f"成功率: {(passed/total*100):.1f}%" if total > 0 else "N/A")

    logger.info("\n详细结果:")
    for test_name, success in results:
        status = "✅ 通过" if success else "❌ 失败"
        logger.info(f"  {test_name}: {status}")

    # 返回退出码
    return 0 if failed == 0 else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)